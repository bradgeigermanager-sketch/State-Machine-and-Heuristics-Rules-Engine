import unittest

from translation_planner import PlanStatus, TranslationPlan
from translation_workflow import (
    AssessmentFinding, FindingStatus, WorkflowError, WorkflowState, authorize_workflow, cancel_workflow,
    create_workflow, record_additional_evidence, record_assessment,
    record_execution_result, record_execution_start, record_verification,
)


def plan(status=PlanStatus.READY, dims=("schema", "semantic")):
    return TranslationPlan(status, "pg-sqlite", "pg", "sqlite", "migration",
                           "snapshot S1", (), ("rows",), (), (), (), 
                           tuple((d, ("test_" + d,)) for d in dims), False)


def assessed(status=PlanStatus.READY):
    return record_assessment(create_workflow("wf-1", "requester:1"),
                             plan(status), "assessment:1", "assessor:1",
                             ("evidence:plan",))


class TranslationWorkflowTests(unittest.TestCase):
    def test_ready_assessment_does_not_authorize(self):
        record = assessed()
        self.assertEqual(record.state, WorkflowState.READY_FOR_REVIEW)
        self.assertIsNone(record.authorization_ref)

    def test_contradictory_finding_overrides_ready_assessment(self):
        finding = AssessmentFinding("rows", "snapshot S1", FindingStatus.CONTRADICTS,
                                    "evidence:contradiction")
        record = record_assessment(create_workflow("wf-c", "requester:1"),
                                   plan(), "assessment:c", "assessor:1",
                                   findings=(finding,))
        self.assertEqual(record.state, WorkflowState.BLOCKED)
        self.assertEqual(record.plan_status, PlanStatus.BLOCKED)

    def test_inconclusive_finding_requires_more_evidence(self):
        finding = AssessmentFinding("rows", "snapshot S1", FindingStatus.INCONCLUSIVE,
                                    "evidence:uncertain")
        record = record_assessment(create_workflow("wf-u", "requester:1"),
                                   plan(), "assessment:u", "assessor:1",
                                   findings=(finding,))
        self.assertEqual(record.state, WorkflowState.NEEDS_EVIDENCE)

    def test_finding_scope_must_match_exact_assessment_scope(self):
        finding = AssessmentFinding("rows", "different snapshot", FindingStatus.SUPPORTS,
                                    "evidence:scope")
        with self.assertRaises(WorkflowError):
            record_assessment(create_workflow("wf-s", "requester:1"),
                              plan(), "assessment:s", "assessor:1", findings=(finding,))

    def test_finding_must_refer_to_requested_property(self):
        finding = AssessmentFinding("unrequested", "snapshot S1", FindingStatus.CONTRADICTS,
                                    "evidence:scope")
        with self.assertRaises(WorkflowError):
            record_assessment(create_workflow("wf-p", "requester:1"),
                              plan(), "assessment:p", "assessor:1", findings=(finding,))

    def test_blocked_and_needs_evidence_states(self):
        self.assertEqual(assessed(PlanStatus.BLOCKED).state, WorkflowState.BLOCKED)
        self.assertEqual(assessed(PlanStatus.NEEDS_EVIDENCE).state, WorkflowState.NEEDS_EVIDENCE)

    def test_blocked_route_can_only_reenter_review_through_new_assessment(self):
        blocked = assessed(PlanStatus.BLOCKED)
        reassessed = record_assessment(blocked, plan(PlanStatus.READY),
                                       "assessment:revised", "assessor:2",
                                       ("evidence:route-change",))
        self.assertEqual(reassessed.state, WorkflowState.READY_FOR_REVIEW)
        self.assertEqual(len(reassessed.event_log), 3)

    def test_evidence_addition_requires_reassessment(self):
        record = assessed(PlanStatus.NEEDS_EVIDENCE)
        updated = record_additional_evidence(record, "evidence:new", "analyst:2", "event:evidence")
        self.assertEqual(updated.state, WorkflowState.NEEDS_EVIDENCE)
        self.assertEqual(len(updated.event_log), 3)

    def test_requester_cannot_approve(self):
        with self.assertRaises(WorkflowError):
            authorize_workflow(assessed(), "approval:1", "requester:1", True)

    def test_scope_confirmation_is_mandatory(self):
        with self.assertRaises(WorkflowError):
            authorize_workflow(assessed(), "approval:1", "approver:1", False)

    def test_conditional_requires_explicit_acceptance(self):
        record = assessed(PlanStatus.CONDITIONAL)
        with self.assertRaises(WorkflowError):
            authorize_workflow(record, "approval:1", "approver:1", True, False)
        authorized = authorize_workflow(record, "approval:2", "approver:1", True, True)
        self.assertEqual(authorized.state, WorkflowState.AUTHORIZED)

    def test_execution_requires_matching_authorization(self):
        authorized = authorize_workflow(assessed(), "approval:1", "approver:1", True)
        with self.assertRaises(WorkflowError):
            record_execution_start(authorized, "exec:1", "executor:1", "wrong")
        with self.assertRaises(WorkflowError):
            record_execution_start(authorized, "exec:1", "approver:1", "approval:1")

    def test_execution_record_is_not_completion(self):
        authorized = authorize_workflow(assessed(), "approval:1", "approver:1", True)
        started = record_execution_start(authorized, "exec:1", "executor:1", "approval:1")
        self.assertEqual(started.state, WorkflowState.EXECUTION_RECORDED)
        completed = record_execution_result(started, "result:1", "executor:1", True)
        self.assertEqual(completed.state, WorkflowState.VERIFYING)

    def test_failed_execution_cannot_be_verified_as_success(self):
        authorized = authorize_workflow(assessed(), "approval:1", "approver:1", True)
        started = record_execution_start(authorized, "exec:1", "executor:1", "approval:1")
        failed = record_execution_result(started, "result:1", "executor:1", False)
        self.assertEqual(failed.state, WorkflowState.FAILED)
        with self.assertRaises(WorkflowError):
            record_verification(failed, "verify:1", "verifier:1", {"schema", "semantic"},
                                evidence_refs=("evidence:v",))

    def test_verifier_must_be_independent(self):
        authorized = authorize_workflow(assessed(), "approval:1", "approver:1", True)
        started = record_execution_start(authorized, "exec:1", "executor:1", "approval:1")
        verifying = record_execution_result(started, "result:1", "executor:1", True)
        with self.assertRaises(WorkflowError):
            record_verification(verifying, "verify:1", "executor:1", {"schema", "semantic"},
                                evidence_refs=("evidence:v",))

    def test_all_approved_dimensions_must_pass(self):
        authorized = authorize_workflow(assessed(), "approval:1", "approver:1", True)
        started = record_execution_start(authorized, "exec:1", "executor:1", "approval:1")
        verifying = record_execution_result(started, "result:1", "executor:1", True)
        partial = record_verification(verifying, "verify:1", "verifier:1", {"schema"},
                                       evidence_refs=("evidence:v",))
        self.assertEqual(partial.state, WorkflowState.FAILED)

    def test_success_requires_complete_independent_verification(self):
        authorized = authorize_workflow(assessed(), "approval:1", "approver:1", True)
        started = record_execution_start(authorized, "exec:1", "executor:1", "approval:1")
        verifying = record_execution_result(started, "result:1", "executor:1", True)
        verified = record_verification(verifying, "verify:1", "verifier:1",
                                        {"schema", "semantic"}, evidence_refs=("evidence:v",))
        self.assertEqual(verified.state, WorkflowState.VERIFIED)

    def test_duplicate_event_ids_rejected(self):
        record = assessed()
        with self.assertRaises(WorkflowError):
            authorize_workflow(record, "assessment:1", "approver:1", True)

    def test_cancel_is_logged_and_terminal(self):
        cancelled = cancel_workflow(assessed(), "cancel:1", "owner:1", "reason:1")
        self.assertEqual(cancelled.state, WorkflowState.CANCELLED)
        with self.assertRaises(WorkflowError):
            cancel_workflow(cancelled, "cancel:2", "owner:1", "reason:2")


if __name__ == "__main__":
    unittest.main()

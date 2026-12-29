import os
import tempfile
import unittest

from workflow_registry import EvidenceRecord, WorkflowRegistry
from adapters.translation_workflow_adapter import register_translation_workflow


T0 = "2026-01-01T12:00:00Z"
T1 = "2026-01-01T12:01:00Z"
T2 = "2026-01-01T12:02:00Z"
T3 = "2026-01-01T12:03:00Z"
T4 = "2026-01-01T12:04:00Z"
T5 = "2026-01-01T12:05:00Z"
T6 = "2026-01-01T12:06:00Z"
T7 = "2026-01-01T12:07:00Z"


class TranslationAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.registry = WorkflowRegistry(os.path.join(self.temp.name, "registry.db"))
        definition = register_translation_workflow(self.registry, T0)
        self.registry.create_instance("translation-1", definition.definition_id,
                                      definition.version, "snapshot-A",
                                      "requester-1", T0)

    def tearDown(self):
        self.temp.cleanup()

    def evidence(self, eid, req, actor="actor-1"):
        self.registry.add_evidence(EvidenceRecord(
            eid, "translation-1", req, "snapshot-A", "SUPPORTS",
            "source:" + eid, actor, T0, T1,
        ))

    def test_storage_translation_uses_shared_registry_end_to_end(self):
        self.evidence("assessment", "assessment-recorded", "assessor-1")
        self.assertEqual(self.registry.transition(
            "translation-1", "READY_FOR_REVIEW", "assessor-1",
            ("assessor",), T2).outcome, "ALLOW")

        self.evidence("approval", "approval-recorded", "approver-1")
        self.assertEqual(self.registry.transition(
            "translation-1", "AUTHORIZED", "approver-1", ("approver",), T3,
            role_actors={"requester": "requester-1"}).outcome, "ALLOW")

        self.registry.record_authorization(
            "auth-translation", "translation-1", "snapshot-A",
            "EXECUTION_RECORDED", "approver-1", "executor-1",
            T3, "2026-01-01T13:00:00Z", "1",
        )
        self.assertEqual(self.registry.transition(
            "translation-1", "EXECUTION_RECORDED", "executor-1",
            ("executor",), T4, role_actors={"approver": "approver-1"},
            authorization_id="auth-translation").outcome, "ALLOW")

        self.evidence("execution", "execution-success", "executor-1")
        self.assertEqual(self.registry.transition(
            "translation-1", "VERIFYING", "executor-1",
            ("executor",), T5).outcome, "ALLOW")

        self.evidence("verification", "verification-complete", "verifier-1")
        self.assertEqual(self.registry.transition(
            "translation-1", "VERIFIED", "verifier-1", ("verifier",), T6,
            role_actors={"executor": "executor-1"}).outcome, "ALLOW")
        self.assertEqual(self.registry.get_instance("translation-1")["state"], "VERIFIED")
        self.assertTrue(self.registry.verify_event_chain("translation-1"))

    def test_conditional_review_requires_conditions_evidence(self):
        self.evidence("assessment", "assessment-recorded", "assessor-1")
        self.registry.transition("translation-1", "CONDITIONAL_REVIEW",
                                 "assessor-1", ("assessor",), T2)
        self.evidence("approval", "approval-recorded", "approver-1")
        result = self.registry.transition(
            "translation-1", "AUTHORIZED", "approver-1", ("approver",), T3,
            role_actors={"requester": "requester-1"})
        self.assertEqual(result.outcome, "NEEDS_EVIDENCE")
        self.evidence("conditions", "conditions-accepted", "approver-1")
        result = self.registry.transition(
            "translation-1", "AUTHORIZED", "approver-1", ("approver",), T4,
            role_actors={"requester": "requester-1"})
        self.assertEqual(result.outcome, "ALLOW")


if __name__ == "__main__":
    unittest.main()

import unittest
from planned_source_value import *


class PlannedSourceValueTests(unittest.TestCase):
    def base(self, **kw):
        d = dict(source_id="SRC-1", linked_work_item="report section 2",
                 anticipated_benefits=(Benefit.ACCURACY,), rationale_recorded=True)
        d.update(kw)
        return SourceValueAssessment(**d)

    def test_planning_supports_anticipated_utility_only(self):
        d = evaluate_source_value(self.base())
        self.assertEqual(d.state, ValueState.ANTICIPATED)
        self.assertIn("realized improvement from anticipated benefit", d.prohibited_inferences)

    def test_linked_work_item_required(self):
        self.assertEqual(evaluate_source_value(self.base(linked_work_item="")).state, ValueState.NOT_ASSESSED)

    def test_benefit_and_rationale_required(self):
        self.assertEqual(evaluate_source_value(self.base(anticipated_benefits=())).state, ValueState.NOT_ASSESSED)
        self.assertEqual(evaluate_source_value(self.base(rationale_recorded=False)).state, ValueState.NOT_ASSESSED)

    def test_verified_fit_is_not_realized_benefit(self):
        d = evaluate_source_value(self.base(source_verified=True, fit_for_purpose_established=True))
        self.assertEqual(d.state, ValueState.VERIFIED_FIT)
        self.assertIn("realized improvement from anticipated benefit", d.prohibited_inferences)

    def test_contribution_requires_locator(self):
        self.assertNotEqual(evaluate_source_value(self.base(contribution_evidence=True)).state, ValueState.CONTRIBUTION_DEMONSTRATED)
        self.assertEqual(evaluate_source_value(self.base(contribution_evidence=True, contribution_locator="p. 4")).state, ValueState.CONTRIBUTION_DEMONSTRATED)

    def test_outcome_is_separate(self):
        self.assertEqual(evaluate_source_value(self.base(outcome_evidence=True)).state, ValueState.OUTCOME_ASSESSED)

    def test_conflict_preserved(self):
        d = evaluate_source_value(self.base(conflicting_evidence=True))
        self.assertEqual(d.state, ValueState.CONFLICTED)
        self.assertEqual(d.motivation_state, MotivationState.CONFLICTED)
        self.assertEqual(d.reliance_state, RelianceState.CONFLICTED)

    def test_costs_are_planning_actions(self):
        d = evaluate_source_value(self.base())
        self.assertTrue(any("acquisition" in x for x in d.permitted_inferences))
        self.assertTrue(any("non-acquisition" in x for x in d.permitted_inferences))

    def test_planning_does_not_prove_reliance(self):
        d = evaluate_source_value(self.base())
        self.assertEqual(d.reliance_state, RelianceState.NOT_EVIDENCED)
        self.assertIn("actual consultation, use, or reliance from a planned reference", d.prohibited_inferences)

    def test_reliance_requires_evidence_and_locator(self):
        self.assertEqual(evaluate_source_value(self.base(actual_reliance_evidence=True)).reliance_state, RelianceState.NOT_ASSESSED)
        d = evaluate_source_value(self.base(actual_reliance_evidence=True, actual_reliance_locator="decision log §3"))
        self.assertEqual(d.reliance_state, RelianceState.EVIDENCED)

    def test_expertise_not_inferred(self):
        d = evaluate_source_value(self.base())
        self.assertIn("planner knowledge of source contents or subject-matter expertise", d.prohibited_inferences)

    def test_purpose_chain_recorded_separately(self):
        d = evaluate_source_value(self.base(
            underlying_purpose="produce an accurate eligibility decision",
            source_related_reason="the regulation defines the applicable criteria",
            acquisition_action_reason="obtain and verify the controlling version before assessment"))
        self.assertEqual(d.motivation_state, MotivationState.PLANNING_RATIONALE_RECORDED)

    def test_purpose_link_needs_evidence_locator(self):
        d = evaluate_source_value(self.base(
            underlying_purpose="complete the analysis",
            source_related_reason="source may resolve an identified gap",
            acquisition_action_reason="verify the source before relying on it",
            purpose_link_evidence=True))
        self.assertEqual(d.motivation_state, MotivationState.PLANNING_RATIONALE_RECORDED)

    def test_supported_purpose_link_is_bounded(self):
        d = evaluate_source_value(self.base(
            underlying_purpose="complete the analysis",
            source_related_reason="source may resolve an identified gap",
            acquisition_action_reason="verify the source before relying on it",
            purpose_link_evidence=True, purpose_link_locator="planning record §2"))
        self.assertEqual(d.motivation_state, MotivationState.PURPOSE_LINK_SUPPORTED)

    def test_motivation_requires_direct_evidence_and_locator(self):
        d = evaluate_source_value(self.base(motivation_evidence=True))
        self.assertEqual(d.motivation_state, MotivationState.NOT_ASSESSED)
        d = evaluate_source_value(self.base(motivation_evidence=True, motivation_locator="contemporaneous planning note"))
        self.assertEqual(d.motivation_state, MotivationState.MOTIVATION_EVIDENCED)

    def test_contradicted_motivation_not_supported(self):
        d = evaluate_source_value(self.base(motivation_contradicted=True))
        self.assertEqual(d.motivation_state, MotivationState.NOT_SUPPORTED)

    def test_plan_does_not_establish_private_motivation(self):
        d = evaluate_source_value(self.base())
        self.assertIn("private or definitive motivation from the mere existence of a plan", d.prohibited_inferences)


if __name__ == "__main__":
    unittest.main()

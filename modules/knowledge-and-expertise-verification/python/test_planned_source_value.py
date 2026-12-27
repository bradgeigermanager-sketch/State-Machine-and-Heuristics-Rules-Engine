import unittest
from planned_source_value import *

class PlannedSourceValueTests(unittest.TestCase):
    def base(self, **kw):
        d=dict(source_id="SRC-1",linked_work_item="report section 2",
               anticipated_benefits=(Benefit.ACCURACY,),rationale_recorded=True)
        d.update(kw); return SourceValueAssessment(**d)
    def test_planning_supports_anticipated_utility_only(self):
        d=evaluate_source_value(self.base())
        self.assertEqual(d.state,ValueState.ANTICIPATED)
        self.assertIn("realized improvement from anticipated benefit",d.prohibited_inferences)
    def test_linked_work_item_required(self):
        self.assertEqual(evaluate_source_value(self.base(linked_work_item="")).state,ValueState.NOT_ASSESSED)
    def test_benefit_and_rationale_required(self):
        self.assertEqual(evaluate_source_value(self.base(anticipated_benefits=())).state,ValueState.NOT_ASSESSED)
        self.assertEqual(evaluate_source_value(self.base(rationale_recorded=False)).state,ValueState.NOT_ASSESSED)
    def test_verified_fit_is_not_realized_benefit(self):
        d=evaluate_source_value(self.base(source_verified=True,fit_for_purpose_established=True))
        self.assertEqual(d.state,ValueState.VERIFIED_FIT)
        self.assertIn("realized improvement from anticipated benefit",d.prohibited_inferences)
    def test_contribution_requires_locator(self):
        self.assertNotEqual(evaluate_source_value(self.base(contribution_evidence=True)).state,ValueState.CONTRIBUTION_DEMONSTRATED)
        self.assertEqual(evaluate_source_value(self.base(contribution_evidence=True,contribution_locator="p. 4")).state,ValueState.CONTRIBUTION_DEMONSTRATED)
    def test_outcome_is_separate(self):
        self.assertEqual(evaluate_source_value(self.base(outcome_evidence=True)).state,ValueState.OUTCOME_ASSESSED)
    def test_conflict_preserved(self):
        self.assertEqual(evaluate_source_value(self.base(conflicting_evidence=True)).state,ValueState.CONFLICTED)
    def test_costs_are_planning_actions(self):
        d=evaluate_source_value(self.base())
        self.assertTrue(any("acquisition" in x for x in d.permitted_inferences))
        self.assertTrue(any("non-acquisition" in x for x in d.permitted_inferences))
    def test_planning_does_not_prove_reliance(self):
        d=evaluate_source_value(self.base())
        self.assertIn("actual consultation, use, or reliance from a planned reference",d.prohibited_inferences)
    def test_expertise_not_inferred(self):
        d=evaluate_source_value(self.base())
        self.assertIn("planner knowledge of source contents or subject-matter expertise",d.prohibited_inferences)

if __name__ == "__main__": unittest.main()

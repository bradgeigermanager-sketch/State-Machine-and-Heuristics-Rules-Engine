import unittest

from direction_rationale import (
    DirectionRecord, Disclosure, Recommendation, State, evaluate_direction
)


class DirectionRationaleTests(unittest.TestCase):
    def test_complete_recurring_instruction_supported(self):
        r = DirectionRecord(
            action_clear=True, purpose_identified=True, rationale_known=True,
            rationale_evidence_checked=True, rationale_sound=True,
            disclosure=Disclosure.PROVIDED, authorized=True, safe=True,
            applicable=True, method_repeatable=True, success_criteria_defined=True,
            recipient_expected_to_repeat=True, learning_support_provided=True,
            utility_evidence=True, alternatives_considered=True,
            costs_and_risks_considered=True, outcome_verified=True
        )
        self.assertEqual(evaluate_direction(r).state, State.SUPPORTED)
        self.assertEqual(evaluate_direction(r).recommendation, Recommendation.PROCEED)

    def test_withheld_rationale_is_not_automatically_deception(self):
        r = DirectionRecord(disclosure=Disclosure.NOT_PROVIDED)
        a = evaluate_direction(r)
        self.assertEqual(a.state, State.UNKNOWN)
        self.assertEqual(a.recommendation, Recommendation.CLARIFY)

    def test_urgent_safe_authorized_instruction_can_be_bounded(self):
        r = DirectionRecord(urgency=True, safe=True, authorized=True,
                            safe_essentials_provided=True)
        self.assertEqual(evaluate_direction(r).recommendation,
                         Recommendation.PROCEED_WITH_BOUNDED_EXPLANATION)

    def test_restricted_explanation_requires_narrow_basis(self):
        r = DirectionRecord(disclosure=Disclosure.RESTRICTED,
                            restriction_basis=True,
                            restriction_narrow_and_time_limited=True,
                            safe_essentials_provided=True)
        self.assertEqual(evaluate_direction(r).state, State.SUPPORTED)

    def test_unjustified_restriction_remains_unknown(self):
        r = DirectionRecord(disclosure=Disclosure.RESTRICTED,
                            restriction_basis=False)
        self.assertEqual(evaluate_direction(r).state, State.UNKNOWN)

    def test_misrepresented_rationale_triggers_review(self):
        r = DirectionRecord(disclosure=Disclosure.MISREPRESENTED)
        self.assertEqual(evaluate_direction(r).state, State.REFUTED)
        self.assertEqual(evaluate_direction(r).recommendation,
                         Recommendation.DEFER_OR_REVIEW)

    def test_independent_deception_evidence_is_not_inferred_from_omission(self):
        r = DirectionRecord(disclosure=Disclosure.NOT_PROVIDED,
                            deception_evidence=True)
        self.assertEqual(evaluate_direction(r).state, State.REFUTED)

    def test_unsound_rationale_blocks(self):
        r = DirectionRecord(rationale_sound=False)
        self.assertEqual(evaluate_direction(r).recommendation,
                         Recommendation.NARROW_OR_STOP)

    def test_claimed_utility_without_evidence_is_unknown(self):
        r = DirectionRecord(utility_evidence=None)
        self.assertEqual(evaluate_direction(r).state, State.UNKNOWN)

    def test_no_utility_in_context_requires_reassessment(self):
        r = DirectionRecord(utility_evidence=False)
        self.assertEqual(evaluate_direction(r).state, State.REFUTED)

    def test_repeatability_required_only_when_expected(self):
        r = DirectionRecord(
            action_clear=True, purpose_identified=True, rationale_known=True,
            rationale_evidence_checked=True, rationale_sound=True,
            authorized=True, safe=True, applicable=True, utility_evidence=True,
            alternatives_considered=True, costs_and_risks_considered=True,
            outcome_verified=True, recipient_expected_to_repeat=False
        )
        self.assertEqual(evaluate_direction(r).state, State.SUPPORTED)

    def test_repeatability_gaps_trigger_clarification(self):
        r = DirectionRecord(
            action_clear=True, purpose_identified=True, rationale_known=True,
            rationale_evidence_checked=True, rationale_sound=True,
            authorized=True, safe=True, applicable=True, utility_evidence=True,
            alternatives_considered=True, costs_and_risks_considered=True,
            outcome_verified=True, recipient_expected_to_repeat=True
        )
        self.assertEqual(evaluate_direction(r).state, State.UNKNOWN)
        self.assertIn("repeatable method", evaluate_direction(r).reasons[0])

    def test_execution_once_does_not_prove_understanding(self):
        self.assertIn("compliance does not prove understanding",
                      evaluate_direction(DirectionRecord()).prohibited_inferences)

    def test_unauthorized_action_blocks_even_if_rationale_good(self):
        r = DirectionRecord(rationale_sound=True, authorized=False)
        self.assertEqual(evaluate_direction(r).recommendation,
                         Recommendation.NARROW_OR_STOP)

    def test_conflicting_instructions_are_not_silently_resolved(self):
        r = DirectionRecord(material_conflict=True)
        self.assertEqual(evaluate_direction(r).state, State.CONFLICTED)

    def test_unverified_outcome_requires_documentation(self):
        r = DirectionRecord(
            action_clear=True, purpose_identified=True, rationale_known=True,
            rationale_evidence_checked=True, rationale_sound=True,
            authorized=True, safe=True, applicable=True, utility_evidence=True,
            alternatives_considered=True, costs_and_risks_considered=True
        )
        self.assertEqual(evaluate_direction(r).recommendation,
                         Recommendation.DOCUMENT_AND_IMPROVE)


if __name__ == "__main__":
    unittest.main()

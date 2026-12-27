import unittest

from counterproductivity import Action, ImpactRecord, State, evaluate_impact


class CounterproductivityTests(unittest.TestCase):
    def complete(self, **changes):
        values = dict(
            purpose_defined=True, goal_basis_verified=True, mechanism_recorded=True,
            baseline_or_alternative_considered=True, outcome_observed=True,
            evidence_reliable=True, causal_contribution_supported=True,
            net_effect_supports_goals=True, material_unintended_harm=False,
            costs_and_opportunity_costs_assessed=True, distribution_assessed=True,
            time_horizon_assessed=True, dependencies_and_displacement_assessed=True,
            learning_and_capability_assessed=True,
            feedback_and_stop_conditions_defined=True,
            within_authority=True
        )
        values.update(changes)
        return ImpactRecord(**values)

    def test_complete_positive_assessment_allows_continue(self):
        a = evaluate_impact(self.complete())
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.CONTINUE))

    def test_good_intent_or_completion_not_inferred_as_benefit(self):
        a = evaluate_impact(ImpactRecord())
        self.assertEqual(a.state, State.UNKNOWN)
        self.assertIn("good intention does not prove beneficial effect", a.prohibited_inferences)

    def test_material_harm_with_causal_link_triggers_modification(self):
        a = evaluate_impact(self.complete(material_unintended_harm=True,
                                          harm_causally_linked=True))
        self.assertEqual((a.state, a.action), (State.REFUTED, Action.MODIFY))

    def test_high_stakes_harm_can_pause_if_safe(self):
        a = evaluate_impact(self.complete(material_unintended_harm=True,
                                          harm_causally_linked=True,
                                          high_stakes=True, safe_to_pause=True))
        self.assertEqual(a.action, Action.PAUSE_AND_REVIEW)

    def test_better_alternative_can_replace_counterproductive_action(self):
        a = evaluate_impact(self.complete(material_unintended_harm=True,
                                          harm_causally_linked=True,
                                          feasible_better_alternative=True))
        self.assertEqual(a.action, Action.STOP_OR_REPLACE)

    def test_harm_without_causal_evidence_is_unknown(self):
        a = evaluate_impact(self.complete(material_unintended_harm=True,
                                          harm_causally_linked=None))
        self.assertEqual((a.state, a.action), (State.UNKNOWN, Action.MONITOR))

    def test_temporal_sequence_not_causation(self):
        a = evaluate_impact(self.complete(material_unintended_harm=True,
                                          harm_causally_linked=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_incomplete_evidence_prompts_monitoring(self):
        a = evaluate_impact(ImpactRecord(purpose_defined=True))
        self.assertEqual(a.state, State.UNKNOWN)
        self.assertEqual(a.action, Action.MONITOR)

    def test_conflicting_evidence_remains_conflicted(self):
        a = evaluate_impact(self.complete(material_conflict=True))
        self.assertEqual((a.state, a.action), (State.CONFLICTED, Action.MONITOR))

    def test_urgent_protective_need_has_scoped_escalation(self):
        a = evaluate_impact(ImpactRecord(urgent_protective_need=True, within_authority=True))
        self.assertEqual(a.action, Action.ESCALATE)

    def test_assessor_without_authority_escalates(self):
        a = evaluate_impact(self.complete(material_unintended_harm=True,
                                          harm_causally_linked=True,
                                          within_authority=False))
        self.assertEqual(a.action, Action.ESCALATE)

    def test_no_false_culpability_inference(self):
        a = evaluate_impact(ImpactRecord())
        self.assertIn("counterproductivity does not by itself prove deception or culpability",
                      a.prohibited_inferences)

    def test_systemic_costs_are_required(self):
        a = evaluate_impact(self.complete(dependencies_and_displacement_assessed=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_distribution_is_required(self):
        a = evaluate_impact(self.complete(distribution_assessed=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_learning_effect_is_required(self):
        a = evaluate_impact(self.complete(learning_and_capability_assessed=None))
        self.assertEqual(a.state, State.UNKNOWN)


if __name__ == "__main__":
    unittest.main()

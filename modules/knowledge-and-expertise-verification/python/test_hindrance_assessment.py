import unittest

from hindrance_assessment import (
    Action, HindranceRecord, LiabilityBasis, State,
    assess_hindrance, assess_hindrance_liability,
)


class HindranceAssessmentTests(unittest.TestCase):
    def complete(self, **changes):
        values = dict(
            specific_burden_identified=True, affected_party_identified=True,
            baseline_and_effect_evidenced=True, creator_or_controller_attributed=True,
            causal_contribution_supported=True, burden_material_or_cumulative=True,
            purpose_identified=True, purpose_legitimate_and_authorized=True,
            necessary_for_purpose=True, proportionate_in_scope_and_duration=True,
            less_burdensome_alternative_available=False,
            distribution_fairness_reviewed=True, notice_and_review_route_provided=True,
            mitigation_available=False, mitigation_taken=False)
        values.update(changes)
        return HindranceRecord(**values)

    def test_unnecessary_burden_recommend_removal(self):
        a = assess_hindrance(self.complete(necessary_for_purpose=False))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.REMOVE_OR_SIMPLIFY))

    def test_less_burdensome_alternative_recommends_redesign(self):
        a = assess_hindrance(self.complete(less_burdensome_alternative_available=True))
        self.assertEqual(a.action, Action.REDESIGN)

    def test_protected_review_not_automatically_obstruction(self):
        a = assess_hindrance(HindranceRecord(protected_or_legitimate_activity=True))
        self.assertEqual(a.state, State.UNKNOWN)
        self.assertEqual(a.action, Action.CLARIFY_AND_NOTICE)

    def test_expired_basis_triggers_review(self):
        a = assess_hindrance(HindranceRecord(constraint_expired_or_basis_changed=True))
        self.assertEqual(a.action, Action.TIME_LIMIT_AND_REVIEW)

    def test_missing_evidence_is_unknown(self):
        a = assess_hindrance(HindranceRecord())
        self.assertEqual(a.state, State.UNKNOWN)

    def test_no_attribution_does_not_assign_creator(self):
        a = assess_hindrance(self.complete(creator_or_controller_attributed=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_no_causal_contribution_does_not_assign_hindrance_to_actor(self):
        a = assess_hindrance(self.complete(causal_contribution_supported=False))
        self.assertEqual(a.action, Action.NO_HINDRANCE_ESTABLISHED)

    def test_cumulative_burden_is_considered(self):
        a = assess_hindrance(self.complete(burden_material_or_cumulative=True))
        self.assertEqual(a.action, Action.RETAIN_WITH_BASIS)

    def test_unmitigated_burden_prompts_assistance(self):
        a = assess_hindrance(self.complete(mitigation_available=True, mitigation_taken=False))
        self.assertEqual(a.action, Action.RESOURCE_OR_ASSIST)

    def test_missing_review_route_does_not_auto_establish_liability(self):
        a = assess_hindrance(self.complete(notice_and_review_route_provided=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_high_impact_incomplete_assessment_pauses(self):
        a = assess_hindrance(HindranceRecord(high_impact=True))
        self.assertEqual(a.action, Action.PAUSE_AND_ASSESS)

    def test_conflict_preserved(self):
        a = assess_hindrance(self.complete(material_conflict=True))
        self.assertEqual(a.state, State.CONFLICTED)

    def test_burden_alone_does_not_establish_legal_liability(self):
        a = assess_hindrance_liability(LiabilityBasis())
        self.assertEqual(a.state, State.UNKNOWN)

    def test_liability_requires_legal_rule_and_elements(self):
        a = assess_hindrance_liability(LiabilityBasis(
            jurisdiction_and_rule_verified=True))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_complete_elements_support_review_not_adjudication(self):
        a = assess_hindrance_liability(LiabilityBasis(
            jurisdiction_and_rule_verified=True,
            recognized_duty_or_cause_of_action=True,
            required_elements_defined=True, actor_attribution_supported=True,
            causation_supported=True, legally_cognizable_loss_supported=True,
            defenses_and_exceptions_reviewed=True,
            procedure_and_burden_satisfied=True, competent_authority=True))
        self.assertEqual(a.state, State.SUPPORTED)
        self.assertIn("does not adjudicate", a.reasons[0])


if __name__ == "__main__":
    unittest.main()

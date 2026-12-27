import unittest

from drawback_assessment import (
    Action, DrawbackRecord, LiabilityBasis, State,
    assess_drawback, assess_drawback_liability,
)


class DrawbackAssessmentTests(unittest.TestCase):
    def complete(self, **changes):
        values = dict(
            drawback_identified=True, affected_party_identified=True,
            baseline_and_effect_evidenced=True, creator_or_controller_attributed=True,
            causal_contribution_supported=True, magnitude_and_duration_assessed=True,
            benefits_and_drawbacks_mapped_by_party=True, foreseeable_at_relevant_time=True,
            purpose_and_authority_verified=True, necessary_for_purpose=True,
            proportionate=True, less_harmful_alternative_available=False,
            distribution_fairness_reviewed=True,
            affected_parties_given_appropriate_process=True,
            mitigation_available=False, mitigation_taken=None,
            residual_effects_monitored=True)
        values.update(changes)
        return DrawbackRecord(**values)

    def test_less_harmful_alternative_requires_redesign(self):
        a = assess_drawback(self.complete(less_harmful_alternative_available=True))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.REDESIGN))

    def test_unauthorized_purpose_supports_avoidance(self):
        a = assess_drawback(self.complete(purpose_and_authority_verified=False))
        self.assertEqual(a.action, Action.AVOID)

    def test_disproportionate_drawback_should_be_reduced(self):
        a = assess_drawback(self.complete(proportionate=False))
        self.assertEqual(a.action, Action.REDUCE)

    def test_distribution_review_missing_is_not_automatically_unfair(self):
        a = assess_drawback(self.complete(distribution_fairness_reviewed=False))
        self.assertEqual(a.state, State.UNKNOWN)
        self.assertEqual(a.action, Action.REBALANCE)

    def test_no_causal_contribution_does_not_erase_drawback(self):
        a = assess_drawback(self.complete(causal_contribution_supported=False))
        self.assertEqual(a.action, Action.NO_ATTRIBUTED_DRAWBACK)

    def test_high_impact_incomplete_assessment_pauses_for_review(self):
        a = assess_drawback(self.complete(
            residual_effects_monitored=None, high_impact_or_irreversible=True))
        self.assertEqual(a.action, Action.PAUSE_AND_REVIEW)

    def test_missing_evidence_is_unknown_not_no_drawback(self):
        a = assess_drawback(DrawbackRecord(drawback_identified=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_changed_conditions_trigger_reassessment(self):
        a = assess_drawback(self.complete(changed_conditions_or_new_notice=True))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_mitigation_should_be_taken_when_available(self):
        a = assess_drawback(self.complete(mitigation_available=True, mitigation_taken=False))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.SUPPORT_OR_RESTORE))

    def test_party_level_mapping_is_required(self):
        a = assess_drawback(self.complete(benefits_and_drawbacks_mapped_by_party=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_conflict_is_preserved(self):
        a = assess_drawback(self.complete(material_conflict=True))
        self.assertEqual(a.state, State.CONFLICTED)

    def test_aggregate_benefit_does_not_skip_distribution_review(self):
        a = assess_drawback(self.complete(distribution_fairness_reviewed=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_drawback_alone_does_not_establish_liability(self):
        a = assess_drawback_liability(LiabilityBasis())
        self.assertEqual(a.state, State.UNKNOWN)

    def test_liability_requires_jurisdiction_and_elements(self):
        a = assess_drawback_liability(LiabilityBasis(
            jurisdiction_and_effective_rule_verified=True))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_complete_legal_basis_is_referred_for_review_not_adjudicated(self):
        a = assess_drawback_liability(LiabilityBasis(
            jurisdiction_and_effective_rule_verified=True,
            recognized_duty_or_cause_of_action=True,
            protected_interest_and_elements_defined=True,
            actor_attribution_supported=True,
            required_conduct_or_omission_supported=True,
            causation_supported=True,
            legally_cognizable_loss_supported=True,
            defenses_and_exceptions_reviewed=True,
            procedure_and_burden_satisfied=True,
            competent_authority=True))
        self.assertEqual(a.state, State.SUPPORTED)
        self.assertIn("does not adjudicate", a.reasons[0])


if __name__ == "__main__":
    unittest.main()

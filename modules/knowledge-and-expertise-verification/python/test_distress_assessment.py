import unittest

from distress_assessment import (
    Action, DistressRecord, LiabilityBasis, State,
    assess_distress, assess_distress_liability,
)


class DistressAssessmentTests(unittest.TestCase):
    def complete(self, **changes):
        values = dict(
            distress_reported_or_evidenced=True, affected_person_identified=True,
            conduct_or_condition_identified=True, nature_duration_and_effect_assessed=True,
            actor_attributed=True, causal_contribution_supported=True,
            foreseeable_at_relevant_time=True, notice_received=False,
            actor_control_or_capacity=None, legitimate_purpose_and_authority_verified=True,
            necessary_for_purpose=True, proportionate_method=True,
            less_distressing_alternative_available=False, reasonable_safeguards_used=True,
            response_after_notice_appropriate=None, continued_conduct_avoidable=None)
        values.update(changes)
        return DistressRecord(**values)

    def test_unjustified_conduct_should_stop_or_be_corrected(self):
        a = assess_distress(self.complete(legitimate_purpose_and_authority_verified=False))
        self.assertEqual(a.action, Action.STOP_OR_CORRECT)

    def test_disproportionate_method_should_change(self):
        a = assess_distress(self.complete(proportionate_method=False))
        self.assertEqual(a.action, Action.CHANGE_METHOD)

    def test_less_distressing_alternative_should_be_used(self):
        a = assess_distress(self.complete(less_distressing_alternative_available=True))
        self.assertEqual(a.action, Action.CHANGE_METHOD)

    def test_notice_without_control_does_not_impute_failure(self):
        a = assess_distress(self.complete(notice_received=True, actor_control_or_capacity=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_avoidable_continuation_after_notice(self):
        a = assess_distress(self.complete(
            notice_received=True, actor_control_or_capacity=True,
            continued_conduct_avoidable=True, response_after_notice_appropriate=False))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.STOP_OR_CORRECT))

    def test_no_causal_contribution_does_not_deny_distress(self):
        a = assess_distress(self.complete(causal_contribution_supported=False))
        self.assertEqual(a.action, Action.NO_ATTRIBUTED_DISTRESS)

    def test_missing_diagnosis_is_not_a_required_field(self):
        a = assess_distress(self.complete())
        self.assertNotEqual(a.state, State.REFUTED)

    def test_absence_of_current_evidence_is_not_proof_of_no_distress(self):
        a = assess_distress(self.complete(distress_reported_or_evidenced=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_immediate_safety_risk_prompts_protective_action(self):
        a = assess_distress(self.complete(immediate_safety_risk=True))
        self.assertEqual(a.action, Action.PROTECT_AND_ESCALATE)

    def test_privacy_or_retaliation_risk_limits_contact(self):
        a = assess_distress(self.complete(privacy_or_retaliation_risk=True))
        self.assertEqual(a.action, Action.LIMIT_CONTACT_OR_DISCLOSURE)

    def test_conflicting_accounts_are_not_silently_resolved(self):
        a = assess_distress(self.complete(material_conflict=True))
        self.assertEqual(a.state, State.CONFLICTED)

    def test_distress_alone_does_not_establish_liability(self):
        a = assess_distress_liability(LiabilityBasis())
        self.assertEqual(a.state, State.UNKNOWN)

    def test_diagnosis_is_not_universally_required_for_legal_review(self):
        a = assess_distress_liability(LiabilityBasis(
            jurisdiction_and_effective_rule_verified=True,
            recognized_cause_or_duty=True,
            protected_interest_and_elements_defined=True,
            actor_attribution_supported=True,
            conduct_and_fault_elements_supported=True,
            causation_supported=True,
            legally_recognized_harm_supported=True,
            defenses_and_exceptions_reviewed=True,
            procedure_and_burden_satisfied=True,
            competent_authority=True))
        self.assertEqual(a.state, State.SUPPORTED)

    def test_severity_is_required_only_when_regime_requires_it(self):
        a = assess_distress_liability(LiabilityBasis(
            jurisdiction_and_effective_rule_verified=True,
            recognized_cause_or_duty=True,
            protected_interest_and_elements_defined=True,
            actor_attribution_supported=True,
            conduct_and_fault_elements_supported=True,
            causation_supported=True,
            legally_recognized_harm_supported=True,
            severity_required=True,
            legally_required_severity_supported=None,
            defenses_and_exceptions_reviewed=True,
            procedure_and_burden_satisfied=True,
            competent_authority=True))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_legal_assessment_does_not_adjudicate(self):
        a = assess_distress_liability(LiabilityBasis(
            jurisdiction_and_effective_rule_verified=True,
            recognized_cause_or_duty=True,
            protected_interest_and_elements_defined=True,
            actor_attribution_supported=True,
            conduct_and_fault_elements_supported=True,
            causation_supported=True,
            legally_recognized_harm_supported=True,
            defenses_and_exceptions_reviewed=True,
            procedure_and_burden_satisfied=True,
            competent_authority=True))
        self.assertIn("does not adjudicate", a.reasons[0])


if __name__ == "__main__":
    unittest.main()

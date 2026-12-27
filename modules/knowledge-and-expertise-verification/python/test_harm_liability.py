import unittest

from harm_liability import (
    Assessment, Conduct, ConductEvidence, Conclusion, LiabilityBasis,
    NonPreventionRecord, Status, assess_liability, assess_nonprevention,
    classify_conduct, nonprevention_implies_risk_acceptance,
    prevention_or_remediation_is_admission,
)


class HarmLiabilityTests(unittest.TestCase):
    def test_intent_to_harm_is_distinct_classification(self):
        self.assertEqual(classify_conduct(ConductEvidence(intent_to_cause_harm=True)),
                         (Status.SUPPORTED, Conduct.DELIBERATE_HARM))

    def test_risk_awareness_alone_not_recklessness(self):
        status, kind = classify_conduct(ConductEvidence(awareness_of_material_risk=True))
        self.assertEqual(status, Status.UNKNOWN)
        self.assertEqual(kind, Conduct.UNKNOWN_OR_MIXED)

    def test_carelessness_requires_standard_and_available_precaution(self):
        status, kind = classify_conduct(ConductEvidence(
            applicable_care_standard=True, reasonable_precaution_available=True,
            precaution_omitted=True))
        self.assertEqual((status, kind), (Status.SUPPORTED, Conduct.CARELESS))

    def test_accident_does_not_automatically_mean_unavoidable(self):
        self.assertEqual(classify_conduct(ConductEvidence(accident_evidence=True))[1],
                         Conduct.ACCIDENTAL)

    def test_unavoidable_requires_reasonable_care_evidence(self):
        self.assertEqual(classify_conduct(ConductEvidence(
            accident_evidence=True, reasonable_care_taken=True))[1],
            Conduct.UNAVOIDABLE_DESPITE_CARE)

    def test_conflict_preserved(self):
        self.assertEqual(classify_conduct(ConductEvidence(material_conflict=True))[0],
                         Status.CONFLICTED)

    def test_harm_or_conduct_alone_does_not_establish_liability(self):
        a = assess_liability(LiabilityBasis())
        self.assertEqual(a.conclusion, Conclusion.INSUFFICIENT_BASIS)

    def test_liability_requires_jurisdiction_and_rule(self):
        a = assess_liability(LiabilityBasis(legal_regime_identified=True))
        self.assertEqual(a.status, Status.UNKNOWN)

    def test_complete_scoped_elements_support_review_not_adjudication(self):
        a = assess_liability(LiabilityBasis(
            legal_regime_identified=True, jurisdiction_and_effective_rule_verified=True,
            duty_or_liability_basis_identified=True, required_elements_defined=True,
            actor_attribution_supported=True, conduct_or_omission_supported=True,
            causation_supported=True, defenses_and_exceptions_reviewed=True,
            procedure_and_burden_satisfied=True, competent_authority=True))
        self.assertEqual(a.conclusion, Conclusion.LIABILITY_ELEMENTS_SUPPORTED)
        self.assertIn("does not itself adjudicate", a.reasons[0])

    def test_nonprevention_alone_does_not_establish_duty(self):
        a = assess_nonprevention(NonPreventionRecord(did_not_prevent_or_intervene=True))
        self.assertEqual(a.conclusion, Conclusion.NO_LIABILITY_BASIS_ESTABLISHED)

    def test_nonprevention_requires_specific_duty_and_elements(self):
        a = assess_nonprevention(NonPreventionRecord(
            did_not_prevent_or_intervene=True, specific_duty_established=True))
        self.assertEqual(a.status, Status.UNKNOWN)

    def test_notice_only_required_when_rule_requires_it(self):
        n = NonPreventionRecord(
            did_not_prevent_or_intervene=True, specific_duty_established=True,
            triggering_conditions_established=True, authority_and_capacity=True,
            reasonable_opportunity=True, safe_reasonable_means_available=True,
            exception_or_justification_reviewed=True, causal_contribution_supported=True)
        self.assertEqual(assess_nonprevention(n).status, Status.SUPPORTED)

    def test_prevention_is_not_admission(self):
        self.assertEqual(prevention_or_remediation_is_admission(action_taken=True),
                         Status.REFUTED)

    def test_remediation_with_independent_admission_evidence(self):
        self.assertEqual(prevention_or_remediation_is_admission(
            action_taken=True, independent_admission_evidence=True), Status.SUPPORTED)

    def test_nonprevention_is_not_risk_acceptance(self):
        self.assertEqual(nonprevention_implies_risk_acceptance(did_not_prevent=True),
                         Status.REFUTED)

    def test_independent_acceptance_evidence_can_support_acceptance(self):
        self.assertEqual(nonprevention_implies_risk_acceptance(
            did_not_prevent=True, independent_acceptance_evidence=True), Status.SUPPORTED)


if __name__ == "__main__":
    unittest.main()

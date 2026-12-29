import unittest
from non_intervention import NonInterventionRecord, Claim, Status, evaluate_claim, infer_endorsement_from_non_intervention


class NonInterventionTests(unittest.TestCase):
    def test_non_intervention_does_not_establish_endorsement(self):
        r = NonInterventionRecord(non_action_observed=True, scope="event X")
        self.assertEqual(infer_endorsement_from_non_intervention(r).status, Status.UNKNOWN)

    def test_silence_does_not_establish_consent(self):
        r = NonInterventionRecord(non_action_observed=True)
        self.assertEqual(evaluate_claim(r, Claim.CONSENT).status, Status.UNKNOWN)

    def test_affirmative_located_position_can_support_narrow_claim(self):
        r = NonInterventionRecord(affirmative_position_evidence=True, position_evidence_locator="minutes §4")
        self.assertEqual(evaluate_claim(r, Claim.ENDORSEMENT).status, Status.SUPPORTED)

    def test_unlocated_position_evidence_is_insufficient(self):
        r = NonInterventionRecord(affirmative_position_evidence=True)
        self.assertEqual(evaluate_claim(r, Claim.SUPPORT).status, Status.UNKNOWN)

    def test_awareness_is_separate(self):
        self.assertEqual(evaluate_claim(NonInterventionRecord(), Claim.AWARENESS).status, Status.UNKNOWN)

    def test_opportunity_is_separate(self):
        self.assertEqual(evaluate_claim(NonInterventionRecord(), Claim.OPPORTUNITY).status, Status.UNKNOWN)

    def test_capacity_is_separate(self):
        self.assertEqual(evaluate_claim(NonInterventionRecord(), Claim.CAPACITY).status, Status.UNKNOWN)

    def test_duty_requires_basis_applicability_and_role(self):
        r = NonInterventionRecord(duty_basis_identified=True, duty_applicable=True)
        self.assertEqual(evaluate_claim(r, Claim.DUTY).status, Status.UNKNOWN)
        r.authority_or_role_evidence = True
        self.assertEqual(evaluate_claim(r, Claim.DUTY).status, Status.SUPPORTED)

    def test_deliberate_omission_requires_its_own_evidence(self):
        self.assertEqual(evaluate_claim(NonInterventionRecord(non_action_observed=True), Claim.DELIBERATE_OMISSION).status, Status.UNKNOWN)

    def test_breach_requires_all_elements(self):
        r = NonInterventionRecord(non_action_observed=True, scope="specified interval",
            duty_basis_identified=True, duty_applicable=True, authority_or_role_evidence=True,
            awareness_evidence=True, opportunity_evidence=True, capacity_evidence=True,
            deliberate_choice_evidence=True, procedure_satisfied=True, exceptions_reviewed=True)
        self.assertEqual(evaluate_claim(r, Claim.BREACH).status, Status.SUPPORTED)

    def test_breach_does_not_establish_endorsement(self):
        r = NonInterventionRecord(non_action_observed=True, scope="specified interval",
            duty_basis_identified=True, duty_applicable=True, authority_or_role_evidence=True,
            awareness_evidence=True, opportunity_evidence=True, capacity_evidence=True,
            deliberate_choice_evidence=True, procedure_satisfied=True, exceptions_reviewed=True)
        self.assertIn("a breach finding does not itself establish endorsement of the underlying conduct",
                      evaluate_claim(r, Claim.BREACH).prohibited_inferences)

    def test_missing_breach_elements_return_unknown(self):
        self.assertEqual(evaluate_claim(NonInterventionRecord(non_action_observed=True), Claim.BREACH).status, Status.UNKNOWN)

    def test_conflicts_remain_conflicted(self):
        self.assertEqual(evaluate_claim(NonInterventionRecord(conflicts=True), Claim.ENDORSEMENT).status, Status.CONFLICTED)

    def test_opposition_is_not_generalized(self):
        r = NonInterventionRecord(explicit_opposition_evidence=True)
        self.assertIn("opposition is supported only as to the evidenced object and scope",
                      evaluate_claim(r, Claim.OPPOSITION).permitted_inferences)

    def test_non_enforcement_not_automatically_waiver(self):
        r = NonInterventionRecord(non_action_observed=True)
        result = evaluate_claim(r, Claim.AUTHORIZATION)
        self.assertEqual(result.status, Status.UNKNOWN)


if __name__ == "__main__":
    unittest.main()

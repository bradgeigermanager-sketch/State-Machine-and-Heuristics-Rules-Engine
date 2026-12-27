import unittest

from care_assessment import Action, CareRecord, State, evaluate_care


class CareAssessmentTests(unittest.TestCase):
    def base(self, **changes):
        values = dict(
            applicable_standard_identified=True,
            actor_role_and_control_established=True,
            relevant_information_available=True,
            warning_received_or_reasonably_available=True,
            harm_type_foreseeable_at_time=True,
            risk_assessed_proportionately=True,
            reasonable_precautions_available=True,
            precautions_taken=False,
            precaution_omission_evidenced=True,
            omission_materially_contributed=True,
            capacity_and_opportunity_established=True,
            system_constraints_assessed=True,
            uncertainty_and_conflicts_reviewed=True
        )
        values.update(changes)
        return CareRecord(**values)

    def test_supported_preventable_omission_adds_safeguards(self):
        a = evaluate_care(self.base())
        self.assertEqual((a.state, a.action), (State.REFUTED, Action.ADD_SAFEGUARDS))

    def test_harm_alone_does_not_prove_carelessness(self):
        a = evaluate_care(CareRecord(material_harm_or_near_miss=True))
        self.assertEqual(a.state, State.UNKNOWN)
        self.assertIn("harm alone does not prove carelessness", a.prohibited_inferences)

    def test_good_intent_not_substitute_for_precautions(self):
        a = evaluate_care(CareRecord())
        self.assertEqual(a.state, State.UNKNOWN)
        self.assertIn("good intention does not prove reasonable care", a.prohibited_inferences)

    def test_imminent_harm_gets_narrow_mitigation(self):
        a = evaluate_care(CareRecord(imminent_material_harm=True,
                                     safe_authorized_mitigation_available=True))
        self.assertEqual(a.action, Action.MITIGATE_NOW)

    def test_unavailable_precaution_does_not_establish_failure(self):
        a = evaluate_care(self.base(reasonable_precautions_available=False))
        self.assertEqual(a.state, State.REFUTED)
        self.assertEqual(a.action, Action.NO_CARE_FAILURE_ESTABLISHED)

    def test_unforeseeable_risk_does_not_establish_failure(self):
        a = evaluate_care(self.base(harm_type_foreseeable_at_time=False))
        self.assertEqual(a.action, Action.NO_CARE_FAILURE_ESTABLISHED)

    def test_omission_without_causal_contribution_remains_unknown(self):
        a = evaluate_care(self.base(omission_materially_contributed=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_precautions_taken_and_harm_prompts_learning_not_blame(self):
        a = evaluate_care(CareRecord(precautions_taken=True, material_harm_or_near_miss=True))
        self.assertEqual(a.action, Action.REPAIR_AND_LEARN)

    def test_precautions_taken_does_not_prove_zero_risk(self):
        a = evaluate_care(CareRecord(precautions_taken=True))
        self.assertIn("recorded precautions were taken", a.reasons[0])

    def test_system_constraints_are_required(self):
        a = evaluate_care(self.base(system_constraints_assessed=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_capacity_and_opportunity_are_required(self):
        a = evaluate_care(self.base(capacity_and_opportunity_established=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_conflict_is_not_silently_resolved(self):
        a = evaluate_care(self.base(material_conflict=True))
        self.assertEqual(a.state, State.CONFLICTED)

    def test_correction_and_notification(self):
        a = evaluate_care(self.base(correction_needed=True))
        self.assertEqual(a.action, Action.CORRECT_AND_NOTIFY)

    def test_independent_review_when_assessment_incomplete(self):
        a = evaluate_care(CareRecord(independent_review_needed=True))
        self.assertEqual(a.action, Action.ESCALATE)

    def test_near_miss_supports_learning_without_culpability(self):
        a = evaluate_care(CareRecord(material_harm_or_near_miss=True))
        self.assertIn("carelessness alone does not prove intent", a.prohibited_inferences)


if __name__ == "__main__":
    unittest.main()

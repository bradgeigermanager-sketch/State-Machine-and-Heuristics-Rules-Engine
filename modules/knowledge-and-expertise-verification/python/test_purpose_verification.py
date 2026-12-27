import unittest
from purpose_verification import *


class PurposeVerificationTests(unittest.TestCase):
    def base(self, **kwargs):
        data = dict(observed_activity="maintaining a shared data pipeline")
        data.update(kwargs)
        return PurposeRecord(**data)

    def test_observation_does_not_establish_purpose(self):
        d = evaluate_purpose(self.base())
        self.assertEqual(d.purpose_state, EpistemicState.UNKNOWN)

    def test_stated_purpose_without_authority_or_locator_is_not_verified(self):
        d = evaluate_purpose(self.base(stated_purpose="maintain data quality"))
        self.assertEqual(d.purpose_state, EpistemicState.STATED)

    def test_purpose_requires_source_authority_and_locator(self):
        d = evaluate_purpose(self.base(stated_purpose="maintain data quality",
            purpose_source_identified=True, purpose_evidence_locator="plan §2"))
        self.assertEqual(d.purpose_state, EpistemicState.STATED)
        d = evaluate_purpose(self.base(stated_purpose="maintain data quality",
            purpose_source_identified=True, source_authority_checked=True,
            purpose_evidence_locator="approved plan §2"))
        self.assertEqual(d.purpose_state, EpistemicState.SUPPORTED)

    def test_functional_evidence_is_separate(self):
        d = evaluate_purpose(self.base(functional_evidence=True,
            functional_evidence_locator="run log 12"))
        self.assertEqual(d.function_state, EpistemicState.SUPPORTED)
        self.assertEqual(d.purpose_state, EpistemicState.UNKNOWN)

    def test_broader_aim_is_not_supported_without_evidence(self):
        d = evaluate_purpose(self.base(broader_aim="improve service reliability"))
        self.assertEqual(d.broader_aim_state, EpistemicState.HYPOTHESIS)

    def test_existing_work_and_dependencies_are_reviewed(self):
        d = evaluate_purpose(self.base())
        self.assertTrue(any("completed and in-progress work" in a for a in d.required_actions))
        self.assertTrue(any("dependencies" in a for a in d.required_actions))

    def test_material_intervention_requires_purpose_verification(self):
        d = evaluate_purpose(self.base(intervention_is_material=True))
        self.assertIn(InterventionState.CLARIFY, (d.intervention_state, InterventionState.DEFER))
        self.assertTrue(any("Verify the purpose" in a for a in d.required_actions))

    def test_material_intervention_requires_authority(self):
        d = evaluate_purpose(self.base(intervention_is_material=True,
            stated_purpose="maintain service", purpose_source_identified=True,
            source_authority_checked=True, purpose_evidence_locator="plan §1"))
        self.assertEqual(d.intervention_state, InterventionState.DEFER)

    def test_conflict_is_preserved(self):
        d = evaluate_purpose(self.base(conflicting_evidence=True))
        self.assertEqual(d.purpose_state, EpistemicState.CONFLICTED)
        self.assertEqual(d.intervention_state, InterventionState.CONFLICTED)

    def test_urgent_protective_basis_is_narrow_exception(self):
        d = evaluate_purpose(self.base(urgent_protective_basis=True,
            intervention_is_material=True))
        self.assertEqual(d.intervention_state, InterventionState.MINIMIZE_AND_REVIEW)
        self.assertTrue(any("urgent protective basis" in a for a in d.required_actions))

    def test_no_bad_intent_from_unknown_purpose(self):
        d = evaluate_purpose(self.base())
        self.assertIn("bad intent, illegitimacy, concealment, or waste from unknown or undocumented purpose",
                      d.prohibited_inferences)

    def test_no_private_motivation_from_stated_purpose(self):
        d = evaluate_purpose(self.base(stated_purpose="reduce duplicate work"))
        self.assertIn("private motivation from observed activity or stated purpose alone",
                      d.prohibited_inferences)

    def test_disruptive_irreversible_action_deferred(self):
        d = evaluate_purpose(self.base(intervention_is_disruptive=True,
            intervention_reversible=False, existing_work_reviewed=True,
            dependencies_reviewed=True, broader_aim="maintain service",
            broader_aim_evidence=True))
        self.assertEqual(d.intervention_state, InterventionState.DEFER)


if __name__ == "__main__":
    unittest.main()

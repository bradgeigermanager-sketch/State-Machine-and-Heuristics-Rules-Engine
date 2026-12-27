import unittest
from advice_integrity import AdviceRecord, State, Quality, Intent, Response, evaluate_advice, assess_deception


def complete(**overrides):
    values = dict(factual_premises_verified=True, sources_inspected_and_located=True,
        reasoning_checked=True, contrary_evidence_considered=True,
        material_omissions_checked=True, uncertainty_disclosed=True, scope_defined=True,
        adviser_competence_supported=True, authority_supported=True,
        conflicts_disclosed_and_assessed=True)
    values.update(overrides)
    return AdviceRecord(**values)


class AdviceIntegrityTests(unittest.TestCase):
    def test_supportive_tone_is_not_validity_evidence(self):
        r = AdviceRecord(supportive_presentation=True)
        result = evaluate_advice(r)
        self.assertEqual(result.quality, Quality.NOT_ASSESSED)
        self.assertIn("supportive tone does not establish accuracy, sound reasoning, competence, or good faith",
                      result.prohibited_inferences)

    def test_factual_error_marks_advice_defective_not_deceptive(self):
        result = evaluate_advice(complete(material_factual_error=True))
        self.assertEqual(result.quality, Quality.DEFECTIVE)
        self.assertEqual(result.intent, Intent.NOT_ASSESSED)

    def test_reasoning_error_is_distinct(self):
        self.assertIn("material reasoning error",
                      evaluate_advice(complete(material_reasoning_error=True)).defects)

    def test_material_omission_is_distinct(self):
        self.assertIn("material omission",
                      evaluate_advice(complete(material_omission=True)).defects)

    def test_deception_requires_misrepresentation_and_intent_evidence(self):
        r = complete(material_factual_error=True)
        self.assertEqual(assess_deception(r), State.UNKNOWN)
        r.misrepresentation_evidenced = True
        self.assertEqual(assess_deception(r), State.UNKNOWN)
        r.knowledge_or_intent_evidenced = True
        self.assertEqual(assess_deception(r), State.SUPPORTED)

    def test_conflicted_intent_remains_conflicted(self):
        self.assertEqual(assess_deception(complete(intent_conflicted=True)), State.CONFLICTED)

    def test_conflict_alone_does_not_prove_falsity(self):
        r = complete(conflicts_disclosed_and_assessed=False)
        self.assertEqual(evaluate_advice(r).quality, Quality.NOT_ASSESSED)

    def test_stale_advice_requires_reverification(self):
        result = evaluate_advice(complete(material_conditions_changed=True))
        self.assertEqual(result.response, Response.VERIFY)
        self.assertEqual(result.quality, Quality.QUALIFIED)

    def test_missing_checks_block_unqualified_acceptance(self):
        result = evaluate_advice(AdviceRecord())
        self.assertEqual(result.evidence_state, State.UNKNOWN)
        self.assertNotEqual(result.response, Response.ACCEPT_WITHIN_SCOPE)

    def test_high_stakes_unknown_advice_should_pause(self):
        result = evaluate_advice(AdviceRecord(high_stakes_or_irreversible=True))
        self.assertEqual(result.response, Response.PAUSE)

    def test_independent_review_for_high_stakes(self):
        result = evaluate_advice(complete(independent_review_needed=True,
                                          high_stakes_or_irreversible=True))
        self.assertEqual(result.response, Response.PAUSE)

    def test_complete_scoped_checks_support_limited_acceptance(self):
        result = evaluate_advice(complete())
        self.assertEqual(result.quality, Quality.SOUND_WITHIN_SCOPE)
        self.assertEqual(result.response, Response.ACCEPT_WITHIN_SCOPE)

    def test_correct_outcome_does_not_validate_reasoning(self):
        self.assertIn("a correct outcome does not prove the reasoning was sound",
                      evaluate_advice(complete()).prohibited_inferences)

    def test_reliance_is_separate(self):
        r = complete(reliance_evidenced=False)
        self.assertFalse(r.reliance_evidenced)

    def test_misrepresentation_without_intent_not_deception(self):
        r = complete(misrepresentation_evidenced=True)
        self.assertEqual(assess_deception(r), State.UNKNOWN)


if __name__ == "__main__":
    unittest.main()

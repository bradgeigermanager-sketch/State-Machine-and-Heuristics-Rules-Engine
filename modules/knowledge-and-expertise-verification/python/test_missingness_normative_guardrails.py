import unittest
from missingness_normative_guardrails import (
    EpistemicStatus, NormativeStatus, NormativeBasis,
    evaluate_normative_claim, evaluate_recordkeeping_omission,
    underlying_conduct_conclusion_from_recordkeeping,
)


class MissingnessNormativeGuardrailTests(unittest.TestCase):
    def test_each_missingness_state_blocks_illegal_label_without_basis(self):
        states = (EpistemicStatus.NOT_RECORDED, EpistemicStatus.NOT_AVAILABLE,
                  EpistemicStatus.NOT_PERFORMED, EpistemicStatus.NOT_APPLICABLE,
                  EpistemicStatus.UNKNOWN, EpistemicStatus.NOT_DETECTED,
                  EpistemicStatus.CONFLICTED)
        for state in states:
            with self.subTest(state=state):
                r = evaluate_normative_claim(state, NormativeStatus.UNLAWFUL)
                self.assertFalse(r.permitted)
                self.assertEqual(r.status, NormativeStatus.NONE)

    def test_unknown_does_not_prove_bad_or_wrong(self):
        for label in (NormativeStatus.BAD, NormativeStatus.WRONGFUL,
                      NormativeStatus.IMPROPER, NormativeStatus.CULPABLE):
            self.assertFalse(evaluate_normative_claim(
                EpistemicStatus.UNKNOWN, label).permitted)

    def test_missingness_does_not_exonerate(self):
        r = evaluate_normative_claim(EpistemicStatus.UNKNOWN, NormativeStatus.LAWFUL)
        self.assertFalse(r.permitted)

    def test_complete_independent_basis_can_support_bounded_claim(self):
        b = NormativeBasis(True, True, True, True, True, True, True)
        r = evaluate_normative_claim(EpistemicStatus.UNKNOWN,
                                     NormativeStatus.UNLAWFUL, b)
        self.assertTrue(r.permitted)
        self.assertEqual(r.status, NormativeStatus.UNLAWFUL)

    def test_missing_rule_blocks_claim(self):
        b = NormativeBasis(False, True, True, True, True, True, True)
        self.assertFalse(evaluate_normative_claim(
            EpistemicStatus.SUPPORTED, NormativeStatus.NON_COMPLIANT, b).permitted)

    def test_missing_applicability_blocks_claim(self):
        b = NormativeBasis(True, False, True, True, True, True, True)
        self.assertFalse(evaluate_normative_claim(
            EpistemicStatus.SUPPORTED, NormativeStatus.NON_COMPLIANT, b).permitted)

    def test_mental_state_only_when_required(self):
        b = NormativeBasis(True, True, True, True, True, True, True,
                           False, False)
        self.assertTrue(evaluate_normative_claim(
            EpistemicStatus.SUPPORTED, NormativeStatus.NON_COMPLIANT, b).permitted)
        b2 = NormativeBasis(True, True, True, True, True, True, True,
                            False, True)
        self.assertFalse(evaluate_normative_claim(
            EpistemicStatus.SUPPORTED, NormativeStatus.CULPABLE, b2).permitted)

    def test_recordkeeping_omission_requires_separate_duty_proof(self):
        r = evaluate_recordkeeping_omission(True, True, True, True, False, True, True)
        self.assertTrue(r.permitted)
        self.assertEqual(r.status, NormativeStatus.NON_COMPLIANT)

    def test_recordkeeping_exception_blocks_omission_finding(self):
        self.assertFalse(evaluate_recordkeeping_omission(
            True, True, True, True, exception_or_extension=True, procedure_satisfied=True, authority_competent=True).permitted)

    def test_recordkeeping_finding_does_not_transfer_to_underlying_conduct(self):
        record = evaluate_recordkeeping_omission(True, True, True, True, procedure_satisfied=True, authority_competent=True)
        underlying = underlying_conduct_conclusion_from_recordkeeping(record)
        self.assertFalse(underlying.permitted)
        self.assertEqual(underlying.status, NormativeStatus.NONE)

    def test_none_label_is_allowed(self):
        self.assertTrue(evaluate_normative_claim(
            EpistemicStatus.UNKNOWN, NormativeStatus.NONE).permitted)


if __name__ == "__main__":
    unittest.main()

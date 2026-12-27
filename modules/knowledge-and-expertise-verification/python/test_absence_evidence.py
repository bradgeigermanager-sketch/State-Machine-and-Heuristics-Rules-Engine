import unittest
from absence_evidence import (
    Evidence, Finding, ObservationState, evaluate
)


class AbsenceEvidenceTests(unittest.TestCase):
    def test_not_applicable_is_not_failure(self):
        r = evaluate(Evidence(ObservationState.NOT_APPLICABLE, applicable=False))
        self.assertEqual(r.finding, Finding.NOT_APPLICABLE)
        self.assertNotEqual(r.finding, Finding.REFUTED)

    def test_not_applicable_conflicts_with_applicable_flag(self):
        self.assertEqual(evaluate(Evidence(ObservationState.NOT_APPLICABLE,
                                           applicable=True)).finding, Finding.CONFLICTED)

    def test_test_not_performed_is_unknown(self):
        self.assertEqual(evaluate(Evidence(ObservationState.NOT_PERFORMED)).finding,
                         Finding.UNKNOWN)

    def test_not_required_is_not_noncompliance(self):
        self.assertEqual(evaluate(Evidence(ObservationState.NOT_REQUIRED)).finding,
                         Finding.NOT_APPLICABLE)

    def test_not_required_conflict(self):
        self.assertEqual(evaluate(Evidence(ObservationState.NOT_REQUIRED, required=True)).finding,
                         Finding.CONFLICTED)

    def test_unavailable_and_unrecorded_are_unknown(self):
        for state in (ObservationState.NOT_AVAILABLE, ObservationState.NOT_RECORDED,
                      ObservationState.UNKNOWN):
            with self.subTest(state=state):
                self.assertEqual(evaluate(Evidence(state)).finding, Finding.UNKNOWN)

    def test_not_detected_does_not_prove_absence_even_with_valid_method(self):
        e = Evidence(ObservationState.NOT_DETECTED, True, True, False, True,
                     True, True, True, True, True)
        self.assertEqual(evaluate(e).finding, Finding.UNKNOWN)

    def test_invalid_non_detection_is_unknown(self):
        self.assertEqual(evaluate(Evidence(ObservationState.NOT_DETECTED,
                                           method_valid=False)).finding, Finding.UNKNOWN)

    def test_negative_result_requires_all_validity_gates(self):
        e = Evidence(ObservationState.NEGATIVE_RESULT, method_valid=True,
                     applicable=True, sufficiently_sensitive=True,
                     scope_match=True, time_match=True, reliable=True,
                     provenance_present=True)
        self.assertEqual(evaluate(e).finding, Finding.REFUTED)

    def test_negative_result_without_sensitivity_is_unknown(self):
        e = Evidence(ObservationState.NEGATIVE_RESULT, method_valid=True,
                     applicable=True, scope_match=True, time_match=True,
                     reliable=True, provenance_present=True)
        self.assertEqual(evaluate(e).finding, Finding.UNKNOWN)

    def test_negative_result_is_bounded(self):
        e = Evidence(ObservationState.NEGATIVE_RESULT, True, True, False,
                     True, True, True, True, True)
        self.assertIn("only the tested proposition", evaluate(e).permitted_conclusion)

    def test_positive_observation_requires_provenance(self):
        e = Evidence(ObservationState.OBSERVED_POSITIVE, True, True,
                     scope_match=True, time_match=True, reliable=True)
        self.assertEqual(evaluate(e).finding, Finding.UNKNOWN)

    def test_conflict_is_preserved(self):
        self.assertEqual(evaluate(Evidence(ObservationState.CONFLICTED)).finding,
                         Finding.CONFLICTED)

    def test_contrary_evidence_is_not_silently_ignored(self):
        self.assertEqual(evaluate(Evidence(ObservationState.OBSERVED_POSITIVE,
                                           contrary_evidence=True)).finding,
                         Finding.CONFLICTED)

    def test_positive_result_supports_only_scoped_claim(self):
        e = Evidence(ObservationState.OBSERVED_POSITIVE, True, True,
                     scope_match=True, time_match=True, reliable=True,
                     provenance_present=True)
        self.assertEqual(evaluate(e).finding, Finding.SUPPORTED)


if __name__ == "__main__":
    unittest.main()

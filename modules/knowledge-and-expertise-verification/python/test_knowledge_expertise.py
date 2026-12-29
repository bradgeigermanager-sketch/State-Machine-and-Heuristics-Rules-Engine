import unittest

from knowledge_expertise import (
    Evidence, Expectation, Status, authority_is_granted,
    evaluate_evidence, evaluate_expectation_fairness,
)


class KnowledgeExpertiseTests(unittest.TestCase):
    def test_expectation_does_not_prove_familiarity(self):
        self.assertEqual(
            evaluate_evidence([], "tax", "basic", 180), Status.UNKNOWN
        )

    def test_exposure_and_familiarity_are_not_assessment_evidence(self):
        self.assertEqual(
            evaluate_evidence([], "first-aid", "basic", 180), Status.UNKNOWN
        )

    def test_current_matching_pass_supports_claim(self):
        evidence = [Evidence("statistics", "advanced", "pass", 10, "observed task")]
        self.assertEqual(
            evaluate_evidence(evidence, "statistics", "advanced", 30),
            Status.SUPPORTED,
        )

    def test_wrong_domain_is_unknown(self):
        evidence = [Evidence("statistics", "advanced", "pass", 1)]
        self.assertEqual(
            evaluate_evidence(evidence, "law", "advanced", 30), Status.UNKNOWN
        )

    def test_wrong_level_is_unknown(self):
        evidence = [Evidence("statistics", "basic", "pass", 1)]
        self.assertEqual(
            evaluate_evidence(evidence, "statistics", "advanced", 30),
            Status.UNKNOWN,
        )

    def test_stale_evidence_is_unknown(self):
        evidence = [Evidence("statistics", "advanced", "pass", 181)]
        self.assertEqual(
            evaluate_evidence(evidence, "statistics", "advanced", 180),
            Status.UNKNOWN,
        )

    def test_unverified_evidence_is_unknown(self):
        evidence = [Evidence("statistics", "advanced", "pass", 1, verified=False)]
        self.assertEqual(
            evaluate_evidence(evidence, "statistics", "advanced", 30),
            Status.UNKNOWN,
        )

    def test_current_matching_failure_refutes(self):
        evidence = [Evidence("statistics", "advanced", "fail", 1)]
        self.assertEqual(
            evaluate_evidence(evidence, "statistics", "advanced", 30),
            Status.REFUTED,
        )

    def test_conflicting_evidence_is_not_averaged(self):
        evidence = [
            Evidence("statistics", "advanced", "pass", 1),
            Evidence("statistics", "advanced", "fail", 1),
        ]
        self.assertEqual(
            evaluate_evidence(evidence, "statistics", "advanced", 30),
            Status.CONFLICTED,
        )

    def test_old_discussion_is_not_current_verification(self):
        self.assertEqual(
            evaluate_evidence([], "topic-from-prior-chat", "familiar", 30),
            Status.UNKNOWN,
        )

    def test_credential_alone_is_not_expertise_evidence(self):
        self.assertEqual(
            evaluate_evidence([], "cybersecurity", "expert", 365),
            Status.UNKNOWN,
        )

    def test_expectation_requires_level_standard_basis_and_opportunity(self):
        expectation = Expectation(
            topic="workplace safety", required_level="intermediate",
            evidence_standard="observed practical assessment",
            reasonable_opportunity=True, basis="role requirement",
        )
        self.assertEqual(evaluate_expectation_fairness(expectation), Status.SUPPORTED)

    def test_unsupported_expectation_is_not_negative_finding(self):
        expectation = Expectation(
            topic="workplace safety", required_level=None,
            evidence_standard=None, reasonable_opportunity=False,
        )
        self.assertEqual(evaluate_expectation_fairness(expectation), Status.UNKNOWN)

    def test_expertise_never_substitutes_for_explicit_authority(self):
        self.assertFalse(authority_is_granted(False, Status.SUPPORTED))
        self.assertTrue(authority_is_granted(True, Status.UNKNOWN))

    def test_negative_freshness_window_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_evidence([], "topic", "level", -1)

    def test_negative_evidence_age_is_rejected(self):
        with self.assertRaises(ValueError):
            Evidence("topic", "level", "pass", -1)


if __name__ == "__main__":
    unittest.main()

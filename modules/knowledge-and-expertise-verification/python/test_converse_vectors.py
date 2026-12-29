import json
import unittest
from pathlib import Path

from knowledge_expertise import (
    ConverseClass, classify_converse, evaluate_converse,
)


class ConverseRuleTests(unittest.TestCase):
    def test_catalogue_classifications_are_explicit(self):
        expected = {
            "CP-01": ConverseClass.CONDITIONAL,
            "CP-02": ConverseClass.INVALID,
            "CP-03": ConverseClass.CONDITIONAL,
            "CP-04": ConverseClass.CONDITIONAL,
            "CP-05": ConverseClass.ORTHOGONAL,
            "CP-06": ConverseClass.INVALID,
            "CP-07": ConverseClass.CONDITIONAL,
            "CP-08": ConverseClass.CONDITIONAL,
            "CP-09": ConverseClass.CONDITIONAL,
        }
        for rule_id, classification in expected.items():
            with self.subTest(rule=rule_id):
                self.assertEqual(classify_converse(rule_id), classification)

    def test_unknown_rule_rejected(self):
        with self.assertRaises(KeyError):
            classify_converse("CP-UNKNOWN")

    def test_conditional_rule_requires_all_guards(self):
        self.assertEqual(
            evaluate_converse("CP-01", {
                "demonstrated": True, "scope_match": True,
                "level_match": True, "current": True, "proportionate": True,
            }).value,
            "SUPPORTED",
        )
        self.assertEqual(
            evaluate_converse("CP-01", {
                "demonstrated": True, "scope_match": False,
                "level_match": True, "current": True, "proportionate": True,
            }).value,
            "UNKNOWN",
        )

    def test_task_performance_does_not_generalize(self):
        self.assertEqual(
            evaluate_converse("CP-03", {
                "performance_demonstrated": True,
                "knowledge_necessary_to_task": False,
                "assessment_valid": True,
            }).value,
            "UNKNOWN",
        )

    def test_expertise_entails_only_standard_defined_competence(self):
        self.assertEqual(
            evaluate_converse("CP-04", {
                "expertise_supported": True,
                "standard_defines_competence": True,
            }).value,
            "SUPPORTED",
        )
        self.assertEqual(
            evaluate_converse("CP-04", {
                "expertise_supported": True,
                "standard_defines_competence": False,
            }).value,
            "UNKNOWN",
        )

    def test_authority_does_not_establish_expertise(self):
        self.assertEqual(
            evaluate_converse("CP-05", {
                "authority_granted": True, "expertise_evidence": False,
            }).value,
            "UNKNOWN",
        )

    def test_absent_credentials_do_not_refute_expertise(self):
        self.assertEqual(
            evaluate_converse("CP-06", {
                "credential_absent": True, "alternate_evidence": True,
            }).value,
            "UNKNOWN",
        )

    def test_stale_verification_does_not_support_current_claim(self):
        self.assertEqual(
            evaluate_converse("CP-07", {
                "verified": True, "scope_match": True, "reliable": True,
                "current": False, "non_conflicting": True,
            }).value,
            "UNKNOWN",
        )

    def test_invalid_assessment_does_not_refute(self):
        self.assertEqual(
            evaluate_converse("CP-08", {
                "failed": True, "valid": False, "fair": True,
                "reliable": True, "scope_match": True,
            }).value,
            "UNKNOWN",
        )

    def test_unfair_expectation_does_not_establish_fault(self):
        self.assertEqual(
            evaluate_converse("CP-09", {
                "expectation_imposed": True, "reasonable_access": False,
                "opportunity_to_demonstrate": False,
            }).value,
            "UNKNOWN",
        )

    def test_json_vectors_match_engine(self):
        path = Path(__file__).parents[1] / "converse-test-vectors.json"
        vectors = json.loads(path.read_text(encoding="utf-8"))
        for case in vectors["cases"]:
            with self.subTest(case=case["id"]):
                self.assertEqual(
                    evaluate_converse(case["rule"], case["guards"]).value,
                    case["expected"],
                )


if __name__ == "__main__":
    unittest.main()

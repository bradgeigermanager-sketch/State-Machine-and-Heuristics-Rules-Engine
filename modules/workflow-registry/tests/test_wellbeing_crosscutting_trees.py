import json
import pathlib
import unittest

from decision_tree_compiler import compile_tree, validate_tree

ROOT = pathlib.Path(__file__).resolve().parents[3]
PACK = ROOT / "modules" / "workflow-registry" / "domain-packs"
FILES = (
    "contributing-context.example.json",
    "severity-and-visibility.example.json",
    "cumulative-symptom-burden.example.json",
    "delayed-onset-and-change.example.json",
    "evidence-type-and-findings.example.json",
    "intervention-response.example.json",
)


class WellbeingCrossCuttingTreeTests(unittest.TestCase):
    def load_tree(self, filename):
        return json.loads((PACK / filename).read_text(encoding="utf-8"))

    def test_all_trees_validate_and_compile(self):
        for filename in FILES:
            with self.subTest(filename=filename):
                tree = self.load_tree(filename)
                issues = validate_tree(tree)
                self.assertEqual([], issues, [issue.__dict__ for issue in issues])
                self.assertTrue(compile_tree(tree)["valid"])

    def test_all_unresolved_answers_pause_for_human_review(self):
        for filename in FILES:
            tree = self.load_tree(filename)
            by_id = {node["node_id"]: node for node in tree["nodes"]}
            for node in tree["nodes"]:
                if node["kind"] == "terminal":
                    continue
                for answer in ("UNKNOWN", "CONFLICTING", "NOT_ASSESSED",
                               "UNAVAILABLE", "INCONCLUSIVE"):
                    target = by_id[node["outcomes"][answer]]
                    self.assertEqual("PAUSE_AND_ESCALATE",
                                     target["terminal_behavior"])

    def test_trees_preserve_non_diagnostic_boundary(self):
        for filename in FILES:
            tree = self.load_tree(filename)
            self.assertEqual("illustrative_not_diagnostic", tree["status"])
            self.assertFalse(tree["governance"]["automated_diagnosis"])
            self.assertFalse(tree["governance"]["automated_treatment_or_disposition"])
            self.assertTrue(tree["governance"]["clinical_review_required"])

    def test_intervention_response_does_not_infer_refusal_or_causation(self):
        tree = self.load_tree("intervention-response.example.json")
        by_id = {node["node_id"]: node for node in tree["nodes"]}
        no_intervention = by_id["Q_INTERVENTION_OCCURRED"]["outcomes"]["NO"]
        self.assertIn("do not infer refusal",
                      by_id[no_intervention]["description"].lower())
        response = by_id["Q_DIRECTION"]["outcomes"]["YES"]
        self.assertIn("does not prove causation",
                      by_id[response]["description"].lower())

    def test_severity_tree_does_not_downgrade_invisible_symptoms(self):
        tree = self.load_tree("severity-and-visibility.example.json")
        by_id = {node["node_id"]: node for node in tree["nodes"]}
        target = by_id["Q_EXPERIENCE_IMPACT"]["outcomes"]["YES"]
        self.assertEqual("HUMAN_REVIEW_OF_REPORTED_IMPACT",
                         by_id[target]["terminal_behavior"])


if __name__ == "__main__":
    unittest.main()

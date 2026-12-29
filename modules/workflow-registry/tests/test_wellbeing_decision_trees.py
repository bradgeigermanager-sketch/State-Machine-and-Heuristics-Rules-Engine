import json
import pathlib
import unittest

from decision_tree_compiler import compile_tree, validate_tree

ROOT = pathlib.Path(__file__).resolve().parents[3]
PACK = ROOT / "modules" / "workflow-registry" / "domain-packs"
FILES = (
    "acute-safety-screen.example.json",
    "pain-assessment.example.json",
    "stress-distress-assessment.example.json",
    "sickness-systemic-symptoms.example.json",
    "discomfort-environmental-context.example.json",
)


class WellbeingDecisionTreeTests(unittest.TestCase):
    def test_every_tree_is_valid_and_compilable(self):
        for filename in FILES:
            with self.subTest(filename=filename):
                tree = json.loads((PACK / filename).read_text(encoding="utf-8"))
                issues = validate_tree(tree)
                self.assertEqual([], issues, [issue.__dict__ for issue in issues])
                compiled = compile_tree(tree)
                self.assertTrue(compiled["valid"])
                self.assertGreater(len(compiled["test_cases"]), 0)

    def test_unresolved_answers_route_to_pause_and_escalate(self):
        for filename in FILES:
            tree = json.loads((PACK / filename).read_text(encoding="utf-8"))
            for node in tree["nodes"]:
                if node["kind"] == "terminal":
                    continue
                for answer in ("UNKNOWN", "CONFLICTING", "NOT_ASSESSED",
                               "UNAVAILABLE", "INCONCLUSIVE"):
                    target = next(n for n in tree["nodes"]
                                  if n["node_id"] == node["outcomes"][answer])
                    self.assertEqual("PAUSE_AND_ESCALATE",
                                     target.get("terminal_behavior"))

    def test_trees_do_not_claim_diagnostic_or_automated_treatment_authority(self):
        for filename in FILES:
            tree = json.loads((PACK / filename).read_text(encoding="utf-8"))
            self.assertEqual("illustrative_not_diagnostic", tree["status"])
            self.assertFalse(tree["governance"]["automated_diagnosis"])
            self.assertFalse(tree["governance"]["automated_treatment_or_disposition"])
            self.assertTrue(tree["governance"]["clinical_review_required"])


if __name__ == "__main__":
    unittest.main()

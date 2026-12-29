import json
import unittest
from pathlib import Path

from decision_tree_compiler import (
    ANSWER_VALUES, compile_test_cases, compile_tree, evaluate_path, validate_tree,
)

EXAMPLE = Path(__file__).parents[1] / "domain-packs" / "border-arrival-decision-tree.example.json"


class DecisionTreeCompilerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_validates(self):
        self.assertEqual([], validate_tree(self.tree))
        self.assertTrue(compile_tree(self.tree)["valid"])

    def test_compiler_generates_every_branch(self):
        cases = compile_test_cases(self.tree)
        expected = sum(len(n.get("outcomes", {})) for n in self.tree["nodes"])
        self.assertEqual(expected, len(cases))
        self.assertEqual(len(cases), len({c["case_id"] for c in cases}))

    def test_unknown_does_not_become_no(self):
        tree = json.loads(json.dumps(self.tree))
        path = evaluate_path(tree, {"Q_AUTHORITY": "UNKNOWN"})
        self.assertEqual("T_AUTHORITY_REVIEW", path.terminal_node)
        self.assertEqual("UNRESOLVED", path.status)
        self.assertEqual((("Q_AUTHORITY", "UNKNOWN"),), path.unresolved_answers)

    def test_primary_yes_path_requires_more_answers(self):
        path = evaluate_path(self.tree, {"Q_AUTHORITY": "YES"})
        self.assertEqual("ANSWER_REQUIRED", path.status)
        self.assertEqual(("Q_AUTHORITY", "Q_IDENTITY"), path.visited_nodes)

    def test_protection_referral_is_separate_terminal(self):
        answers = {"Q_AUTHORITY": "YES", "Q_IDENTITY": "YES",
                   "Q_RECORDS": "YES", "Q_PROTECTION": "YES"}
        path = evaluate_path(self.tree, answers)
        self.assertEqual("T_PROTECTED_REFERRAL", path.terminal_node)
        self.assertEqual("HANDOFF_REQUIRED", path.terminal_behavior)

    def test_missing_branch_rejected(self):
        tree = json.loads(json.dumps(self.tree))
        del tree["nodes"][0]["outcomes"]["UNKNOWN"]
        self.assertIn("MISSING_BRANCH", {i.code for i in validate_tree(tree)})

    def test_unknown_cannot_route_to_adverse_terminal(self):
        tree = json.loads(json.dumps(self.tree))
        tree["nodes"][-1]["terminal_behavior"] = "ADVERSE_DISPOSITION"
        tree["nodes"][0]["outcomes"]["UNKNOWN"] = tree["nodes"][-1]["node_id"]
        self.assertIn("UNSAFE_UNRESOLVED_ROUTE", {i.code for i in validate_tree(tree)})

    def test_unreachable_node_rejected(self):
        tree = json.loads(json.dumps(self.tree))
        tree["nodes"].append({"node_id": "T_UNUSED", "kind": "terminal",
                              "terminal_behavior": "PAUSE_AND_ESCALATE"})
        self.assertIn("UNREACHABLE_NODE", {i.code for i in validate_tree(tree)})

    def test_cycles_rejected(self):
        tree = json.loads(json.dumps(self.tree))
        tree["nodes"][0]["outcomes"]["YES"] = "Q_AUTHORITY"
        self.assertIn("CYCLE", {i.code for i in validate_tree(tree)})

    def test_not_assessed_remains_distinct(self):
        cases = {c["case_id"]: c for c in compile_test_cases(self.tree)}
        self.assertEqual("UNRESOLVED", cases["Q_AUTHORITY::NOT_ASSESSED"]["expected_status"])
        self.assertNotEqual(
            cases["Q_AUTHORITY::NOT_ASSESSED"]["expected_next_node"],
            cases["Q_AUTHORITY::NO"]["expected_next_node"],
        )

    def test_unsupported_answer_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_path(self.tree, {"Q_AUTHORITY": "MAYBE"})

    def test_standard_vocabulary(self):
        self.assertEqual(8, len(ANSWER_VALUES))


if __name__ == "__main__":
    unittest.main()

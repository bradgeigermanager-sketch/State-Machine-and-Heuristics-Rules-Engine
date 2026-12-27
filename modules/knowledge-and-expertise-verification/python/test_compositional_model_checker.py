import unittest

from compositional_model_checker import (
    CheckStatus, FiniteModel, ModelState, ModelTransition, SafetyInvariant,
    check_eventual_goal, explore,
)


class CompositionalModelCheckerTests(unittest.TestCase):
    def model(self, transitions, initial=None, invariants=(), domains=None, max_states=100):
        return FiniteModel(
            initial or ModelState.build("NEW", {
                "approval": "MISSING", "authority": "A", "request": "FRESH",
                "safe": "YES", "verified": "NO"
            }),
            tuple(transitions),
            domains or {
                "approval": ("MISSING", "GRANTED"),
                "authority": ("A", "B", "CONFLICTED"),
                "request": ("FRESH", "COMMITTED"),
                "safe": ("YES", "NO"),
                "verified": ("NO", "YES"),
            },
            tuple(invariants),
            max_states,
        )

    def test_composed_approval_gate_blocks_bypass(self):
        transitions = [
            ModelTransition("grant", "NEW", "READY", updates={"approval": "GRANTED"}),
            ModelTransition("commit", "READY", "COMMITTED",
                            requires={"approval": "GRANTED"}, updates={"request": "COMMITTED"}),
        ]
        report = explore(self.model(transitions))
        self.assertEqual(report.status, CheckStatus.PASS)
        self.assertFalse(any(s.control == "COMMITTED" for s in report.reachable_states))

    def test_commit_reachable_only_after_approval(self):
        transitions = [
            ModelTransition("approve", "NEW", "READY", updates={"approval": "GRANTED"}),
            ModelTransition("commit", "READY", "COMMITTED",
                            requires={"approval": "GRANTED"}, updates={"request": "COMMITTED"}),
        ]
        initial = ModelState.build("NEW", {
            "approval": "MISSING", "authority": "A", "request": "FRESH",
            "safe": "YES", "verified": "NO"
        })
        report = explore(self.model(transitions, initial=initial))
        self.assertTrue(any(s.control == "COMMITTED" for s in report.reachable_states))

    def test_conflicting_authorities_cannot_satisfy_exact_authority_gate(self):
        transition = ModelTransition("act", "READY", "DONE",
                                     requires={"authority": "A"})
        initial = ModelState.build("READY", {
            "approval": "GRANTED", "authority": "CONFLICTED", "request": "FRESH",
            "safe": "YES", "verified": "NO"
        })
        report = explore(self.model([transition], initial=initial))
        self.assertFalse(any(s.control == "DONE" for s in report.reachable_states))
        self.assertIn("READY", {s.control for s in report.deadlocks})

    def test_invariant_finds_unsafe_commit_with_counterexample(self):
        invariant = SafetyInvariant("safe-commit", {
            "request": "COMMITTED", "safe": "NO"
        }, "A committed request must retain the safety invariant.")
        transitions = [
            ModelTransition("unsafe-commit", "NEW", "DONE",
                            updates={"request": "COMMITTED", "safe": "NO"})
        ]
        report = explore(self.model(transitions, invariants=[invariant]))
        self.assertEqual(report.status, CheckStatus.FAIL)
        self.assertEqual(report.violations[0].invariant_id, "safe-commit")
        self.assertEqual(report.violations[0].trace[0].transition_id, "unsafe-commit")

    def test_liveness_detects_approval_bypass_cycle(self):
        transitions = [
            ModelTransition("wait-loop", "WAITING", "WAITING"),
            ModelTransition("approve", "WAITING", "APPROVED",
                            updates={"approval": "GRANTED"}),
            ModelTransition("finish", "APPROVED", "DONE"),
        ]
        initial = ModelState.build("WAITING", {
            "approval": "MISSING", "authority": "A", "request": "FRESH",
            "safe": "YES", "verified": "NO"
        })
        result = check_eventual_goal(self.model(transitions, initial=initial), "DONE")
        self.assertEqual(result.status, CheckStatus.FAIL)
        self.assertTrue(result.counterexample)

    def test_liveness_passes_when_all_paths_reach_goal(self):
        transitions = [
            ModelTransition("one", "NEW", "READY"),
            ModelTransition("two", "READY", "DONE"),
        ]
        result = check_eventual_goal(self.model(transitions), "DONE")
        self.assertEqual(result.status, CheckStatus.PASS)

    def test_deadlock_before_goal_is_liveness_failure(self):
        transitions = [ModelTransition("stall", "NEW", "WAIT")]
        result = check_eventual_goal(self.model(transitions), "DONE")
        self.assertEqual(result.status, CheckStatus.FAIL)

    def test_state_explosion_returns_unknown_not_pass(self):
        transitions = [
            ModelTransition("toggle-a", "NEW", "NEW", updates={"approval": "GRANTED"}),
            ModelTransition("toggle-b", "NEW", "NEW", updates={"approval": "MISSING"}),
        ]
        report = explore(self.model(transitions, max_states=1))
        self.assertEqual(report.status, CheckStatus.UNKNOWN)
        self.assertTrue(report.state_limit_reached)

    def test_invalid_domain_and_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            explore(self.model([ModelTransition("x", "NEW", "DONE",
                                               updates={"authority": "ROOT"})]))
        with self.assertRaises(ValueError):
            explore(self.model([
                ModelTransition("same", "NEW", "READY"),
                ModelTransition("same", "READY", "DONE"),
            ]))


if __name__ == "__main__":
    unittest.main()

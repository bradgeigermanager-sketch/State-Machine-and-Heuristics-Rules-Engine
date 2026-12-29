import unittest

from multi_path_workflow import (
    correlate_async_event, evaluate_join, validate_async_wait,
    validate_loop, validate_subprocess_contract,
)


class MultiPathWorkflowTests(unittest.TestCase):
    def test_all_required_needs_every_explicit_completion(self):
        result = evaluate_join("ALL_REQUIRED", {"a": {"state": "COMPLETED"}},
                               required_branches=["a", "b"])
        self.assertEqual("BLOCKED", result.status)
        self.assertFalse(result.satisfied)
        self.assertEqual(("b",), result.blocked_branches)

    def test_any_required_can_satisfy_without_erasing_other_branch(self):
        result = evaluate_join("ANY_REQUIRED", {
            "a": {"state": "COMPLETED"}, "b": {"state": "FAILED"}
        }, required_branches=["a", "b"])
        self.assertEqual("SATISFIED", result.status)
        self.assertEqual(("a",), result.completed_branches)
        self.assertEqual(("b",), result.blocked_branches)

    def test_unresolved_branch_blocks_any_required(self):
        result = evaluate_join("ANY_REQUIRED", {
            "a": {"state": "COMPLETED"},
            "b": {"state": "UNRESOLVED", "disposition": "CONFLICTING"},
        }, required_branches=["a", "b"])
        self.assertEqual("HUMAN_REVIEW_REQUIRED", result.status)
        self.assertFalse(result.satisfied)

    def test_quorum_validation_and_evaluation(self):
        result = evaluate_join("QUORUM", {
            "a": {"state": "COMPLETED"}, "b": {"state": "COMPLETED"},
            "c": {"state": "NOT_STARTED"},
        }, required_branches=["a", "b", "c"], quorum=2)
        self.assertTrue(result.satisfied)
        with self.assertRaises(ValueError):
            evaluate_join("QUORUM", {}, required_branches=["a"], quorum=0)

    def test_human_reconciliation_never_auto_satisfies(self):
        result = evaluate_join("HUMAN_RECONCILIATION", {
            "a": {"state": "COMPLETED"}
        }, required_branches=["a"])
        self.assertEqual("HUMAN_REVIEW_REQUIRED", result.status)
        self.assertFalse(result.satisfied)

    def test_invalid_branch_state_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_join("ALL_REQUIRED", {"a": {"state": "DONE"}},
                          required_branches=["a"])

    def test_loop_requires_bounds_and_timeout_route(self):
        good = {"loop_id": "L1", "exit_condition": "condition",
                "max_iterations": 3, "timeout_seconds": 60,
                "timeout_route": "REVIEW", "iteration_audit_event": "ITERATION"}
        self.assertEqual([], validate_loop(good))
        del good["timeout_route"]
        self.assertIn("TIMEOUT_ROUTE_REQUIRED", validate_loop(good))

    def test_subprocess_must_not_inherit_authority(self):
        contract = {"contract_id": "C1", "subprocess_id": "S1", "version": "1.0",
                    "input_schema": {"type": "object"}, "output_schema": {"type": "object"},
                    "failure_route": "PAUSE", "return_behavior": "RECORD",
                    "inherit_authority": True, "input_scope": ["case"],
                    "output_scope": ["finding"]}
        self.assertIn("IMPLICIT_AUTHORITY_INHERITANCE_PROHIBITED",
                      validate_subprocess_contract(contract))

    def test_subprocess_requires_explicit_version_and_scope(self):
        self.assertIn("VERSION_REQUIRED", validate_subprocess_contract({}))
        self.assertIn("INPUT_SCOPE_REQUIRED", validate_subprocess_contract({}))

    def test_event_correlation_and_expiry(self):
        expected = {"correlation_id": "corr-1", "event_type": "RESULT", "expires_at": 100}
        event = {"correlation_id": "corr-1", "event_type": "RESULT", "event_id": "evt-1"}
        self.assertEqual("MATCHED_PENDING_VALIDATION",
                         correlate_async_event(expected, event, now_epoch=90))
        self.assertEqual("CORRELATION_MISMATCH",
                         correlate_async_event(expected, {**event, "correlation_id": "other"},
                                               now_epoch=90))
        self.assertEqual("EXPIRED", correlate_async_event(expected, event, now_epoch=101))

    def test_async_wait_requires_duplicate_and_timeout_policy(self):
        self.assertIn("DUPLICATE_EVENT_POLICY_REQUIRED", validate_async_wait({}))
        self.assertIn("TIMEOUT_ROUTE_REQUIRED", validate_async_wait({}))


if __name__ == "__main__":
    unittest.main()

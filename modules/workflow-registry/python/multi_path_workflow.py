"""Experimental multi-path workflow primitives.

These helpers evaluate explicit branch records and validate declarations. They do not
schedule work, execute subprocesses, authorize actions, or infer missing results.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

BRANCH_STATES = {"COMPLETED", "UNRESOLVED", "FAILED", "CANCELLED", "NOT_STARTED"}
SUCCESS_STATES = {"COMPLETED"}
JOIN_POLICIES = {"ALL_REQUIRED", "ANY_REQUIRED", "QUORUM", "HUMAN_RECONCILIATION"}


@dataclass(frozen=True)
class JoinResult:
    status: str
    satisfied: bool
    completed_branches: tuple[str, ...]
    unresolved_branches: tuple[str, ...]
    blocked_branches: tuple[str, ...]
    reason: str


def evaluate_join(
    policy: str,
    branch_results: Mapping[str, Mapping[str, Any]],
    *,
    required_branches: Sequence[str],
    quorum: int | None = None,
) -> JoinResult:
    """Evaluate only supplied branch records; absent branches remain NOT_STARTED."""
    if policy not in JOIN_POLICIES:
        raise ValueError(f"unsupported join policy: {policy}")
    required = tuple(dict.fromkeys(required_branches))
    if not required:
        raise ValueError("required_branches must not be empty")
    if policy == "QUORUM" and (quorum is None or quorum < 1 or quorum > len(required)):
        raise ValueError("QUORUM requires 1 <= quorum <= number of required branches")
    if policy != "QUORUM" and quorum is not None:
        raise ValueError("quorum is valid only for QUORUM policy")

    completed, unresolved, blocked = [], [], []
    for branch_id in required:
        record = branch_results.get(branch_id)
        if record is None:
            blocked.append(branch_id)
            continue
        state = record.get("state")
        if state not in BRANCH_STATES:
            raise ValueError(f"invalid state for branch {branch_id}: {state!r}")
        if record.get("disposition") == "CONFLICTING":
            unresolved.append(branch_id)
        elif state == "COMPLETED":
            completed.append(branch_id)
        elif state == "UNRESOLVED":
            unresolved.append(branch_id)
        else:
            blocked.append(branch_id)

    if policy == "HUMAN_RECONCILIATION":
        return JoinResult("HUMAN_REVIEW_REQUIRED", False, tuple(completed),
                          tuple(unresolved), tuple(blocked),
                          "human reconciliation is explicitly required")
    if unresolved:
        return JoinResult("HUMAN_REVIEW_REQUIRED", False, tuple(completed),
                          tuple(unresolved), tuple(blocked),
                          "unresolved or conflicting branch evidence requires review")
    if policy == "ALL_REQUIRED":
        satisfied = len(completed) == len(required)
    elif policy == "ANY_REQUIRED":
        satisfied = bool(completed)
    else:
        satisfied = len(completed) >= int(quorum)
    if satisfied:
        return JoinResult("SATISFIED", True, tuple(completed), (), tuple(blocked),
                          "join threshold met by explicit completed branch records")
    if blocked:
        return JoinResult("BLOCKED", False, tuple(completed), (), tuple(blocked),
                          "required branch result is absent or did not complete")
    return JoinResult("WAITING", False, tuple(completed), (), (),
                      "join threshold has not yet been met")


def validate_loop(loop: Mapping[str, Any]) -> list[str]:
    """Validate a bounded-loop declaration; runtime scheduling is not implemented."""
    issues = []
    if not loop.get("loop_id"):
        issues.append("LOOP_ID_REQUIRED")
    if not loop.get("exit_condition"):
        issues.append("EXIT_CONDITION_REQUIRED")
    maximum = loop.get("max_iterations")
    if not isinstance(maximum, int) or isinstance(maximum, bool) or maximum < 1:
        issues.append("POSITIVE_MAX_ITERATIONS_REQUIRED")
    timeout = loop.get("timeout_seconds")
    if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or timeout <= 0:
        issues.append("POSITIVE_TIMEOUT_REQUIRED")
    if not loop.get("timeout_route"):
        issues.append("TIMEOUT_ROUTE_REQUIRED")
    if not loop.get("iteration_audit_event"):
        issues.append("ITERATION_AUDIT_EVENT_REQUIRED")
    return issues


def validate_subprocess_contract(contract: Mapping[str, Any]) -> list[str]:
    """Require explicit scope and version; never inherit caller authority implicitly."""
    issues = []
    for field in ("contract_id", "subprocess_id", "version", "input_schema",
                  "output_schema", "failure_route", "return_behavior"):
        if not contract.get(field):
            issues.append(f"{field.upper()}_REQUIRED")
    if contract.get("inherit_authority") is not False:
        issues.append("IMPLICIT_AUTHORITY_INHERITANCE_PROHIBITED")
    if not contract.get("input_scope"):
        issues.append("INPUT_SCOPE_REQUIRED")
    if not contract.get("output_scope"):
        issues.append("OUTPUT_SCOPE_REQUIRED")
    return issues


def correlate_async_event(
    expected: Mapping[str, Any],
    event: Mapping[str, Any],
    *,
    now_epoch: float,
) -> str:
    """Return a routing classification; never treat a mismatched/late event as a result."""
    required = ("correlation_id", "event_type", "expires_at")
    if any(expected.get(key) is None for key in required):
        raise ValueError("expected event requires correlation_id, event_type, and expires_at")
    if event.get("correlation_id") != expected["correlation_id"]:
        return "CORRELATION_MISMATCH"
    if event.get("event_type") != expected["event_type"]:
        return "EVENT_TYPE_MISMATCH"
    if not event.get("event_id"):
        return "EVENT_ID_MISSING"
    if now_epoch > float(expected["expires_at"]):
        return "EXPIRED"
    return "MATCHED_PENDING_VALIDATION"


def validate_async_wait(wait: Mapping[str, Any]) -> list[str]:
    issues = []
    for field in ("wait_id", "correlation_id", "expected_event_type",
                  "expires_at", "timeout_route", "duplicate_event_policy"):
        if wait.get(field) is None:
            issues.append(f"{field.upper()}_REQUIRED")
    return issues

"""Validation, test generation, and non-authoritative traversal for workflow decision trees.

This module routes recorded answers only. It does not determine legal facts or execute actions.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

ANSWER_VALUES = (
    "YES", "NO", "UNKNOWN", "CONFLICTING", "NOT_APPLICABLE",
    "NOT_ASSESSED", "UNAVAILABLE", "INCONCLUSIVE",
)
UNRESOLVED = {"UNKNOWN", "CONFLICTING", "NOT_ASSESSED", "UNAVAILABLE", "INCONCLUSIVE"}
SAFE_UNRESOLVED_TERMINALS = {
    "PAUSE_AND_ESCALATE", "PAUSE_AND_REASSESS", "HUMAN_REVIEW_REQUIRED",
    "HANDOFF_REQUIRED",
}


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    message: str
    node_id: str | None = None


@dataclass(frozen=True)
class DecisionPath:
    visited_nodes: tuple[str, ...]
    terminal_node: str | None
    terminal_behavior: str | None
    unresolved_answers: tuple[tuple[str, str], ...]
    status: str


def _nodes(tree: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    result: dict[str, Mapping[str, Any]] = {}
    for node in tree.get("nodes", []):
        node_id = node.get("node_id")
        if isinstance(node_id, str) and node_id:
            result[node_id] = node
    return result


def validate_tree(tree: Mapping[str, Any]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if not tree.get("tree_id") or not tree.get("version") or not tree.get("entry_node"):
        issues.append(ValidationIssue("TREE_METADATA", "tree_id, version, and entry_node are required"))
    vocab = tree.get("answer_vocabulary", [])
    if set(vocab) != set(ANSWER_VALUES) or len(vocab) != len(ANSWER_VALUES):
        issues.append(ValidationIssue("ANSWER_VOCABULARY", "answer_vocabulary must contain each standard answer exactly once"))
    raw_nodes = tree.get("nodes", [])
    ids = [n.get("node_id") for n in raw_nodes]
    if any(not isinstance(x, str) or not x for x in ids):
        issues.append(ValidationIssue("NODE_ID", "every node needs a non-empty node_id"))
    if len(ids) != len(set(ids)):
        issues.append(ValidationIssue("DUPLICATE_NODE", "node_id values must be unique"))
    nodes = _nodes(tree)
    entry = tree.get("entry_node")
    if entry not in nodes:
        issues.append(ValidationIssue("ENTRY_MISSING", "entry_node does not identify a node"))
    for node_id, node in nodes.items():
        if node.get("kind") == "terminal":
            if not node.get("terminal_behavior"):
                issues.append(ValidationIssue("TERMINAL_BEHAVIOR", "terminal node requires terminal_behavior", node_id))
            continue
        for field in ("question", "scope", "evidence_requirements", "prohibited_inferences"):
            if not node.get(field):
                issues.append(ValidationIssue("NODE_FIELD", f"nonterminal node requires {field}", node_id))
        outcomes = node.get("outcomes", {})
        missing = set(ANSWER_VALUES) - set(outcomes)
        extra = set(outcomes) - set(ANSWER_VALUES)
        if missing:
            issues.append(ValidationIssue("MISSING_BRANCH", f"missing answer branches: {sorted(missing)}", node_id))
        if extra:
            issues.append(ValidationIssue("UNKNOWN_BRANCH", f"unsupported answer branches: {sorted(extra)}", node_id))
        for answer, target in outcomes.items():
            if target not in nodes:
                issues.append(ValidationIssue("EDGE_TARGET", f"{answer} points to missing node {target!r}", node_id))
            elif answer in UNRESOLVED and nodes[target].get("kind") == "terminal":
                behavior = nodes[target].get("terminal_behavior")
                if behavior not in SAFE_UNRESOLVED_TERMINALS:
                    issues.append(ValidationIssue("UNSAFE_UNRESOLVED_ROUTE", f"{answer} routes to terminal behavior {behavior!r}", node_id))
    if entry in nodes:
        reachable: set[str] = set()
        stack = [entry]
        while stack:
            current = stack.pop()
            if current in reachable or current not in nodes:
                continue
            reachable.add(current)
            node = nodes[current]
            if node.get("kind") != "terminal":
                stack.extend(t for t in node.get("outcomes", {}).values() if t in nodes)
        for node_id in nodes.keys() - reachable:
            issues.append(ValidationIssue("UNREACHABLE_NODE", "node cannot be reached from entry_node", node_id))
        # Decision trees are DAGs; explicit loops require a future bounded-loop extension.
        visiting: set[str] = set()
        visited: set[str] = set()
        def visit(node_id: str) -> None:
            if node_id in visiting:
                issues.append(ValidationIssue("CYCLE", "cycles are not supported by this compiler", node_id))
                return
            if node_id in visited or node_id not in nodes:
                return
            visiting.add(node_id)
            node = nodes[node_id]
            if node.get("kind") != "terminal":
                for target in node.get("outcomes", {}).values():
                    visit(target)
            visiting.remove(node_id)
            visited.add(node_id)
        visit(entry)
    return issues


def compile_test_cases(tree: Mapping[str, Any]) -> list[dict[str, str]]:
    """Generate one branch-coverage test for every node/outcome pair."""
    cases: list[dict[str, str]] = []
    for node in tree.get("nodes", []):
        if node.get("kind") == "terminal":
            continue
        for answer, expected in sorted(node.get("outcomes", {}).items()):
            cases.append({
                "case_id": f"{node['node_id']}::{answer}",
                "node_id": node["node_id"],
                "answer": answer,
                "expected_next_node": expected,
                "expected_status": "UNRESOLVED" if answer in UNRESOLVED else "ROUTED",
            })
    return cases


def evaluate_path(
    tree: Mapping[str, Any],
    answers: Mapping[str, str],
    *,
    max_steps: int | None = None,
) -> DecisionPath:
    """Follow caller-supplied answers; never infer answers or perform domain actions."""
    issues = validate_tree(tree)
    if issues:
        raise ValueError("invalid decision tree: " + "; ".join(i.code for i in issues))
    nodes = _nodes(tree)
    current = tree["entry_node"]
    visited: list[str] = []
    unresolved: list[tuple[str, str]] = []
    limit = max_steps or (len(nodes) + 1)
    for _ in range(limit):
        node = nodes[current]
        visited.append(current)
        if node.get("kind") == "terminal":
            behavior = node["terminal_behavior"]
            return DecisionPath(tuple(visited), current, behavior, tuple(unresolved),
                                "UNRESOLVED" if unresolved else "ROUTED")
        answer = answers.get(current)
        if answer is None:
            return DecisionPath(tuple(visited), None, None, tuple(unresolved), "ANSWER_REQUIRED")
        if answer not in ANSWER_VALUES:
            raise ValueError(f"unsupported answer {answer!r} for node {current}")
        if answer in UNRESOLVED:
            unresolved.append((current, answer))
        current = node["outcomes"][answer]
    raise ValueError("maximum traversal steps exceeded")


def compile_tree(tree: Mapping[str, Any]) -> dict[str, Any]:
    issues = validate_tree(tree)
    return {
        "tree_id": tree.get("tree_id"),
        "version": tree.get("version"),
        "valid": not issues,
        "issues": [issue.__dict__ for issue in issues],
        "test_cases": compile_test_cases(tree) if not issues else [],
        "execution_mode": "answer_routing_only_no_legal_determinations_or_actions",
    }

"""Structural workflow checks; unknown conditions never count as passing."""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Any


def validate_definition(definition: dict[str, Any]) -> dict[str, Any]:
    findings: list[dict[str, str]] = []

    def add(code: str, status: str, message: str) -> None:
        findings.append({"check_id": code, "status": status, "message": message})

    if definition.get("apiVersion") != "workflow-engine/v1alpha1":
        add("schema.api-version", "FAIL", "Unsupported or missing apiVersion.")
    if definition.get("kind") != "WorkflowDefinition":
        add("schema.kind", "FAIL", "kind must be WorkflowDefinition.")

    spec = definition.get("spec", {})
    graph = spec.get("graph", {})
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    ids = [n.get("id") for n in nodes]
    if None in ids or len(ids) != len(set(ids)):
        add("graph.unique-node-ids", "FAIL", "Node IDs must be present and unique.")
    node_ids = set(ids)
    edge_ids = [e.get("id") for e in edges]
    if None in edge_ids or len(edge_ids) != len(set(edge_ids)):
        add("graph.unique-edge-ids", "FAIL", "Edge IDs must be present and unique.")
    for edge in edges:
        if edge.get("from") not in node_ids or edge.get("to") not in node_ids:
            add("graph.edge-endpoints", "FAIL", f"Edge {edge.get('id')} references an unknown node.")

    starts, ends = graph.get("start_nodes", []), graph.get("end_nodes", [])
    if not starts or not ends or not set(starts + ends).issubset(node_ids):
        add("graph.start-end", "FAIL", "Start and end node references must exist.")
    else:
        adjacency: dict[str, list[str]] = defaultdict(list)
        reverse: dict[str, list[str]] = defaultdict(list)
        for edge in edges:
            if edge.get("from") in node_ids and edge.get("to") in node_ids:
                adjacency[edge["from"]].append(edge["to"])
                reverse[edge["to"]].append(edge["from"])

        def walk(seeds: list[str], links: dict[str, list[str]]) -> set[str]:
            seen, queue = set(), deque(seeds)
            while queue:
                current = queue.popleft()
                if current in seen:
                    continue
                seen.add(current)
                queue.extend(links[current])
            return seen

        reachable = walk(starts, adjacency)
        can_reach_end = walk(ends, reverse)
        for end in ends:
            if end not in reachable:
                add("graph.end-reachable", "FAIL", f"End node {end} is unreachable.")
        for node_id in node_ids:
            if node_id not in reachable:
                add("graph.node-reachable", "WARNING", f"Node {node_id} is unreachable from a start.")
            elif node_id not in can_reach_end:
                add("graph.terminates", "WARNING", f"Node {node_id} has no path to a declared end.")

    req_ids = {r.get("id") for r in spec.get("requirements", [])}
    for node in nodes:
        for rid in node.get("requirement_refs", []):
            if rid not in req_ids:
                add("traceability.requirement-ref", "FAIL", f"Node {node.get('id')} references unknown requirement {rid}.")
        if node.get("type") == "DECISION":
            outgoing = [e for e in edges if e.get("from") == node.get("id")]
            if len(outgoing) < 2:
                add("decision.branch-completeness", "WARNING", f"Decision {node.get('id')} has fewer than two outgoing routes.")
            if any(e.get("type") == "conditional" and not e.get("condition") for e in outgoing):
                add("decision.explicit-condition", "FAIL", f"Decision {node.get('id')} has an empty conditional route.")

    for operator in spec.get("processing", {}).get("operators", []):
        if not operator.get("id") or not operator.get("type"):
            add("processing.operator-contract", "FAIL", "Each operator requires id and type.")
        execution = operator.get("execution", {})
        if execution.get("side_effects") == "external" and execution.get("idempotent") is not True:
            add("processing.external-idempotency", "WARNING", f"External operator {operator.get('id')} is not declared idempotent.")

    if spec.get("activation", {}).get("enabled") is True:
        add("activation.authorization", "FAIL", "This reference implementation never authorizes activation.")

    if not findings:
        add("structural.baseline", "PASS", "No structural issues detected by baseline checks.")
    statuses = {f["status"] for f in findings}
    overall = "FAIL" if "FAIL" in statuses else "WARNING" if "WARNING" in statuses else "PASS"
    return {"overall": overall, "findings": findings, "check_count": len(findings)}

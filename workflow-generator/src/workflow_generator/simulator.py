"""Deterministic graph-path simulator for design-time scenario exploration."""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Any


def enumerate_paths(definition: dict[str, Any], *, max_paths: int = 100, max_depth: int = 100) -> dict[str, Any]:
    graph = definition.get("spec", {}).get("graph", {})
    nodes = {n["id"]: n for n in graph.get("nodes", []) if n.get("id")}
    outgoing: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for edge in graph.get("edges", []):
        if edge.get("from") in nodes and edge.get("to") in nodes:
            outgoing[edge["from"]].append(edge)
    ends = set(graph.get("end_nodes", []))
    results, truncated = [], False
    queue = deque((start, [start], []) for start in graph.get("start_nodes", []))
    while queue:
        current, path, edge_path = queue.popleft()
        if current in ends:
            results.append({"node_path": path, "edge_path": edge_path, "outcome": "terminal-reached"})
            if len(results) >= max_paths:
                truncated = bool(queue)
                break
            continue
        if len(path) >= max_depth:
            results.append({"node_path": path, "edge_path": edge_path, "outcome": "depth-limit"})
            continue
        for edge in outgoing[current]:
            # Branch conditions are not evaluated; each edge is explored as a possible route.
            queue.append((edge["to"], path + [edge["to"]], edge_path + [edge["id"]]))
    return {
        "mode": "topology-only",
        "warning": "Conditions, operator effects, timing, concurrency, and external systems are not executed or predicted.",
        "paths": results,
        "truncated": truncated,
        "limits": {"max_paths": max_paths, "max_depth": max_depth},
    }

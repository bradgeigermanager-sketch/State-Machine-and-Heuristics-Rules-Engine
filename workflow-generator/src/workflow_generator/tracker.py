"""Generate read-only tracker projections from a workflow definition."""
from __future__ import annotations

from typing import Any


def tracker_projection(definition: dict[str, Any]) -> dict[str, Any]:
    spec = definition.get("spec", {})
    graph = spec.get("graph", {})
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    return {
        "workflow_id": definition.get("metadata", {}).get("id"),
        "definition_version": definition.get("metadata", {}).get("version"),
        "projection_only": True,
        "warning": "This is a design-time tracker scaffold, not live execution state.",
        "columns": ["work_item_id", "task_id", "task_name", "task_type", "assigned_role", "requirement_refs"],
        "tasks": [
            {
                "task_id": node.get("id"),
                "task_name": node.get("name"),
                "task_type": node.get("type"),
                "assigned_role": node.get("assignment", {}).get("role"),
                "requirement_refs": node.get("requirement_refs", []),
                "predecessors": [edge["from"] for edge in edges if edge.get("to") == node.get("id")],
                "successors": [edge["to"] for edge in edges if edge.get("from") == node.get("id")],
            }
            for node in nodes if node.get("type") not in {"START", "END"}
        ],
    }

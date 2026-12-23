"""Build a conservative draft workflow from a normalized requirements register."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from . import __version__


_ALLOWED_NODE_TYPES = {
    "TASK", "SUBPROCESS", "DECISION", "GATE", "PARALLEL_SPLIT", "PARALLEL_JOIN",
    "EVENT_WAIT", "EVENT_EMIT", "TIMER", "DELAY", "HUMAN_REVIEW", "APPROVAL",
    "TRANSFORM", "VALIDATE", "COMPENSATE", "QUEUE", "DISPATCH", "CHECKPOINT",
    "ESCALATE", "TERMINATE", "CANCEL",
}


def _slug(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-") or "step"


def _build_graph(process: dict[str, Any], requirements: list[dict[str, Any]]) -> dict[str, Any]:
    steps = process.get("steps") or []
    if not steps:
        steps = [
            {"id": "capture", "name": "Review and confirm supplied requirements", "type": "TASK",
             "requirement_refs": [r["id"] for r in requirements], "role": "TODO"},
            {"id": "validate", "name": "Validate requirements completeness", "type": "VALIDATE", "depends_on": ["capture"]},
            {"id": "review", "name": "Resolve material gaps and review workflow design", "type": "HUMAN_REVIEW", "depends_on": ["validate"]},
        ]

    nodes = [{"id": "node.start", "type": "START", "name": "Start"}]
    nodes.extend([
        {
            "id": f"node.{_slug(str(step['id']))}",
            "type": step.get("type", "TASK") if step.get("type", "TASK") in _ALLOWED_NODE_TYPES else "TASK",
            "name": step.get("name", str(step["id"])),
            "requirement_refs": step.get("requirement_refs", []),
            "inputs": step.get("inputs", []),
            "outputs": step.get("outputs", []),
            "assignment": {"role": step.get("role"), "accountable_actor": step.get("accountable_actor")},
            "preconditions": step.get("preconditions", []),
            "postconditions": step.get("postconditions", []),
            "evidence": step.get("evidence", []),
            "execution": step.get("execution", {"idempotent": None, "side_effects": "unknown"}),
            "failure_routes": step.get("failure_routes", []),
        }
        for step in steps
    ])
    nodes.append({"id": "node.end", "type": "END", "name": "End"})

    step_ids = {str(step["id"]): f"node.{_slug(str(step['id']))}" for step in steps}
    edges: list[dict[str, Any]] = []
    explicit_edges = process.get("edges") or []
    if explicit_edges:
        for index, edge in enumerate(explicit_edges, 1):
            source = "node.start" if edge.get("from") == "$start" else "node.end" if edge.get("from") == "$end" else step_ids.get(str(edge.get("from")), str(edge.get("from")))
            target = "node.start" if edge.get("to") == "$start" else "node.end" if edge.get("to") == "$end" else step_ids.get(str(edge.get("to")), str(edge.get("to")))
            item = {"id": edge.get("id", f"edge.explicit-{index}"), "type": edge.get("type", "control"), "from": source, "to": target}
            if "condition" in edge:
                item["condition"] = edge["condition"]
            if "trigger" in edge:
                item["trigger"] = edge["trigger"]
            edges.append(item)
    else:
        for step in steps:
            sid = step_ids[str(step["id"])]
            dependencies = step.get("depends_on", [])
            for dep in dependencies:
                edges.append({"id": f"edge.{_slug(str(dep))}-{_slug(str(step['id']))}",
                              "type": "control", "from": step_ids.get(str(dep), f"node.{_slug(str(dep))}"), "to": sid})
        roots = [step_ids[str(s["id"])] for s in steps if not s.get("depends_on")]
        sinks = [step_ids[str(s["id"])] for s in steps
                 if not any(str(s["id"]) in [str(d) for d in other.get("depends_on", [])] for other in steps)]
        for index, root in enumerate(roots, 1):
            edges.append({"id": f"edge.start-{index}", "type": "control", "from": "node.start", "to": root})
        for index, sink in enumerate(sinks, 1):
            edges.append({"id": f"edge.end-{index}", "type": "control", "from": sink, "to": "node.end"})

    return {"start_nodes": ["node.start"], "end_nodes": ["node.end"], "nodes": nodes, "edges": edges}


def build_definition(
    register: dict[str, Any],
    *,
    name: str | None = None,
    domain: str = "unspecified",
) -> dict[str, Any]:
    process = register.get("process", {})
    title = name or process.get("name") or "Generated Workflow"
    workflow_id = f"generated.{_slug(title)}"
    reqs = register.get("requirements", [])
    graph = _build_graph(process, reqs)
    actors = process.get("actors", [])
    processing = process.get("processing", {
        "mode": "none", "operators": [], "delivery_semantics": "not_applicable", "lineage_required": True,
    })
    warnings = ["Generated draft only; no execution authorization is implied."]
    if not process.get("steps"):
        warnings.append("No structured process steps were supplied; placeholder analysis/review steps were generated.")
    if process.get("steps") and len(graph["nodes"]) > 3 and not process.get("edges") and not any(s.get("depends_on") for s in process.get("steps", [])):
        warnings.append("No dependencies were supplied; steps are modeled as independent branches rather than inventing an order.")
    return {
        "apiVersion": "workflow-engine/v1alpha1",
        "kind": "WorkflowDefinition",
        "metadata": {
            "id": workflow_id, "name": title, "version": "0.1.0", "status": "draft",
            "domain": domain, "description": process.get("description", "Conservatively generated draft; review all TODOs and open questions."),
            "tags": ["generated", "draft"],
            "provenance": {
                "generation_id": register.get("generation_id", "GEN-UNKNOWN"),
                "source_refs": [register.get("source", {}).get("ref", "unknown")],
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "generator_version": __version__,
            },
            "compatibility": {"migration_policy": "pin_existing_runs"},
        },
        "spec": {
            "purpose": process.get("purpose", f"TODO: confirm intended outcome for {title}."),
            "scope": process.get("scope", {"included": [], "excluded": []}),
            "triggers": process.get("triggers", [{"id": "trigger.manual", "type": "manual"}]),
            "work_item": process.get("work_item", {
                "entity_type": "TODO", "identity": {"strategy": "stable_unique_id", "fields": ["TODO"]},
                "cardinality": "one",
            }),
            "outcomes": process.get("outcomes", {"success": [], "partial": [], "failure": [], "cancelled": []}),
            "requirements": reqs,
            "actors": actors,
            "policies": process.get("policies", []),
            "data_contracts": process.get("data_contracts", []),
            "artifacts": process.get("artifacts", [{"id": "source-material", "type": "source"},
                                                   {"id": "validation-report", "type": "validation-report"}]),
            "graph": graph,
            "processing": processing,
            "runtime": process.get("runtime", {
                "concurrency": {"max_active_tasks": 1, "fairness_policy": "unspecified"},
                "scheduling": {"deadlines": [], "timers": []},
                "retries": {"max_attempts": 0, "backoff": "none"},
                "checkpointing": {"enabled": False},
                "cancellation": {"policy": "manual-review-required"},
                "compensation": [],
            }),
            "observability": process.get("observability", {
                "events": ["run.created", "task.started", "task.completed"], "metrics": [],
                "audit_requirements": ["source-to-requirement-traceability"],
            }),
            "generated_views": process.get("generated_views", {
                "master_tracker": True, "task_queue": True, "kanban": False,
                "hold_register": True, "batch_view": False, "lineage_view": True, "exception_view": True,
            }),
            "validation": {
                "required_checks": ["schema", "graph", "requirement_traceability", "policy", "security", "failure_paths"],
                "unresolved_questions": register.get("open_questions", []),
                "assumptions": register.get("assumptions", []),
                "warnings": warnings,
                "approval_required": True,
            },
            "activation": {"enabled": False, "approved_definition_digest": None, "approved_by": None, "approved_at": None},
        },
    }

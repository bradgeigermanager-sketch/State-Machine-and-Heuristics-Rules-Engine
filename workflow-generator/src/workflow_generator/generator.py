"""Build a conservative draft workflow from a normalized requirements register."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from . import __version__
from .requirements import infer_workflow_identity


def build_definition(
    register: dict[str, Any],
    *,
    name: str | None = None,
    domain: str = "unspecified",
) -> dict[str, Any]:
    workflow_id, title = infer_workflow_identity(register, name)
    reqs = register.get("requirements", [])
    nodes = [
        {
            "id": "node.start", "type": "START", "name": "Start",
            "requirement_refs": [], "inputs": [], "outputs": [],
        },
        {
            "id": "node.capture", "type": "TASK", "name": "Review and confirm supplied requirements",
            "requirement_refs": [r["id"] for r in reqs],
            "inputs": ["source-material"], "outputs": ["confirmed-requirements"],
            "assignment": {"role": "TODO", "accountable_actor": None},
            "preconditions": ["Source material is available."],
            "postconditions": ["Requirements have been reviewed or explicitly left unresolved."],
            "evidence": ["Requirements review record"],
            "execution": {"idempotent": True, "side_effects": "none", "timeout": None, "retry_policy": None},
            "failure_routes": [],
        },
        {
            "id": "node.validate", "type": "VALIDATE", "name": "Validate requirements completeness",
            "requirement_refs": [], "inputs": ["confirmed-requirements"],
            "outputs": ["validation-report"], "validation_profile": "requirements-completeness",
            "failure_routes": ["node.review"],
        },
        {
            "id": "node.review", "type": "HUMAN_REVIEW", "name": "Resolve material gaps and approve workflow design",
            "requirement_refs": [], "inputs": ["validation-report"],
            "outputs": ["review-disposition"], "assignment": {"role": "Domain reviewer"},
            "evidence": ["Review disposition and unresolved-gap register"],
        },
        {"id": "node.end", "type": "END", "name": "Draft package ready for review",
         "requirement_refs": [], "inputs": [], "outputs": []},
    ]
    edges = [
        {"id": "edge.start-capture", "type": "control", "from": "node.start", "to": "node.capture"},
        {"id": "edge.capture-validate", "type": "control", "from": "node.capture", "to": "node.validate"},
        {"id": "edge.validate-review", "type": "control", "from": "node.validate", "to": "node.review"},
        {"id": "edge.review-end", "type": "control", "from": "node.review", "to": "node.end"},
    ]
    return {
        "apiVersion": "workflow-engine/v1alpha1",
        "kind": "WorkflowDefinition",
        "metadata": {
            "id": workflow_id, "name": title, "version": "0.1.0", "status": "draft",
            "domain": domain, "description": "Conservatively generated draft; review all TODOs and open questions.",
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
            "purpose": f"TODO: confirm intended outcome for {title}.",
            "scope": {"included": [], "excluded": []},
            "triggers": [{"id": "trigger.manual", "type": "manual"}],
            "work_item": {
                "entity_type": "TODO", "identity": {"strategy": "stable_unique_id", "fields": ["TODO"]},
                "cardinality": "one",
            },
            "outcomes": {"success": [], "partial": [], "failure": [], "cancelled": []},
            "requirements": reqs,
            "actors": [],
            "policies": [],
            "data_contracts": [],
            "artifacts": [{"id": "source-material", "type": "source"},
                          {"id": "validation-report", "type": "validation-report"}],
            "graph": {"start_nodes": ["node.start"], "end_nodes": ["node.end"], "nodes": nodes, "edges": edges},
            "processing": {"mode": "none", "operators": [], "delivery_semantics": "not_applicable", "lineage_required": True},
            "runtime": {
                "concurrency": {"max_active_tasks": 1, "fairness_policy": "unspecified"},
                "scheduling": {"deadlines": [], "timers": []},
                "retries": {"max_attempts": 0, "backoff": "none"},
                "checkpointing": {"enabled": False},
                "cancellation": {"policy": "manual-review-required"},
                "compensation": [],
            },
            "observability": {"events": ["run.created", "task.started", "task.completed"], "metrics": [],
                              "audit_requirements": ["source-to-requirement-traceability"]},
            "generated_views": {"master_tracker": True, "task_queue": True, "kanban": False,
                                "hold_register": True, "batch_view": False, "lineage_view": True,
                                "exception_view": True},
            "validation": {
                "required_checks": ["schema", "graph", "requirement_traceability", "policy", "security", "failure_paths"],
                "unresolved_questions": register.get("open_questions", []),
                "assumptions": register.get("assumptions", []),
                "warnings": ["Generated draft only; no execution authorization is implied."],
                "approval_required": True,
            },
            "activation": {"enabled": False, "approved_definition_digest": None, "approved_by": None, "approved_at": None},
        },
    }

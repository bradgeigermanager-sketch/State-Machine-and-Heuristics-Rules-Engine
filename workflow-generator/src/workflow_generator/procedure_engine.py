"""Conservative in-memory procedure-run engine; no external actions or authorization."""
from __future__ import annotations
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

class ProcedureError(ValueError):
    """Raised when a procedure definition or run transition is invalid."""

CHECK_RESULTS = {"PASS", "FAIL", "WARNING", "UNKNOWN", "NOT_APPLICABLE"}

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()

def validate_procedure(definition: dict[str, Any]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    if definition.get("apiVersion") != "framework-procedures/v1alpha1":
        findings.append({"code": "procedure.api_version", "message": "Unsupported apiVersion."})
    if definition.get("kind") != "ProcedureDefinition":
        findings.append({"code": "procedure.kind", "message": "kind must be ProcedureDefinition."})
    metadata, spec = definition.get("metadata", {}), definition.get("spec", {})
    if not metadata.get("id") or not metadata.get("version"):
        findings.append({"code": "procedure.identity", "message": "metadata.id and metadata.version are required."})
    steps = spec.get("steps", [])
    ids, orders = [s.get("id") for s in steps], [s.get("order") for s in steps]
    if not steps:
        findings.append({"code": "procedure.steps_required", "message": "At least one step is required."})
    if None in ids or len(ids) != len(set(ids)):
        findings.append({"code": "procedure.unique_step_ids", "message": "Step IDs must be present and unique."})
    if None in orders or len(orders) != len(set(orders)):
        findings.append({"code": "procedure.unique_step_order", "message": "Step order values must be present and unique."})
    known = set(ids)
    for step in steps:
        for dependency in step.get("depends_on", []):
            if dependency not in known:
                findings.append({"code": "procedure.dangling_dependency", "message": f"Step {step.get('id')} depends on unknown step {dependency}."})
            elif dependency == step.get("id"):
                findings.append({"code": "procedure.self_dependency", "message": f"Step {step.get('id')} cannot depend on itself."})
    positions = {s.get("id"): s.get("order") for s in steps}
    for step in steps:
        for dependency in step.get("depends_on", []):
            if dependency in positions and positions[dependency] >= step.get("order", 0):
                findings.append({"code": "procedure.dependency_order", "message": f"Dependency {dependency} must precede {step.get('id')}."})
    return findings

def create_run(definition: dict[str, Any], *, initiated_by: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
    findings = validate_procedure(definition)
    if findings:
        raise ProcedureError("Invalid procedure definition: " + "; ".join(x["message"] for x in findings))
    if not initiated_by.strip():
        raise ProcedureError("initiated_by is required.")
    steps = sorted(definition["spec"]["steps"], key=lambda x: x["order"])
    now = _now()
    run = {"apiVersion":"framework-procedures/v1alpha1","kind":"ProcedureExecution","id":"proc-run-"+uuid4().hex,
           "procedure_ref":{"id":definition["metadata"]["id"],"version":definition["metadata"]["version"]},
           "status":"IN_PROGRESS","initiated_by":initiated_by,"context":deepcopy(context or {}),
           "current_step_id":None,"steps":{s["id"]:{"status":"PENDING","checks":{},"evidence_refs":[],"started_at":None,"completed_at":None} for s in steps},
           "events":[],"created_at":now,"updated_at":now}
    _append(run,"RUN_CREATED",{"initiated_by":initiated_by,"procedure_ref":run["procedure_ref"]})
    return run

def _append(run: dict[str, Any], event_type: str, data: dict[str, Any]) -> None:
    run["events"].append({"sequence":len(run["events"])+1,"event":event_type,"at":_now(),"data":deepcopy(data)})
    run["updated_at"] = run["events"][-1]["at"]

def _definition_step(definition: dict[str, Any], step_id: str) -> dict[str, Any]:
    for step in definition["spec"]["steps"]:
        if step["id"] == step_id:
            return step
    raise ProcedureError(f"Unknown procedure step: {step_id}")

def start_step(definition: dict[str, Any], run: dict[str, Any], step_id: str) -> dict[str, Any]:
    if run["status"] != "IN_PROGRESS":
        raise ProcedureError("Run is not in progress.")
    if run.get("current_step_id") is not None:
        raise ProcedureError("Another procedure step is already in progress.")
    step, state = _definition_step(definition, step_id), run["steps"][step_id]
    if state["status"] != "PENDING":
        raise ProcedureError("Only pending steps can be started.")
    for dependency in step.get("depends_on", []):
        if run["steps"][dependency]["status"] != "COMPLETED":
            raise ProcedureError(f"Dependency {dependency} is not complete.")
    for prior in sorted(definition["spec"]["steps"], key=lambda x: x["order"]):
        if prior["order"] >= step["order"]:
            break
        if prior.get("required", True) and run["steps"][prior["id"]]["status"] != "COMPLETED":
            raise ProcedureError(f"Required prior step {prior['id']} is not complete.")
    state["status"], state["started_at"] = "IN_PROGRESS", _now()
    run["current_step_id"] = step_id
    _append(run,"STEP_STARTED",{"step_id":step_id})
    return run

def record_check(definition: dict[str, Any], run: dict[str, Any], step_id: str, check_id: str, result: str, *, note: str = "") -> dict[str, Any]:
    if result not in CHECK_RESULTS:
        raise ProcedureError(f"Invalid check result: {result}")
    step = _definition_step(definition, step_id)
    if check_id not in step.get("required_checks", []):
        raise ProcedureError(f"Check {check_id} is not declared for step {step_id}.")
    if run["steps"][step_id]["status"] != "IN_PROGRESS":
        raise ProcedureError("Checks can only be recorded for an in-progress step.")
    run["steps"][step_id]["checks"][check_id] = {"result":result,"note":note,"recorded_at":_now()}
    _append(run,"CHECK_RECORDED",{"step_id":step_id,"check_id":check_id,"result":result,"note":note})
    return run

def add_evidence(definition: dict[str, Any], run: dict[str, Any], step_id: str, evidence_ref: str) -> dict[str, Any]:
    step = _definition_step(definition, step_id)
    if evidence_ref not in step.get("required_evidence", []):
        raise ProcedureError(f"Evidence reference {evidence_ref} is not declared for step {step_id}.")
    if run["steps"][step_id]["status"] != "IN_PROGRESS":
        raise ProcedureError("Evidence can only be attached to an in-progress step.")
    refs = run["steps"][step_id]["evidence_refs"]
    if evidence_ref not in refs:
        refs.append(evidence_ref)
        _append(run,"EVIDENCE_ATTACHED",{"step_id":step_id,"evidence_ref":evidence_ref})
    return run

def complete_step(definition: dict[str, Any], run: dict[str, Any], step_id: str, *, outcome: str = "COMPLETED", exception_ref: str | None = None) -> dict[str, Any]:
    if outcome not in {"COMPLETED","FAILED","HELD"}:
        raise ProcedureError("Step outcome must be COMPLETED, FAILED, or HELD.")
    step, state = _definition_step(definition, step_id), run["steps"][step_id]
    if state["status"] != "IN_PROGRESS":
        raise ProcedureError("Only an in-progress step can be completed.")
    missing_checks = [c for c in step.get("required_checks",[]) if c not in state["checks"]]
    failed_checks = [c for c,v in state["checks"].items() if v["result"] != "PASS"]
    missing_evidence = [e for e in step.get("required_evidence",[]) if e not in state["evidence_refs"]]
    if outcome == "COMPLETED" and (missing_checks or failed_checks or missing_evidence):
        raise ProcedureError(f"Gate blocked; missing_checks={missing_checks}, non_passing_checks={failed_checks}, missing_evidence={missing_evidence}.")
    state["status"], state["completed_at"] = outcome, _now()
    _append(run,"STEP_"+outcome,{"step_id":step_id,"exception_ref":exception_ref})
    run["current_step_id"] = None
    if outcome == "FAILED": run["status"] = "FAILED"
    if outcome == "HELD": run["status"] = "ON_HOLD"
    return run

def finish_run(definition: dict[str, Any], run: dict[str, Any]) -> dict[str, Any]:
    if run["status"] != "IN_PROGRESS":
        raise ProcedureError("Only an in-progress run can be finished.")
    missing = [s["id"] for s in definition["spec"]["steps"] if s.get("required",True) and run["steps"][s["id"]]["status"] != "COMPLETED"]
    if missing:
        raise ProcedureError(f"Cannot finish; required steps incomplete: {missing}.")
    run["status"] = "COMPLETED"
    _append(run,"RUN_COMPLETED",{"procedure_id":definition["metadata"]["id"]})
    return run

def verify_run_history(run: dict[str, Any]) -> list[str]:
    errors = []
    for index,event in enumerate(run.get("events",[]),start=1):
        if event.get("sequence") != index: errors.append(f"Event sequence mismatch at position {index}.")
    if run.get("status") == "COMPLETED" and (not run.get("events") or run["events"][-1].get("event") != "RUN_COMPLETED"):
        errors.append("Completed run must end with RUN_COMPLETED.")
    return errors

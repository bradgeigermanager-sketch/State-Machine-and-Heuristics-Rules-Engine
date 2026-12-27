"""Fail-closed gate for version-pinned formal verification reports."""
from __future__ import annotations
from datetime import datetime
from typing import Any

def evaluate_gate(*, profile: dict[str, Any], catalogue: dict[str, Any],
                  bindings: dict[str, Any], report: dict[str, Any],
                  machine_definition_version: str) -> dict[str, Any]:
    errors: list[str] = []
    tests = {item["id"]: item for item in catalogue.get("tests", [])}
    bound = {item["test_id"] for item in bindings.get("bindings", [])}
    expected_catalogue = catalogue.get("catalogue_version")
    if report.get("catalogue_version") != expected_catalogue:
        errors.append("catalogue version mismatch")
    if report.get("evaluator_version") != profile.get("evaluator_version"):
        errors.append("evaluator version mismatch")
    if report.get("machine_definition_version") != machine_definition_version:
        errors.append("machine definition version mismatch")
    for field in ("run_id", "evaluator_version", "generated_at"):
        if not isinstance(report.get(field), str) or not report[field].strip():
            errors.append("missing report field: " + field)
    try:
        generated = datetime.fromisoformat(report.get("generated_at", "").replace("Z", "+00:00"))
        if generated.tzinfo is None:
            errors.append("generated_at must include a timezone")
    except (TypeError, ValueError):
        errors.append("generated_at must be an ISO-8601 timestamp with timezone")
    by_id: dict[str, list[dict[str, Any]]] = {}
    for item in report.get("executions", []):
        by_id.setdefault(item.get("test_id"), []).append(item)
    required = profile.get("required_test_ids", [])
    if not required:
        errors.append("gate profile has no required tests")
    for test_id in required:
        definition = tests.get(test_id)
        if definition is None:
            errors.append(test_id + ": absent from catalogue")
            continue
        if definition.get("implementation_status") != "implemented":
            errors.append(test_id + ": required test is not implemented")
        if test_id not in bound:
            errors.append(test_id + ": no executable test binding")
        records = by_id.get(test_id, [])
        if len(records) != 1:
            errors.append(test_id + ": expected exactly one execution record")
            continue
        record = records[0]
        if record.get("result") != "PASS":
            errors.append(test_id + ": result is not PASS")
        if record.get("machine_definition_version") != machine_definition_version:
            errors.append(test_id + ": execution is for a different machine version")
        if record.get("evaluator_version") != profile.get("evaluator_version"):
            errors.append(test_id + ": execution is for a different evaluator version")
        if record.get("catalogue_version") != expected_catalogue:
            errors.append(test_id + ": execution is for a different catalogue version")
        if not record.get("evidence_ref"):
            errors.append(test_id + ": missing evidence reference")
    return {"decision":"ALLOW" if not errors else "BLOCK",
            "profile_id":profile.get("id"),"required_test_count":len(required),"errors":errors}

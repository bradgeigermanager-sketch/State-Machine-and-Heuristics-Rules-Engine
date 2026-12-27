"""Fail-closed gate for version-pinned formal verification reports."""
from __future__ import annotations

import hashlib
import re
from datetime import datetime
from pathlib import Path
from typing import Any


_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _evidence_errors(record: dict[str, Any], test_id: str) -> list[str]:
    errors: list[str] = []
    ref = record.get("evidence_ref")
    digest = record.get("evidence_sha256")
    size = record.get("evidence_size_bytes")
    if not isinstance(ref, str) or not ref.strip():
        return [test_id + ": missing evidence reference"]
    if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
        errors.append(test_id + ": missing or malformed evidence SHA-256")
    if not isinstance(size, int) or isinstance(size, bool) or size < 0:
        errors.append(test_id + ": missing or invalid evidence byte count")
    try:
        path = Path(ref)
        if not path.is_file():
            errors.append(test_id + ": evidence file does not exist or is not a file")
        else:
            payload = path.read_bytes()
            if isinstance(size, int) and not isinstance(size, bool) and len(payload) != size:
                errors.append(test_id + ": evidence byte count mismatch")
            if isinstance(digest, str) and _SHA256.fullmatch(digest):
                actual = hashlib.sha256(payload).hexdigest()
                if actual != digest:
                    errors.append(test_id + ": evidence SHA-256 mismatch")
    except (OSError, ValueError) as exc:
        errors.append(test_id + ": evidence could not be read (" + type(exc).__name__ + ")")
    return errors


def evaluate_gate(*, profile: dict[str, Any], catalogue: dict[str, Any],
                  bindings: dict[str, Any], report: dict[str, Any],
                  machine_definition_version: str) -> dict[str, Any]:
    errors: list[str] = []
    tests = {
        item["id"]: item for item in catalogue.get("tests", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    bound = {
        item["test_id"] for item in bindings.get("bindings", [])
        if isinstance(item, dict) and isinstance(item.get("test_id"), str)
    }
    expected_catalogue = catalogue.get("catalogue_version")
    if report.get("report_schema_version") != "1.0.0-draft.1":
        errors.append("unsupported or missing report schema version")
    if report.get("profile_id") != profile.get("id"):
        errors.append("verification profile mismatch")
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
        generated = datetime.fromisoformat(
            report.get("generated_at", "").replace("Z", "+00:00")
        )
        if generated.tzinfo is None:
            errors.append("generated_at must include a timezone")
    except (TypeError, ValueError):
        errors.append("generated_at must be an ISO-8601 timestamp with timezone")

    raw_executions = report.get("executions")
    if not isinstance(raw_executions, list):
        errors.append("executions must be an array")
        raw_executions = []
    by_id: dict[str, list[dict[str, Any]]] = {}
    for index, item in enumerate(raw_executions):
        if not isinstance(item, dict) or not isinstance(item.get("test_id"), str):
            errors.append("execution record " + str(index) + " is malformed")
            continue
        by_id.setdefault(item["test_id"], []).append(item)

    required = profile.get("required_test_ids", [])
    if not isinstance(required, list) or not required:
        errors.append("gate profile has no required tests")
        required = []
    if len(required) != len(set(required)):
        errors.append("gate profile contains duplicate required test IDs")

    required_set = set(required)
    for unexpected in sorted(set(by_id) - required_set):
        errors.append(unexpected + ": unexpected execution is not declared by this profile")

    for test_id in required:
        if not isinstance(test_id, str):
            errors.append("gate profile contains a malformed test ID")
            continue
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
        errors.extend(_evidence_errors(record, test_id))

    return {
        "decision": "ALLOW" if not errors else "BLOCK",
        "profile_id": profile.get("id"),
        "required_test_count": len(required),
        "verified_evidence_count": sum(
            1 for test_id in required
            if isinstance(test_id, str)
            and len(by_id.get(test_id, [])) == 1
            and not _evidence_errors(by_id[test_id][0], test_id)
        ),
        "errors": errors,
    }

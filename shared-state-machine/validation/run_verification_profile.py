"""Execute the pytest tests required by a named fail-closed verification profile."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FV = ROOT / "formal-verification"
GATE_DIR = FV / "guardrails"
RUNTIME = ROOT / "runtime"
sys.path.insert(0, str(GATE_DIR))
from verification_gate import evaluate_gate


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", required=True)
    parser.add_argument("--machine-definition-version", required=True)
    parser.add_argument("--report-out", required=True, type=Path)
    parser.add_argument("--evidence-dir", required=True, type=Path)
    args = parser.parse_args()

    catalogue = json.loads((FV / "test-catalogue.json").read_text(encoding="utf-8"))
    policy = json.loads((GATE_DIR / "verification-gate.json").read_text(encoding="utf-8"))
    bindings = json.loads((GATE_DIR / "test-bindings.json").read_text(encoding="utf-8"))
    profiles = {item["id"]: item for item in policy["profiles"]}
    if args.profile not in profiles:
        raise SystemExit("Unknown verification profile: " + args.profile)
    profile = profiles[args.profile]
    by_id = {item["test_id"]: item["pytest_node"] for item in bindings["bindings"]}
    args.evidence_dir.mkdir(parents=True, exist_ok=True)
    run_id = os.environ.get("GITHUB_RUN_ID") or str(uuid.uuid4())
    executions = []

    for test_id in profile["required_test_ids"]:
        definition = next((item for item in catalogue["tests"] if item["id"] == test_id), None)
        node = by_id.get(test_id)
        if definition is None or definition.get("implementation_status") != "implemented" or not node:
            continue
        completed = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", node],
            cwd=RUNTIME, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, check=False,
        )
        evidence_file = args.evidence_dir / (test_id + ".txt")
        payload = completed.stdout.encode("utf-8")
        evidence_file.write_bytes(payload)
        executions.append({
            "test_id": test_id,
            "result": "PASS" if completed.returncode == 0 else "FAIL",
            "machine_definition_version": args.machine_definition_version,
            "catalogue_version": catalogue["catalogue_version"],
            "evaluator_version": profile["evaluator_version"],
            "evidence_ref": str(evidence_file.resolve()),
            "evidence_sha256": hashlib.sha256(payload).hexdigest(),
            "evidence_size_bytes": len(payload),
        })

    report = {
        "report_schema_version": "1.0.0-draft.1",
        "run_id": run_id,
        "profile_id": profile["id"],
        "catalogue_version": catalogue["catalogue_version"],
        "machine_definition_version": args.machine_definition_version,
        "evaluator_version": profile["evaluator_version"],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "executions": executions,
    }
    args.report_out.parent.mkdir(parents=True, exist_ok=True)
    args.report_out.write_text(json.dumps(report, indent=2) + chr(10), encoding="utf-8")
    decision = evaluate_gate(
        profile=profile, catalogue=catalogue, bindings=bindings,
        report=report, machine_definition_version=args.machine_definition_version,
    )
    print(json.dumps(decision, indent=2))
    return 0 if decision["decision"] == "ALLOW" else 1


if __name__ == "__main__":
    raise SystemExit(main())

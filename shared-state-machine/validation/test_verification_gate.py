import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GATE = ROOT / "formal-verification" / "guardrails"
sys.path.insert(0, str(GATE))
from verification_gate import evaluate_gate

CAT = json.loads((ROOT / "formal-verification" / "test-catalogue.json").read_text())
BIND = json.loads((GATE / "test-bindings.json").read_text())
POLICY = json.loads((GATE / "verification-gate.json").read_text())


def report_for(profile, tmp_path, version="machine-1"):
    executions = []
    for test_id in profile["required_test_ids"]:
        evidence = tmp_path / (test_id + ".txt")
        evidence.write_text("pytest evidence for " + test_id + "\n", encoding="utf-8")
        import hashlib
        payload = evidence.read_bytes()
        executions.append({
            "test_id": test_id, "result": "PASS",
            "machine_definition_version": version,
            "catalogue_version": CAT["catalogue_version"],
            "evaluator_version": profile["evaluator_version"],
            "evidence_ref": str(evidence),
            "evidence_sha256": hashlib.sha256(payload).hexdigest(),
            "evidence_size_bytes": len(payload),
        })
    return {
        "report_schema_version": "1.0.0-draft.1", "run_id": "ci-001",
        "profile_id": profile["id"], "catalogue_version": CAT["catalogue_version"],
        "machine_definition_version": version,
        "evaluator_version": profile["evaluator_version"],
        "generated_at": "2026-12-27T12:00:00Z", "executions": executions,
    }


def check(profile, report, version="machine-1"):
    return evaluate_gate(profile=profile, catalogue=CAT, bindings=BIND, report=report,
                         machine_definition_version=version)


def test_complete_version_pinned_pass_report_allows(tmp_path):
    profile = POLICY["profiles"][0]
    result = check(profile, report_for(profile, tmp_path))
    assert result["decision"] == "ALLOW" and not result["errors"]
    assert result["verified_evidence_count"] == len(profile["required_test_ids"])


def test_missing_execution_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    report = report_for(profile, tmp_path)
    report["executions"].pop()
    result = check(profile, report)
    assert result["decision"] == "BLOCK"
    assert any("expected exactly one" in error for error in result["errors"])


def test_unknown_result_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    report = report_for(profile, tmp_path)
    report["executions"][0]["result"] = "UNKNOWN"
    assert check(profile, report)["decision"] == "BLOCK"


def test_machine_version_mismatch_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    assert check(profile, report_for(profile, tmp_path, "old"), "machine-1")["decision"] == "BLOCK"


def test_unimplemented_required_test_blocks(tmp_path):
    profile = dict(POLICY["profiles"][0], required_test_ids=["FO-006"])
    report = report_for(profile, tmp_path)
    result = check(profile, report)
    assert result["decision"] == "BLOCK"
    assert any("not implemented" in error for error in result["errors"])


def test_evaluator_version_mismatch_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    report = report_for(profile, tmp_path)
    report["evaluator_version"] = "different-evaluator"
    assert check(profile, report)["decision"] == "BLOCK"


def test_execution_evaluator_version_mismatch_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    report = report_for(profile, tmp_path)
    report["executions"][0]["evaluator_version"] = "different-evaluator"
    result = check(profile, report)
    assert result["decision"] == "BLOCK"
    assert any("different evaluator version" in error for error in result["errors"])


def test_evidence_tampering_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    report = report_for(profile, tmp_path)
    Path(report["executions"][0]["evidence_ref"]).write_text("tampered", encoding="utf-8")
    result = check(profile, report)
    assert result["decision"] == "BLOCK"
    assert any("evidence SHA-256 mismatch" in error for error in result["errors"])


def test_missing_evidence_file_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    report = report_for(profile, tmp_path)
    Path(report["executions"][0]["evidence_ref"]).unlink()
    result = check(profile, report)
    assert result["decision"] == "BLOCK"
    assert any("evidence file does not exist" in error for error in result["errors"])


def test_duplicate_or_unexpected_execution_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    report = report_for(profile, tmp_path)
    report["executions"].append(dict(report["executions"][0]))
    result = check(profile, report)
    assert result["decision"] == "BLOCK"
    assert any("expected exactly one" in error for error in result["errors"])


def test_naive_timestamp_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    report = report_for(profile, tmp_path)
    report["generated_at"] = "2026-12-27T12:00:00"
    result = check(profile, report)
    assert result["decision"] == "BLOCK"
    assert any("timezone" in error for error in result["errors"])

def test_wrong_profile_id_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    report = report_for(profile, tmp_path)
    report["profile_id"] = "different-profile"
    result = check(profile, report)
    assert result["decision"] == "BLOCK"
    assert "verification profile mismatch" in result["errors"]


def test_unsupported_report_schema_blocks(tmp_path):
    profile = POLICY["profiles"][0]
    report = report_for(profile, tmp_path)
    report["report_schema_version"] = "99.0.0"
    result = check(profile, report)
    assert result["decision"] == "BLOCK"
    assert "unsupported or missing report schema version" in result["errors"]

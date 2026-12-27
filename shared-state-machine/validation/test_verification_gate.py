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

def report_for(profile, version="machine-1"):
    return {"run_id":"ci-001","catalogue_version":CAT["catalogue_version"],
            "machine_definition_version":version,"evaluator_version":profile["evaluator_version"],
            "generated_at":"2026-12-27T12:00:00Z",
            "executions":[{"test_id":tid,"result":"PASS","machine_definition_version":version,
                           "catalogue_version":CAT["catalogue_version"],"evaluator_version":profile["evaluator_version"],"evidence_ref":"artifact://ci/"+tid}
                          for tid in profile["required_test_ids"]]}

def check(profile, report, version="machine-1"):
    return evaluate_gate(profile=profile,catalogue=CAT,bindings=BIND,report=report,
                         machine_definition_version=version)

def test_complete_version_pinned_pass_report_allows():
    profile=POLICY["profiles"][0]
    result=check(profile,report_for(profile))
    assert result["decision"]=="ALLOW" and not result["errors"]

def test_missing_execution_blocks():
    profile=POLICY["profiles"][0]; report=report_for(profile); report["executions"].pop()
    result=check(profile,report)
    assert result["decision"]=="BLOCK"
    assert any("expected exactly one" in error for error in result["errors"])

def test_unknown_result_blocks():
    profile=POLICY["profiles"][0]; report=report_for(profile); report["executions"][0]["result"]="UNKNOWN"
    assert check(profile,report)["decision"]=="BLOCK"

def test_machine_version_mismatch_blocks():
    profile=POLICY["profiles"][0]
    assert check(profile,report_for(profile,"old"),"machine-1")["decision"]=="BLOCK"

def test_unimplemented_required_test_blocks():
    profile=dict(POLICY["profiles"][0],required_test_ids=["FO-006"])
    result=check(profile,report_for(profile))
    assert result["decision"]=="BLOCK"
    assert any("not implemented" in error for error in result["errors"])

def test_evaluator_version_mismatch_blocks():
    profile=POLICY["profiles"][0]
    report=report_for(profile)
    report["evaluator_version"]="different-evaluator"
    assert check(profile,report)["decision"]=="BLOCK"

def test_execution_evaluator_version_mismatch_blocks():
    profile=POLICY["profiles"][0]
    report=report_for(profile)
    report["executions"][0]["evaluator_version"]="different-evaluator"
    result=check(profile,report)
    assert result["decision"]=="BLOCK"
    assert any("different evaluator version" in error for error in result["errors"])

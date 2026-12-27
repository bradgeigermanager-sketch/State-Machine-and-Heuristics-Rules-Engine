import hashlib, json, sys, hmac
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GATE = ROOT / "formal-verification" / "guardrails"
sys.path.insert(0, str(GATE))
from verification_authority import InMemoryReplayStore, VerificationAuthority, VerificationDenied, canonical_json, verify_attestation

CAT = json.loads((ROOT / "formal-verification" / "test-catalogue.json").read_text())
POLICY = json.loads((GATE / "verification-gate.json").read_text())
BIND = json.loads((GATE / "test-bindings.json").read_text())
ISSUER_KEY, ATTESTATION_KEY = b"i" * 32, b"a" * 32

def fixture_authority(tmp_path):
    evidence = tmp_path / "evidence"; evidence.mkdir()
    profile = POLICY["profiles"][0]; executions = []
    for test_id in profile["required_test_ids"]:
        item = evidence / (test_id + ".txt"); item.write_text("evidence:" + test_id)
        data = item.read_bytes()
        executions.append({"test_id":test_id,"result":"PASS","machine_definition_version":"1.0.0",
            "catalogue_version":CAT["catalogue_version"],"evaluator_version":profile["evaluator_version"],
            "evidence_ref":item.name,"evidence_sha256":hashlib.sha256(data).hexdigest(),"evidence_size_bytes":len(data)})
    envelope_path = evidence / "report-envelope.json"
    definition = {"machine_id":"authority.test","machine_version":"1.0.0",
        "verification_report_envelope":"report-envelope.json","verification_audience":"usms-runtime:authority.test"}
    digest = "b" * 64
    report = {"report_schema_version":"1.0.0-draft.1","run_id":"run-authority-1",
        "profile_id":profile["id"],"machine_id":definition["machine_id"],
        "machine_definition_version":definition["machine_version"],"machine_definition_sha256":digest,
        "catalogue_version":CAT["catalogue_version"],"evaluator_version":profile["evaluator_version"],
        "generated_at":datetime.now(timezone.utc).isoformat(),"executions":executions}
    envelope_path.write_text(json.dumps(VerificationAuthority.sign_report(report,issuer_key_id="ci-issuer",issuer_key=ISSUER_KEY)))
    authority = VerificationAuthority(catalogue=CAT,policy=POLICY,bindings=BIND,evidence_root=evidence,
        report_root=evidence, issuer_keys={"ci-issuer":ISSUER_KEY},replay_store=InMemoryReplayStore(),
        attestation_key_id="runtime-authority",attestation_key=ATTESTATION_KEY)
    return authority,definition,digest,report,envelope_path

def test_authority_issues_machine_bound_signed_attestation(tmp_path):
    authority,definition,digest,_,_=fixture_authority(tmp_path)
    result=authority(definition,"logic-evaluation",digest); signature=result.pop("attestation_signature")
    expected=hmac.new(ATTESTATION_KEY,canonical_json(result),hashlib.sha256).hexdigest()
    assert hmac.compare_digest(signature,expected)
    assert result["decision"]=="ALLOW" and result["machine_definition_sha256"]==digest

def test_modified_signed_report_is_rejected(tmp_path):
    authority,definition,digest,_,path=fixture_authority(tmp_path)
    envelope=json.loads(path.read_text()); envelope["report"]["profile_id"]="invariant-protected-commit"
    path.write_text(json.dumps(envelope))
    with pytest.raises(VerificationDenied,match="signature is invalid"): authority(definition,"logic-evaluation",digest)

def test_stale_report_is_rejected(tmp_path):
    authority,definition,digest,report,path=fixture_authority(tmp_path)
    report["generated_at"]=(datetime.now(timezone.utc)-timedelta(hours=1)).isoformat()
    path.write_text(json.dumps(VerificationAuthority.sign_report(report,issuer_key_id="ci-issuer",issuer_key=ISSUER_KEY)))
    with pytest.raises(VerificationDenied,match="expired"): authority(definition,"logic-evaluation",digest)

def test_machine_digest_mismatch_is_rejected(tmp_path):
    authority,definition,digest,report,path=fixture_authority(tmp_path)
    report["machine_definition_sha256"]="c"*64
    path.write_text(json.dumps(VerificationAuthority.sign_report(report,issuer_key_id="ci-issuer",issuer_key=ISSUER_KEY)))
    with pytest.raises(VerificationDenied,match="digest mismatch"): authority(definition,"logic-evaluation",digest)

def test_evidence_path_escape_is_rejected(tmp_path):
    authority,definition,digest,report,path=fixture_authority(tmp_path)
    report["executions"][0]["evidence_ref"]="../outside.txt"
    path.write_text(json.dumps(VerificationAuthority.sign_report(report,issuer_key_id="ci-issuer",issuer_key=ISSUER_KEY)))
    with pytest.raises(VerificationDenied,match="safe relative path"): authority(definition,"logic-evaluation",digest)

def test_report_path_escape_is_rejected(tmp_path):
    authority,definition,digest,_,_=fixture_authority(tmp_path)
    definition["verification_report_envelope"]="../outside.json"
    with pytest.raises(VerificationDenied,match="safe relative path"):
        authority(definition,"logic-evaluation",digest)

def test_report_replay_is_rejected(tmp_path):
    authority,definition,digest,_,_=fixture_authority(tmp_path)
    authority(definition,"logic-evaluation",digest)
    with pytest.raises(VerificationDenied,match="replay"): authority(definition,"logic-evaluation",digest)


def test_attestation_verifier_checks_signature_and_expiry(tmp_path):
    authority, definition, digest, _, _ = fixture_authority(tmp_path)
    attestation = authority(definition, "logic-evaluation", digest)
    assert verify_attestation(attestation, trusted_keys={"runtime-authority": ATTESTATION_KEY}, expected_audience="usms-runtime:authority.test")
    altered = dict(attestation); altered["machine_id"] = "other.machine"
    assert not verify_attestation(altered, trusted_keys={"runtime-authority": ATTESTATION_KEY}, expected_audience="usms-runtime:authority.test")
    expired_at = datetime.now(timezone.utc) + timedelta(days=1)
    assert not verify_attestation(attestation, trusted_keys={"runtime-authority": ATTESTATION_KEY},
                                  now=expired_at, expected_audience="usms-runtime:authority.test")

class MemoryAudit:
    def __init__(self):
        self.records = []
    def record(self, item):
        self.records.append(dict(item))


def test_authority_audits_allow_and_block_decisions(tmp_path):
    authority, definition, digest, report, path = fixture_authority(tmp_path)
    audit = MemoryAudit()
    authority.audit_log = audit
    authority(definition, "logic-evaluation", digest)
    assert audit.records[-1]["decision"] == "ALLOW"
    assert audit.records[-1]["attestation_sha256"]
    report["machine_definition_sha256"] = "c" * 64
    path.write_text(json.dumps(VerificationAuthority.sign_report(
        report, issuer_key_id="ci-issuer", issuer_key=ISSUER_KEY
    )))
    with pytest.raises(VerificationDenied):
        authority(definition, "logic-evaluation", digest)
    assert audit.records[-1]["decision"] == "BLOCK"
    assert audit.records[-1]["reason_code"] == "VerificationDenied"


def test_authority_fails_closed_when_decision_audit_is_unavailable(tmp_path):
    authority, definition, digest, _, _ = fixture_authority(tmp_path)
    class BrokenAudit:
        def record(self, item):
            raise RuntimeError("database unavailable")
    authority.audit_log = BrokenAudit()
    with pytest.raises(VerificationDenied, match="durably audited"):
        authority(definition, "logic-evaluation", digest)

def test_environment_loader_refuses_test_only_replay_store():
    from verification_authority import load_authority_from_environment
    with pytest.raises(ValueError, match="durable replay store"):
        load_authority_from_environment(
            catalogue=CAT, policy=POLICY, bindings=BIND,
            evidence_root=Path("."), report_root=Path("."),
            replay_store=InMemoryReplayStore(), audit_log=object(),
        )

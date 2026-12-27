from datetime import datetime, timezone
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "formal-verification" / "guardrails"))
from postgres_authorization_audit import PostgresAuthorizationAuditLog


class Cursor:
    def __init__(self):
        self.sql = None
        self.params = None
    def __enter__(self): return self
    def __exit__(self, *_): return False
    def execute(self, sql, params):
        self.sql, self.params = sql, params


class Connection:
    def __init__(self): self.cursor_obj = Cursor()
    def __enter__(self): return self
    def __exit__(self, *_): return False
    def cursor(self): return self.cursor_obj


@pytest.mark.parametrize("decision", ["ALLOW", "BLOCK"])
def test_audit_log_persists_allow_and_block_attempts(decision):
    connection = Connection()
    audit = PostgresAuthorizationAuditLog(lambda: connection)
    audit.record({
        "decision": decision,
        "reason_code": "verification_gate_passed" if decision == "ALLOW" else "signature_invalid",
        "attempted_at": datetime.now(timezone.utc),
        "machine_id": "test.machine",
        "machine_version": "1.0.0",
        "profile_id": "logic-evaluation",
        "machine_definition_sha256": "a" * 64,
        "audience": "usms-runtime:test",
        "attestation_sha256": "b" * 64 if decision == "ALLOW" else None,
    })
    assert "insert into usms.verification_authorization_attempts" in connection.cursor_obj.sql.lower()
    assert connection.cursor_obj.params[2] == decision


def test_audit_log_rejects_invalid_decisions_and_unknown_fields():
    audit = PostgresAuthorizationAuditLog(lambda: Connection())
    with pytest.raises(ValueError):
        audit.record({"decision": "UNKNOWN", "reason_code": "x"})
    with pytest.raises(ValueError):
        audit.record({"decision": "BLOCK", "reason_code": "x", "untrusted_extra": "value"})

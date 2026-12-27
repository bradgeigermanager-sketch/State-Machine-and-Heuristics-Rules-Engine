"""Live PostgreSQL test for append-only authorization attempt audit."""
from datetime import datetime, timezone
import os
from pathlib import Path
import sys
from uuid import uuid4

import pytest

DSN = os.environ.get("USMS_TEST_DATABASE_URL")
if not DSN:
    pytest.skip("USMS_TEST_DATABASE_URL is not configured", allow_module_level=True)

import psycopg

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "formal-verification" / "guardrails"))
from postgres_authorization_audit import PostgresAuthorizationAuditLog


def test_postgres_audit_log_persists_both_decision_types():
    audit = PostgresAuthorizationAuditLog(lambda: psycopg.connect(DSN))
    machine_id = "audit-" + str(uuid4())
    for decision in ("ALLOW", "BLOCK"):
        audit.record({
            "decision": decision, "reason_code": "integration_test",
            "attempted_at": datetime.now(timezone.utc), "machine_id": machine_id,
            "machine_version": "1.0.0", "profile_id": "logic-evaluation",
            "machine_definition_sha256": "a" * 64,
            "audience": "usms-runtime:integration",
        })
    with psycopg.connect(DSN) as connection:
        rows = connection.execute(
            """SELECT decision FROM usms.verification_authorization_attempts
               WHERE machine_id = %s ORDER BY decision""",
            (machine_id,),
        ).fetchall()
    assert rows == [("ALLOW",), ("BLOCK",)]

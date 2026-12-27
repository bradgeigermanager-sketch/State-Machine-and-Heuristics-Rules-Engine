"""Live PostgreSQL integration test for durable report replay and authorization audit."""
from datetime import datetime, timedelta, timezone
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
from postgres_replay_store import PostgresReplayStore


def test_postgres_store_consumes_issuer_run_pair_once_and_records_machine_claims():
    store = PostgresReplayStore(lambda: psycopg.connect(DSN))
    issuer = "integration-" + str(uuid4())
    run_id = "run-" + str(uuid4())
    now = datetime.now(timezone.utc)
    expiry = now + timedelta(minutes=15)
    authorization = {
        "profile_id": "logic-evaluation",
        "machine_id": "integration.machine",
        "machine_version": "1.0.0",
        "machine_definition_sha256": "a" * 64,
        "audience": "usms-runtime:integration",
        "report_generated_at": now - timedelta(seconds=1),
        "issued_at": now,
        "decision": "ALLOW",
        "attestation_sha256": "b" * 64,
    }

    assert store.consume(issuer, run_id, expiry, authorization) is True
    assert store.consume(issuer, run_id, expiry, authorization) is False

    with psycopg.connect(DSN) as connection:
        row = connection.execute(
            """SELECT issuer_key_id, report_run_id, profile_id, machine_id,
                      machine_version, machine_definition_sha256, audience,
                      decision, attestation_sha256
               FROM usms.verification_authorizations
               WHERE issuer_key_id = %s AND report_run_id = %s""",
            (issuer, run_id),
        ).fetchone()
    assert row == (
        issuer, run_id, "logic-evaluation", "integration.machine", "1.0.0",
        "a" * 64, "usms-runtime:integration", "ALLOW", "b" * 64,
    )

"""Live PostgreSQL integration test for durable report replay protection."""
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


def test_postgres_store_consumes_issuer_run_pair_exactly_once():
    store = PostgresReplayStore(lambda: psycopg.connect(DSN))
    issuer = "integration-" + str(uuid4())
    run_id = "run-" + str(uuid4())
    expiry = datetime.now(timezone.utc) + timedelta(minutes=15)

    assert store.consume(issuer, run_id, expiry) is True
    assert store.consume(issuer, run_id, expiry) is False

    with psycopg.connect(DSN) as connection:
        row = connection.execute(
            """SELECT issuer_key_id, report_run_id
               FROM usms.verification_authorizations
               WHERE issuer_key_id = %s AND report_run_id = %s""",
            (issuer, run_id),
        ).fetchone()
    assert row == (issuer, run_id)

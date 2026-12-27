"""Unit contract tests for PostgreSQL replay-store SQL and fail-closed inputs."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "formal-verification" / "guardrails"))
from postgres_replay_store import PostgresReplayStore


class FakeCursor:
    def __init__(self, inserted):
        self.inserted = inserted
        self.statement = None
        self.parameters = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def execute(self, statement, parameters):
        self.statement = statement
        self.parameters = parameters

    def fetchone(self):
        return ("authorization-id",) if self.inserted else None


class FakeConnection:
    def __init__(self, inserted):
        self.fake_cursor = FakeCursor(inserted)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def cursor(self):
        return self.fake_cursor


def valid_authorization():
    now = datetime.now(timezone.utc)
    return {
        "profile_id": "logic-evaluation",
        "machine_id": "machine.test",
        "machine_version": "1.0.0",
        "machine_definition_sha256": "a" * 64,
        "audience": "usms-runtime:test",
        "report_generated_at": now - timedelta(seconds=2),
        "issued_at": now,
        "decision": "ALLOW",
        "attestation_sha256": "b" * 64,
    }


@pytest.mark.parametrize("inserted, expected", [(True, True), (False, False)])
def test_consume_uses_unique_conflict_safe_insert_and_persists_claims(inserted, expected):
    connection = FakeConnection(inserted)
    store = PostgresReplayStore(lambda: connection)
    expiry = datetime.now(timezone.utc) + timedelta(minutes=10)

    assert store.consume("issuer-a", "run-123", expiry, valid_authorization()) is expected
    sql = connection.fake_cursor.statement.lower()
    assert "on conflict (issuer_key_id, report_run_id) do nothing" in sql
    assert "machine_definition_sha256" in sql
    assert "attestation_sha256" in sql
    assert connection.fake_cursor.parameters[1:3] == ("issuer-a", "run-123")


@pytest.mark.parametrize(
    "issuer, run_id, expiry, authorization",
    [
        ("", "run", datetime.now(timezone.utc), valid_authorization()),
        ("issuer", " ", datetime.now(timezone.utc), valid_authorization()),
        ("issuer", "run", datetime.now(), valid_authorization()),
        ("issuer", "run", datetime.now(timezone.utc), {**valid_authorization(), "decision": "BLOCK"}),
        ("issuer", "run", datetime.now(timezone.utc), {**valid_authorization(), "machine_definition_sha256": "bad"}),
        ("issuer", "run", datetime.now(timezone.utc), {**valid_authorization(), "audience": ""}),
    ],
)
def test_consume_rejects_invalid_identity_or_claims(issuer, run_id, expiry, authorization):
    store = PostgresReplayStore(lambda: FakeConnection(True))
    with pytest.raises(ValueError):
        store.consume(issuer, run_id, expiry, authorization)

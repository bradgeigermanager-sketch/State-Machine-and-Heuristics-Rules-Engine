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


@pytest.mark.parametrize("inserted, expected", [(True, True), (False, False)])
def test_consume_uses_unique_conflict_safe_insert(inserted, expected):
    connection = FakeConnection(inserted)
    store = PostgresReplayStore(lambda: connection)
    expiry = datetime.now(timezone.utc) + timedelta(minutes=10)

    assert store.consume("issuer-a", "run-123", expiry) is expected
    sql = connection.fake_cursor.statement.lower()
    assert "on conflict (issuer_key_id, report_run_id) do nothing" in sql
    assert connection.fake_cursor.parameters[1:3] == ("issuer-a", "run-123")


@pytest.mark.parametrize(
    "issuer, run_id, expiry",
    [
        ("", "run", datetime.now(timezone.utc)),
        ("issuer", " ", datetime.now(timezone.utc)),
        ("issuer", "run", datetime.now()),
    ],
)
def test_consume_rejects_invalid_replay_identity_or_timestamp(issuer, run_id, expiry):
    store = PostgresReplayStore(lambda: FakeConnection(True))
    with pytest.raises(ValueError):
        store.consume(issuer, run_id, expiry)

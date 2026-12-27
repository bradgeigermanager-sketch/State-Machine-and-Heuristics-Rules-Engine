"""PostgreSQL-backed atomic replay store for VerificationAuthority.

The database migration 002_verification_authorizations.sql must be applied first.
The connection factory must return a DB-API connection whose context manager commits
on success and rolls back on exception (as psycopg connections do).
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Callable
from uuid import uuid4


class PostgresReplayStore:
    """Durable, cross-process replay protection using a unique issuer/run key."""

    def __init__(self, connection_factory: Callable[[], Any]) -> None:
        if not callable(connection_factory):
            raise TypeError("connection_factory must be callable")
        self._connection_factory = connection_factory

    def consume(self, issuer: str, run_id: str, expires_at: datetime) -> bool:
        if not isinstance(issuer, str) or not issuer.strip():
            raise ValueError("issuer must be a non-empty string")
        if not isinstance(run_id, str) or not run_id.strip():
            raise ValueError("run_id must be a non-empty string")
        if expires_at.tzinfo is None:
            raise ValueError("expires_at must be timezone-aware")

        # ON CONFLICT is the serialization point: concurrent workers racing to
        # consume the same report can have only one successful insertion.
        with self._connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO usms.verification_authorizations (
                        authorization_id, issuer_key_id, report_run_id,
                        profile_id, machine_id, machine_version,
                        machine_definition_sha256, report_generated_at,
                        expires_at, decision
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'ALLOW')
                    ON CONFLICT (issuer_key_id, report_run_id) DO NOTHING
                    RETURNING authorization_id
                    """,
                    (
                        str(uuid4()), issuer, run_id,
                        "runtime-bound", "runtime-bound", "runtime-bound",
                        "0" * 64, expires_at, expires_at, 
                    ),
                )
                return cursor.fetchone() is not None

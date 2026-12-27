"""PostgreSQL-backed atomic authorization ledger and replay store.

Apply persistence/postgresql/002_verification_authorizations.sql first.
The connection factory must return a DB-API connection whose context manager
commits on success and rolls back on exception (as psycopg connections do).
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Callable, Mapping
from uuid import uuid4


_REQUIRED = {
    "profile_id", "machine_id", "machine_version", "machine_definition_sha256",
    "audience", "report_generated_at", "issued_at", "decision", "attestation_sha256",
}


class PostgresReplayStore:
    """Durable, cross-process replay protection with an immutable decision record."""

    def __init__(self, connection_factory: Callable[[], Any]) -> None:
        if not callable(connection_factory):
            raise TypeError("connection_factory must be callable")
        self._connection_factory = connection_factory

    def consume(self, issuer: str, run_id: str, expires_at: datetime,
                authorization: Mapping[str, Any]) -> bool:
        if not isinstance(issuer, str) or not issuer.strip():
            raise ValueError("issuer must be a non-empty string")
        if not isinstance(run_id, str) or not run_id.strip():
            raise ValueError("run_id must be a non-empty string")
        if not isinstance(expires_at, datetime) or expires_at.tzinfo is None:
            raise ValueError("expires_at must be a timezone-aware datetime")
        if not isinstance(authorization, Mapping) or set(authorization) != _REQUIRED:
            raise ValueError("authorization metadata must contain exactly the required audit fields")
        if authorization.get("decision") != "ALLOW":
            raise ValueError("only an ALLOW decision can consume a verification report")
        for key in ("profile_id", "machine_id", "machine_version", "audience"):
            if not isinstance(authorization.get(key), str) or not authorization[key].strip():
                raise ValueError(key + " must be a non-empty string")
        for key in ("machine_definition_sha256", "attestation_sha256"):
            value = authorization.get(key)
            if not isinstance(value, str) or len(value) != 64 or any(ch not in "0123456789abcdef" for ch in value):
                raise ValueError(key + " must be a lowercase SHA-256 digest")
        for key in ("report_generated_at", "issued_at"):
            if not isinstance(authorization.get(key), datetime) or authorization[key].tzinfo is None:
                raise ValueError(key + " must be timezone-aware")

        # Unique constraint + ON CONFLICT is the serialization point for concurrent consumers.
        with self._connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO usms.verification_authorizations (
                        authorization_id, issuer_key_id, report_run_id, profile_id,
                        machine_id, machine_version, machine_definition_sha256, audience,
                        report_generated_at, issued_at, expires_at, decision, attestation_sha256
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (issuer_key_id, report_run_id) DO NOTHING
                    RETURNING authorization_id
                    """,
                    (
                        str(uuid4()), issuer, run_id, authorization["profile_id"],
                        authorization["machine_id"], authorization["machine_version"],
                        authorization["machine_definition_sha256"], authorization["audience"],
                        authorization["report_generated_at"], authorization["issued_at"],
                        expires_at, authorization["decision"], authorization["attestation_sha256"],
                    ),
                )
                return cursor.fetchone() is not None

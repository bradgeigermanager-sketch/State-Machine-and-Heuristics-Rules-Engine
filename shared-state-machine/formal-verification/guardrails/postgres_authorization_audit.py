"""PostgreSQL append-only audit sink for protected-operation authorization attempts."""
from __future__ import annotations

from typing import Any, Callable, Mapping
from uuid import uuid4


class PostgresAuthorizationAuditLog:
    """Persist ALLOW and BLOCK attempts independently of report replay consumption."""

    def __init__(self, connection_factory: Callable[[], Any]) -> None:
        if not callable(connection_factory):
            raise TypeError("connection_factory must be callable")
        self._connection_factory = connection_factory

    def record(self, attempt: Mapping[str, Any]) -> None:
        required = {"decision", "reason_code"}
        allowed = required | {
            "attempted_at", "profile_id", "machine_id", "machine_version",
            "machine_definition_sha256", "audience", "report_issuer_key_id",
            "report_run_id", "attestation_sha256",
        }
        if not isinstance(attempt, Mapping) or not required.issubset(attempt) or set(attempt) - allowed:
            raise ValueError("authorization attempt has missing or unexpected fields")
        if attempt["decision"] not in {"ALLOW", "BLOCK"}:
            raise ValueError("decision must be ALLOW or BLOCK")
        if not isinstance(attempt["reason_code"], str) or not attempt["reason_code"]:
            raise ValueError("reason_code must be non-empty")
        with self._connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO usms.verification_authorization_attempts (
                        attempt_id, attempted_at, decision, reason_code, profile_id,
                        machine_id, machine_version, machine_definition_sha256, audience,
                        report_issuer_key_id, report_run_id, attestation_sha256
                    )
                    VALUES (%s, COALESCE(%s, now()), %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        str(uuid4()), attempt.get("attempted_at"), attempt["decision"],
                        attempt["reason_code"], attempt.get("profile_id"), attempt.get("machine_id"),
                        attempt.get("machine_version"), attempt.get("machine_definition_sha256"),
                        attempt.get("audience"), attempt.get("report_issuer_key_id"),
                        attempt.get("report_run_id"), attempt.get("attestation_sha256"),
                    ),
                )

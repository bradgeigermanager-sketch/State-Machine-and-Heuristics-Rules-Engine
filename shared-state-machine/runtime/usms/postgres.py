"""Transactional PostgreSQL adapter for the USMS reference runtime.

The adapter wraps MachineEngine.dispatch in a database transaction. It persists
inbox deduplication, instance state, execution evidence, and branch hypotheses
atomically. It intentionally supports only the runtime's in-process staged
actions; external side effects require a separate outbox/saga protocol.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Callable, Mapping

from .errors import DefinitionError, IdempotencyConflict
from .journal import InMemoryJournal
from .models import DispatchResult, Event


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _decoded(value: Any) -> Any:
    return json.loads(value) if isinstance(value, str) else value


def _timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Event.occurred_at must include a timezone offset")
    return parsed


class PostgresRuntimeAdapter:
    """Persist a MachineEngine instance using a DB-API connection factory.

    The connection factory should return a psycopg 3 (or compatible DB-API)
    connection. psycopg is an optional dependency and is not imported here.
    """

    def __init__(self, connection_factory: Callable[[], Any]) -> None:
        if not callable(connection_factory):
            raise TypeError("connection_factory must be callable")
        self.connection_factory = connection_factory
        self.last_journal_error: str | None = None

    def _open(self) -> tuple[Any, Any]:
        connection = self.connection_factory()
        return connection, connection.cursor()

    def _close(self, connection: Any, cursor: Any) -> None:
        try:
            cursor.close()
        finally:
            connection.close()

    def _register_definition(self, cursor: Any, definition: Mapping[str, Any], created_by: str) -> None:
        machine_id = definition["machine_id"]
        machine_version = definition["machine_version"]
        schema_version = definition.get("schema_version", "1.0.0")
        canonical = _json(dict(definition))
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        cursor.execute(
            """
            INSERT INTO usms.machine_definitions
                (machine_id, machine_version, schema_version, definition,
                 definition_sha256, status, created_by)
            VALUES (%s, %s, %s, %s::jsonb, %s, 'published', %s)
            ON CONFLICT (machine_id, machine_version) DO NOTHING
            """,
            (machine_id, machine_version, schema_version, canonical, digest, created_by),
        )
        cursor.execute(
            """
            SELECT definition_sha256
            FROM usms.machine_definitions
            WHERE machine_id = %s AND machine_version = %s
            """,
            (machine_id, machine_version),
        )
        row = cursor.fetchone()
        if row is None or row[0].strip() != digest:
            raise DefinitionError(
                "Stored machine definition digest differs from the runtime definition; "
                "machine versions are immutable and cannot be silently replaced."
            )

    def create_instance(self, engine: Any, *, created_by: str = "usms-runtime") -> None:
        """Register the immutable machine definition and create its initial instance."""
        connection, cursor = self._open()
        try:
            self._register_definition(cursor, engine.definition, created_by)
            cursor.execute(
                """
                INSERT INTO usms.machine_instances
                    (instance_id, machine_id, machine_version, schema_version,
                     active_configuration, context, context_version, lock_version, lifecycle_status)
                VALUES (%s, %s, %s, %s, %s::jsonb, %s::jsonb, %s, 0, 'active')
                """,
                (
                    engine.instance_id, engine.machine_id, engine.machine_version,
                    engine.definition.get("schema_version", "1.0.0"),
                    _json(sorted(engine.configuration)), _json(engine.context),
                    engine.context_version,
                ),
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            self._close(connection, cursor)

    def _insert_execution(
        self, cursor: Any, engine: Any, event: Event, result: DispatchResult,
        started_at: datetime, execution_id: str,
    ) -> None:
        committed_at = datetime.now(timezone.utc) if result.outcome == "committed" else None
        cursor.execute(
            """
            INSERT INTO usms.execution_records (
                execution_id, instance_id, machine_id, machine_version, schema_version,
                event_id, source_configuration, target_configuration,
                candidate_transition_ids, selected_transition_ids, completion_transition_ids,
                microstep_count, guard_results, action_results, invariant_results, outcome, failure_category, detail,
                context_version_before, context_version_after, correlation_id,
                started_at, committed_at
            ) VALUES (
                %s, %s, %s, %s, %s, %s,
                %s::jsonb, %s::jsonb, %s::jsonb, %s::jsonb, %s::jsonb,
                %s, %s::jsonb, %s::jsonb, %s::jsonb,
                %s, %s, %s, %s, %s, %s, %s, %s
            )
            """,
            (
                execution_id, engine.instance_id, engine.machine_id, engine.machine_version,
                engine.definition.get("schema_version", "1.0.0"), event.event_id,
                _json(result.source_configuration),
                _json(result.target_configuration) if result.target_configuration is not None else None,
                _json(result.candidate_transition_ids), _json(result.selected_transition_ids),
                _json(result.completion_transition_ids), result.microstep_count,
                _json(result.guard_results), _json(result.action_results), _json(result.invariant_results),
                result.outcome, result.failure_category, result.detail,
                result.context_version_before, result.context_version_after,
                event.correlation_id, started_at, committed_at,
            ),
        )

    def _insert_branches(self, cursor: Any, engine: Any, event: Event, result: DispatchResult) -> None:
        for branch in result.branches:
            assumption = {
                "kind": branch["assumption"],
                "transition_id": branch.get("transition_id"),
            }
            cursor.execute(
                """
                INSERT INTO usms.branch_hypotheses (
                    branch_id, instance_id, parent_branch_id, event_id,
                    machine_id, machine_version, target_configuration,
                    assumption, context_snapshot, context_version, branch_status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, %s::jsonb, %s::jsonb, %s, 'open')
                ON CONFLICT (branch_id) DO NOTHING
                """,
                (
                    branch["branch_id"], engine.instance_id, branch.get("parent_branch_id"),
                    event.event_id, engine.machine_id, engine.machine_version,
                    _json(branch["target_configuration"]), _json(assumption),
                    _json(engine.context), branch["context_version"],
                ),
            )

    def _append_mirror(self, journal: Any, record: dict[str, Any]) -> None:
        if journal is None:
            return
        try:
            journal.append(record)
        except Exception as exc:  # database commit remains authoritative
            self.last_journal_error = str(exc)

    def dispatch(self, engine: Any, event: Event) -> DispatchResult:
        """Dispatch one event with inbox deduplication and atomic DB persistence."""
        connection, cursor = self._open()
        self.last_journal_error = None
        original_journal = engine.journal
        temporary_journal = InMemoryJournal()
        started_at = datetime.now(timezone.utc)
        execution_id = str(uuid.uuid4())
        pre_sync_snapshot = (set(engine.configuration), dict(engine.context), engine.context_version, set(engine._seen_event_ids))
        synced_snapshot: tuple[set[str], dict[str, Any], int, set[str]] | None = None
        try:
            cursor.execute(
                """
                SELECT machine_id, machine_version, schema_version, active_configuration,
                       context, context_version, lock_version, lifecycle_status
                FROM usms.machine_instances
                WHERE instance_id = %s
                FOR UPDATE
                """,
                (engine.instance_id,),
            )
            instance = cursor.fetchone()
            if instance is None:
                raise DefinitionError(f"Machine instance {engine.instance_id} is not registered")
            machine_id, machine_version, schema_version, active_configuration, context, context_version, lock_version, lifecycle_status = instance
            if machine_id != engine.machine_id or machine_version != engine.machine_version:
                raise DefinitionError("Runtime machine identity/version does not match the persisted instance")
            if schema_version != engine.definition.get("schema_version", "1.0.0"):
                raise DefinitionError("Runtime schema version does not match the persisted instance")
            if lifecycle_status != "active":
                raise DefinitionError(f"Machine instance is not active: {lifecycle_status}")

            payload_json = _json(dict(event.payload))
            producer_json = _json({"producer": event.producer})
            occurred_at = _timestamp(event.occurred_at)
            cursor.execute(
                """
                INSERT INTO usms.event_inbox (
                    instance_id, event_id, event_type, schema_version, payload,
                    producer, occurred_at, correlation_id, causation_id,
                    processing_status, attempt_count
                ) VALUES (%s, %s, %s, %s, %s::jsonb, %s::jsonb, %s, %s, %s, 'processing', 1)
                ON CONFLICT (instance_id, event_id) DO NOTHING
                RETURNING inbox_id
                """,
                (
                    engine.instance_id, event.event_id, event.event_type, event.schema_version,
                    payload_json, producer_json, occurred_at, event.correlation_id,
                    event.causation_id,
                ),
            )
            inbox_row = cursor.fetchone()
            if inbox_row is None:
                cursor.execute(
                    """
                    SELECT inbox_id, event_type, schema_version, payload, producer,
                           occurred_at, correlation_id, causation_id, processing_status
                    FROM usms.event_inbox
                    WHERE instance_id = %s AND event_id = %s
                    FOR UPDATE
                    """,
                    (engine.instance_id, event.event_id),
                )
                existing = cursor.fetchone()
                if existing is None:
                    raise RuntimeError("Event inbox conflict occurred but the existing row was not found")
                (
                    inbox_id, old_type, old_schema, old_payload, old_producer,
                    old_occurred_at, old_correlation, old_causation, old_status,
                ) = existing
                identity_matches = (
                    old_type == event.event_type
                    and old_schema == event.schema_version
                    and _decoded(old_payload) == dict(event.payload)
                    and _decoded(old_producer) == {"producer": event.producer}
                    and old_occurred_at == occurred_at
                    and old_correlation == event.correlation_id
                    and old_causation == event.causation_id
                )
                if not identity_matches:
                    raise IdempotencyConflict(
                        "An event_id was reused with a different event type, payload, producer, or provenance."
                    )
                if old_status not in {"received", "deferred", "processing"}:
                    # Even a terminal duplicate synchronizes a possibly stale engine
                    # object with the authoritative persisted instance snapshot.
                    engine.configuration = set(_decoded(active_configuration))
                    engine.context = dict(_decoded(context))
                    engine.context_version = context_version
                    engine._validate_configuration(engine.configuration)
                    engine._check_invariants(engine.configuration, engine.context, phase="persisted_load")
                    duplicate = DispatchResult(
                        outcome="duplicate", instance_id=engine.instance_id, event_id=event.event_id,
                        source_configuration=sorted(_decoded(active_configuration)),
                        target_configuration=sorted(_decoded(active_configuration)),
                        detail="The durable event inbox already contains a terminal event outcome.",
                        context_version_before=context_version, context_version_after=context_version,
                    )
                    self._insert_execution(cursor, engine, event, duplicate, started_at, execution_id)
                    connection.commit()
                    self._append_mirror(original_journal, duplicate.to_dict())
                    return duplicate
                cursor.execute(
                    """
                    UPDATE usms.event_inbox
                    SET processing_status = 'processing', attempt_count = attempt_count + 1
                    WHERE instance_id = %s AND event_id = %s
                    """,
                    (engine.instance_id, event.event_id),
                )

            engine.configuration = set(_decoded(active_configuration))
            engine.context = dict(_decoded(context))
            engine.context_version = context_version
            engine._validate_configuration(engine.configuration)
            engine._check_invariants(engine.configuration, engine.context, phase="persisted_load")
            synced_snapshot = (
                set(engine.configuration), dict(engine.context), engine.context_version,
                set(engine._seen_event_ids),
            )
            engine._seen_event_ids.clear()
            engine.journal = temporary_journal
            result = engine.dispatch(event)

            if result.outcome == "committed":
                cursor.execute(
                    """
                    UPDATE usms.machine_instances
                    SET active_configuration = %s::jsonb, context = %s::jsonb,
                        context_version = %s, lock_version = lock_version + 1,
                        updated_at = now()
                    WHERE instance_id = %s AND lock_version = %s
                    """,
                    (
                        _json(sorted(engine.configuration)), _json(engine.context),
                        engine.context_version, engine.instance_id, lock_version,
                    ),
                )
                if cursor.rowcount != 1:
                    raise RuntimeError("Machine instance optimistic-lock update did not affect exactly one row")

            self._insert_execution(cursor, engine, event, result, started_at, execution_id)
            self._insert_branches(cursor, engine, event, result)
            status = {
                "committed": "completed",
                "branched": "completed",
                "deferred": "deferred",
                "rejected": "rejected",
                "failed": "dead_letter",
            }.get(result.outcome, "rejected")
            cursor.execute(
                """
                UPDATE usms.event_inbox
                SET processing_status = %s
                WHERE instance_id = %s AND event_id = %s
                """,
                (status, engine.instance_id, event.event_id),
            )
            connection.commit()
            engine.journal = original_journal
            for record in temporary_journal.records():
                self._append_mirror(original_journal, record)
            return result

        except Exception:
            connection.rollback()
            engine.journal = original_journal
            rollback_snapshot = synced_snapshot or pre_sync_snapshot
            configuration, context, version, seen = rollback_snapshot
            engine.configuration = configuration
            engine.context = context
            engine.context_version = version
            engine._seen_event_ids = seen
            raise
        finally:
            self._close(connection, cursor)

"""PostgreSQL adapter integration tests.

These tests run only when USMS_TEST_DATABASE_URL is configured and the
PostgreSQL schema migration has been applied.
"""
from __future__ import annotations

import os
import uuid

import pytest

from usms import Event, GuardResult, MachineEngine, PostgresRuntimeAdapter
from usms.errors import IdempotencyConflict

DSN = os.getenv("USMS_TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not DSN, reason="USMS_TEST_DATABASE_URL is not configured")


def connection_factory():
    import psycopg
    return psycopg.connect(DSN)


def adapter():
    return PostgresRuntimeAdapter(connection_factory)


def basic_machine(machine_id: str):
    return {
        "schema_version": "1.0.0",
        "machine_id": machine_id,
        "machine_version": "1.0.0",
        "name": "PostgreSQL adapter integration machine",
        "initial_state_ids": ["start"],
        "states": [
            {"state_id": "start", "state_type": "atomic"},
            {"state_id": "done", "state_type": "final"}
        ],
        "execution_policy": {
            "processing_mode": "run_to_completion",
            "selection_mode": "deterministic",
            "unknown_guard_policy": "block",
            "event_ordering": "instance_fifo"
        },
        "transitions": [
            {
                "transition_id": "finish",
                "source_state_ids": ["start"],
                "target_state_ids": ["done"],
                "trigger": {"kind": "event", "event_type": "finish"},
                "action_ids": [],
                "priority": 1
            }
        ],
        "guard_ids": [],
        "action_ids": [],
        "invariant_ids": []
    }


def test_postgres_dispatch_persists_instance_execution_and_duplicate():
    import psycopg

    definition = basic_machine("integration." + uuid.uuid4().hex)
    engine = MachineEngine(definition)
    store = adapter()
    store.create_instance(engine, created_by="github-actions")

    event = Event(str(uuid.uuid4()), "finish", payload={"approved": True}, producer="ci")
    first = store.dispatch(engine, event)
    assert first.outcome == "committed"
    assert engine.configuration == {"done"}

    duplicate = store.dispatch(engine, event)
    assert duplicate.outcome == "duplicate"

    with psycopg.connect(DSN) as connection:
        instance = connection.execute(
            "SELECT active_configuration, context_version, lock_version FROM usms.machine_instances WHERE instance_id = %s",
            (engine.instance_id,),
        ).fetchone()
        records = connection.execute(
            "SELECT outcome FROM usms.execution_records WHERE instance_id = %s ORDER BY started_at, execution_id",
            (engine.instance_id,),
        ).fetchall()
        inbox = connection.execute(
            "SELECT processing_status, attempt_count FROM usms.event_inbox WHERE instance_id = %s AND event_id = %s",
            (engine.instance_id, event.event_id),
        ).fetchone()

    assert instance[0] == ["done"]
    assert instance[1] == 1
    assert instance[2] == 1
    assert sorted(row[0] for row in records) == ["committed", "duplicate"]
    assert inbox == ("completed", 1)


def test_postgres_deferred_event_can_be_retried_with_same_identity():
    import psycopg

    definition = basic_machine("integration.retry." + uuid.uuid4().hex)
    definition["guard_ids"] = ["evidence_ready"]
    definition["execution_policy"]["unknown_guard_policy"] = "defer"
    definition["transitions"][0]["guard_id"] = "evidence_ready"
    guard_calls = {"count": 0}

    def evidence_ready(context, event):
        guard_calls["count"] += 1
        return None if guard_calls["count"] == 1 else True

    engine = MachineEngine(definition, guards={"evidence_ready": evidence_ready})
    store = adapter()
    store.create_instance(engine, created_by="github-actions")
    event = Event(str(uuid.uuid4()), "finish", payload={"evidence": "later"}, producer="ci")

    deferred = store.dispatch(engine, event)
    assert deferred.outcome == "deferred"
    assert engine.configuration == {"start"}

    retried = store.dispatch(engine, event)
    assert retried.outcome == "committed"
    assert engine.configuration == {"done"}

    with psycopg.connect(DSN) as connection:
        inbox = connection.execute(
            "SELECT processing_status, attempt_count FROM usms.event_inbox WHERE instance_id = %s AND event_id = %s",
            (engine.instance_id, event.event_id),
        ).fetchone()
        outcomes = connection.execute(
            "SELECT outcome FROM usms.execution_records WHERE instance_id = %s ORDER BY recorded_at",
            (engine.instance_id,),
        ).fetchall()

    assert inbox == ("completed", 2)
    assert sorted(row[0] for row in outcomes) == ["committed", "deferred"]


def test_postgres_rejects_event_id_reuse_with_different_payload():
    definition = basic_machine("integration.idempotency." + uuid.uuid4().hex)
    engine = MachineEngine(definition)
    store = adapter()
    store.create_instance(engine, created_by="github-actions")
    event_id = str(uuid.uuid4())
    original = Event(event_id, "finish", payload={"version": 1}, producer="ci")
    changed = Event(event_id, "finish", payload={"version": 2}, producer="ci", occurred_at=original.occurred_at)

    assert store.dispatch(engine, original).outcome == "committed"
    with pytest.raises(IdempotencyConflict):
        store.dispatch(engine, changed)
    assert engine.configuration == {"done"}


def test_postgres_failed_action_does_not_persist_new_configuration():
    import psycopg

    definition = basic_machine("integration.rollback." + uuid.uuid4().hex)
    definition["action_ids"] = ["fail"]
    definition["actions"] = [{
        "action_id": "fail", "handler_id": "fail.handler", "handler_version": "1.0.0",
        "category": "internal", "effect_class": "context_write", "failure_policy": "abort"
    }]
    definition["transitions"][0]["action_ids"] = ["fail"]
    engine = MachineEngine(
        definition,
        actions={"fail": lambda context, event: (_ for _ in ()).throw(RuntimeError("expected test failure"))},
    )
    store = adapter()
    store.create_instance(engine, created_by="github-actions")
    event = Event(str(uuid.uuid4()), "finish", payload={"test": "rollback"}, producer="ci")

    result = store.dispatch(engine, event)
    assert result.outcome == "failed"
    assert engine.configuration == {"start"}

    with psycopg.connect(DSN) as connection:
        instance = connection.execute(
            "SELECT active_configuration, context_version, lock_version FROM usms.machine_instances WHERE instance_id = %s",
            (engine.instance_id,),
        ).fetchone()
        inbox = connection.execute(
            "SELECT processing_status FROM usms.event_inbox WHERE instance_id = %s AND event_id = %s",
            (engine.instance_id, event.event_id),
        ).fetchone()
    assert instance == (["start"], 0, 0)
    assert inbox == ("dead_letter",)



def test_postgres_persists_joint_multi_region_macrostep_atomically():
    import psycopg

    machine_id = "integration.parallel." + uuid.uuid4().hex
    definition = {
        "schema_version": "1.0.0",
        "machine_id": machine_id,
        "machine_version": "1.0.0",
        "name": "Parallel integration machine",
        "initial_state_ids": ["root"],
        "states": [
            {"state_id": "root", "state_type": "compound", "initial_child_state_id": "parallel"},
            {"state_id": "parallel", "state_type": "parallel", "parent_state_id": "root",
             "regions": [
                 {"region_id": "region-a", "initial_state_id": "a1", "state_ids": ["a1", "a2"]},
                 {"region_id": "region-b", "initial_state_id": "b1", "state_ids": ["b1", "b2"]}
             ]},
            {"state_id": "a1", "state_type": "atomic", "parent_state_id": "parallel"},
            {"state_id": "a2", "state_type": "atomic", "parent_state_id": "parallel"},
            {"state_id": "b1", "state_type": "atomic", "parent_state_id": "parallel"},
            {"state_id": "b2", "state_type": "atomic", "parent_state_id": "parallel"}
        ],
        "execution_policy": {
            "processing_mode": "run_to_completion",
            "selection_mode": "priority",
            "unknown_guard_policy": "block",
            "event_ordering": "instance_fifo"
        },
        "transitions": [
            {"transition_id": "advance-a", "source_state_ids": ["a1"], "target_state_ids": ["a2"],
             "trigger": {"kind": "event", "event_type": "advance_both"}, "action_ids": [], "priority": 1},
            {"transition_id": "advance-b", "source_state_ids": ["b1"], "target_state_ids": ["b2"],
             "trigger": {"kind": "event", "event_type": "advance_both"}, "action_ids": [], "priority": 1}
        ],
        "guard_ids": [], "action_ids": [], "invariant_ids": []
    }
    engine = MachineEngine(definition)
    store = adapter()
    store.create_instance(engine, created_by="github-actions")
    event = Event(str(uuid.uuid4()), "advance_both", producer="ci")

    result = store.dispatch(engine, event)
    assert result.outcome == "committed"
    assert result.selected_transition_ids == ["advance-a", "advance-b"]
    assert result.microstep_count == 1
    assert engine.configuration == {"root", "parallel", "a2", "b2"}

    with psycopg.connect(DSN) as connection:
        instance = connection.execute(
            "SELECT active_configuration, context_version, lock_version "
            "FROM usms.machine_instances WHERE instance_id = %s",
            (engine.instance_id,),
        ).fetchone()
        trace = connection.execute(
            "SELECT selected_transition_ids, microstep_count, outcome "
            "FROM usms.execution_records WHERE instance_id = %s AND event_id = %s",
            (engine.instance_id, event.event_id),
        ).fetchone()

    assert instance == (["a2", "b2", "parallel", "root"], 1, 1)
    assert trace == (["advance-a", "advance-b"], 1, "committed")


def test_postgres_persists_eventless_completion_trace():
    import psycopg

    definition = basic_machine("integration.completion." + uuid.uuid4().hex)
    definition["states"].insert(1, {"state_id": "processing", "state_type": "atomic"})
    definition["transitions"] = [
        {
            "transition_id": "begin",
            "source_state_ids": ["start"],
            "target_state_ids": ["processing"],
            "trigger": {"kind": "event", "event_type": "begin"},
            "action_ids": [],
            "priority": 1
        },
        {
            "transition_id": "complete",
            "source_state_ids": ["processing"],
            "target_state_ids": ["done"],
            "trigger": {"kind": "eventless"},
            "action_ids": [],
            "priority": 1
        }
    ]
    engine = MachineEngine(definition)
    store = adapter()
    store.create_instance(engine, created_by="github-actions")
    event = Event(str(uuid.uuid4()), "begin", producer="ci")

    result = store.dispatch(engine, event)
    assert result.outcome == "committed"
    assert result.selected_transition_ids == ["begin", "complete"]
    assert result.completion_transition_ids == ["complete"]
    assert result.microstep_count == 2

    with psycopg.connect(DSN) as connection:
        trace = connection.execute(
            "SELECT selected_transition_ids, completion_transition_ids, microstep_count "
            "FROM usms.execution_records WHERE instance_id = %s AND event_id = %s",
            (engine.instance_id, event.event_id),
        ).fetchone()

    assert trace == (["begin", "complete"], ["complete"], 2)

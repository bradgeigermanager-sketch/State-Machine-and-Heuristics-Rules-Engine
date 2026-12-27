BEGIN;

INSERT INTO usms.machine_definitions (
    machine_id, machine_version, schema_version, definition,
    definition_sha256, status, created_by
) VALUES (
    'smoke.machine', '1.0.0', '1.0.0',
    '{"machine_id":"smoke.machine","machine_version":"1.0.0"}'::jsonb,
    repeat('a', 64), 'published', 'ci-smoke'
);

-- Definition content is immutable, but lifecycle status may change.
UPDATE usms.machine_definitions SET status = 'deprecated'
WHERE machine_id = 'smoke.machine' AND machine_version = '1.0.0';
DO $$
BEGIN
    BEGIN
        UPDATE usms.machine_definitions
        SET definition = '{"tampered":true}'::jsonb
        WHERE machine_id = 'smoke.machine' AND machine_version = '1.0.0';
        RAISE EXCEPTION 'machine definition mutation unexpectedly succeeded';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM = 'machine definition mutation unexpectedly succeeded' THEN RAISE; END IF;
    END;
END;
$$;

INSERT INTO usms.machine_instances (
    instance_id, machine_id, machine_version, schema_version,
    active_configuration, context
) VALUES (
    '00000000-0000-4000-8000-000000000001',
    'smoke.machine', '1.0.0', '1.0.0',
    '["start"]'::jsonb, '{}'::jsonb
);

INSERT INTO usms.event_inbox (
    instance_id, event_id, event_type, schema_version,
    payload, producer, occurred_at
) VALUES (
    '00000000-0000-4000-8000-000000000001',
    'event-1', 'start', '1.0.0',
    '{"value":1}'::jsonb, '{"actor_type":"system","actor_id":"ci"}'::jsonb, now()
);

INSERT INTO usms.execution_records (
    execution_id, instance_id, machine_id, machine_version, schema_version,
    event_id, source_configuration, target_configuration,
    outcome, context_version_before, context_version_after, started_at
) VALUES (
    '00000000-0000-4000-8000-000000000002',
    '00000000-0000-4000-8000-000000000001',
    'smoke.machine', '1.0.0', '1.0.0', 'event-1',
    '["start"]'::jsonb, '["done"]'::jsonb,
    'committed', 0, 1, now()
);

INSERT INTO usms.branch_hypotheses (
    branch_id, instance_id, event_id, machine_id, machine_version,
    target_configuration, assumption, context_snapshot, context_version
) VALUES (
    'branch-1', '00000000-0000-4000-8000-000000000001', 'event-1',
    'smoke.machine', '1.0.0', '["done"]'::jsonb,
    '{"kind":"guard_unknown_assumed_true"}'::jsonb, '{}'::jsonb, 0
);

-- The event payload must be immutable while processing metadata remains mutable.
DO $$
BEGIN
    BEGIN
        UPDATE usms.event_inbox SET payload = '{"tampered":true}'::jsonb
        WHERE instance_id = '00000000-0000-4000-8000-000000000001' AND event_id = 'event-1';
        RAISE EXCEPTION 'event payload mutation unexpectedly succeeded';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM = 'event payload mutation unexpectedly succeeded' THEN RAISE; END IF;
    END;
    UPDATE usms.event_inbox SET processing_status = 'completed'
    WHERE instance_id = '00000000-0000-4000-8000-000000000001' AND event_id = 'event-1';
END;
$$;

-- Execution records cannot be rewritten.
DO $$
BEGIN
    BEGIN
        UPDATE usms.execution_records SET detail = 'rewrite'
        WHERE execution_id = '00000000-0000-4000-8000-000000000002';
        RAISE EXCEPTION 'execution mutation unexpectedly succeeded';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM = 'execution mutation unexpectedly succeeded' THEN RAISE; END IF;
    END;
END;
$$;

-- Branch content is immutable, but its lifecycle can be advanced.
DO $$
BEGIN
    BEGIN
        UPDATE usms.branch_hypotheses SET target_configuration = '["other"]'::jsonb
        WHERE branch_id = 'branch-1';
        RAISE EXCEPTION 'branch content mutation unexpectedly succeeded';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM = 'branch content mutation unexpectedly succeeded' THEN RAISE; END IF;
    END;
    UPDATE usms.branch_hypotheses SET branch_status = 'selected', resolved_at = now()
    WHERE branch_id = 'branch-1';
END;
$$;

INSERT INTO usms.outbox_events (instance_id, event_id, event_type, payload)
VALUES (
    '00000000-0000-4000-8000-000000000001',
    'event-out-1', 'machine.completed', '{"status":"done"}'::jsonb
);

ROLLBACK;

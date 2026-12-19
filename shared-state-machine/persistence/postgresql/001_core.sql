-- USMS PostgreSQL persistence baseline.
-- This is a reference schema, not yet a runtime adapter or production migration.
CREATE SCHEMA IF NOT EXISTS usms;

CREATE TABLE IF NOT EXISTS usms.machine_definitions (
    machine_id TEXT NOT NULL,
    machine_version TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    definition JSONB NOT NULL CHECK (jsonb_typeof(definition) = 'object'),
    definition_sha256 CHAR(64) NOT NULL,
    status TEXT NOT NULL DEFAULT 'published'
        CHECK (status IN ('draft', 'published', 'deprecated', 'withdrawn')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    created_by TEXT NOT NULL,
    PRIMARY KEY (machine_id, machine_version),
    CHECK (machine_version ~ '^[0-9]+\.[0-9]+\.[0-9]+([-.][0-9A-Za-z.-]+)?$')
);

CREATE TABLE IF NOT EXISTS usms.machine_instances (
    instance_id UUID PRIMARY KEY,
    machine_id TEXT NOT NULL,
    machine_version TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    active_configuration JSONB NOT NULL
        CHECK (jsonb_typeof(active_configuration) = 'array'),
    context JSONB NOT NULL DEFAULT '{}'::jsonb
        CHECK (jsonb_typeof(context) = 'object'),
    context_version BIGINT NOT NULL DEFAULT 0 CHECK (context_version >= 0),
    lock_version BIGINT NOT NULL DEFAULT 0 CHECK (lock_version >= 0),
    lifecycle_status TEXT NOT NULL DEFAULT 'active'
        CHECK (lifecycle_status IN ('active', 'suspended', 'completed', 'failed', 'archived')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    FOREIGN KEY (machine_id, machine_version)
        REFERENCES usms.machine_definitions(machine_id, machine_version)
);

CREATE INDEX IF NOT EXISTS machine_instances_machine_idx
    ON usms.machine_instances(machine_id, machine_version);
CREATE INDEX IF NOT EXISTS machine_instances_status_idx
    ON usms.machine_instances(lifecycle_status, updated_at);

CREATE TABLE IF NOT EXISTS usms.event_inbox (
    inbox_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    instance_id UUID NOT NULL REFERENCES usms.machine_instances(instance_id),
    event_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    payload JSONB NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    producer JSONB NOT NULL CHECK (jsonb_typeof(producer) = 'object'),
    occurred_at TIMESTAMPTZ NOT NULL,
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    sequence_number BIGINT,
    correlation_id TEXT,
    causation_id TEXT,
    processing_status TEXT NOT NULL DEFAULT 'received'
        CHECK (processing_status IN ('received', 'processing', 'deferred', 'completed', 'rejected', 'dead_letter')),
    attempt_count INTEGER NOT NULL DEFAULT 0 CHECK (attempt_count >= 0),
    last_error JSONB,
    UNIQUE (instance_id, event_id)
);

CREATE INDEX IF NOT EXISTS event_inbox_pending_idx
    ON usms.event_inbox(processing_status, received_at)
    WHERE processing_status IN ('received', 'deferred');

CREATE TABLE IF NOT EXISTS usms.execution_records (
    execution_id UUID PRIMARY KEY,
    instance_id UUID NOT NULL REFERENCES usms.machine_instances(instance_id),
    machine_id TEXT NOT NULL,
    machine_version TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    event_id TEXT,
    command_id TEXT,
    source_configuration JSONB NOT NULL CHECK (jsonb_typeof(source_configuration) = 'array'),
    target_configuration JSONB,
    candidate_transition_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    selected_transition_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    completion_transition_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    microstep_count INTEGER NOT NULL DEFAULT 0 CHECK (microstep_count >= 0),
    guard_results JSONB NOT NULL DEFAULT '[]'::jsonb,
    action_results JSONB NOT NULL DEFAULT '[]'::jsonb,
    invariant_results JSONB NOT NULL DEFAULT '[]'::jsonb,
    outcome TEXT NOT NULL CHECK (outcome IN (
        'eligible', 'selected', 'started', 'committed', 'rejected',
        'failed', 'compensated', 'rolled_back', 'indeterminate',
        'deferred', 'duplicate', 'branched'
    )),
    failure_category TEXT,
    detail TEXT,
    context_version_before BIGINT NOT NULL,
    context_version_after BIGINT NOT NULL,
    correlation_id TEXT,
    causation_execution_id UUID REFERENCES usms.execution_records(execution_id),
    started_at TIMESTAMPTZ NOT NULL,
    committed_at TIMESTAMPTZ,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    provenance_refs JSONB NOT NULL DEFAULT '[]'::jsonb,
    FOREIGN KEY (machine_id, machine_version)
        REFERENCES usms.machine_definitions(machine_id, machine_version),
    FOREIGN KEY (instance_id, event_id)
        REFERENCES usms.event_inbox(instance_id, event_id)
);

-- Forward-compatible additive upgrade for databases created by earlier draft migrations.\nALTER TABLE usms.execution_records\n    ADD COLUMN IF NOT EXISTS completion_transition_ids JSONB NOT NULL DEFAULT '[]'::jsonb,\n    ADD COLUMN IF NOT EXISTS microstep_count INTEGER NOT NULL DEFAULT 0 CHECK (microstep_count >= 0);\n\nCREATE INDEX IF NOT EXISTS execution_records_instance_time_idx
    ON usms.execution_records(instance_id, recorded_at DESC);
CREATE INDEX IF NOT EXISTS execution_records_outcome_idx
    ON usms.execution_records(outcome, recorded_at DESC);

CREATE TABLE IF NOT EXISTS usms.branch_hypotheses (
    branch_id TEXT PRIMARY KEY,
    instance_id UUID NOT NULL REFERENCES usms.machine_instances(instance_id),
    parent_branch_id TEXT,
    event_id TEXT NOT NULL,
    machine_id TEXT NOT NULL,
    machine_version TEXT NOT NULL,
    target_configuration JSONB NOT NULL CHECK (jsonb_typeof(target_configuration) = 'array'),
    assumption JSONB NOT NULL CHECK (jsonb_typeof(assumption) = 'object'),
    context_snapshot JSONB NOT NULL CHECK (jsonb_typeof(context_snapshot) = 'object'),
    context_version BIGINT NOT NULL,
    branch_status TEXT NOT NULL DEFAULT 'open'
        CHECK (branch_status IN ('open', 'selected', 'resolved', 'pruned', 'rejected')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    resolved_at TIMESTAMPTZ,
    resolution_execution_id UUID REFERENCES usms.execution_records(execution_id),
    UNIQUE (instance_id, branch_id),
    FOREIGN KEY (instance_id, parent_branch_id)
        REFERENCES usms.branch_hypotheses(instance_id, branch_id),
    FOREIGN KEY (instance_id, event_id)
        REFERENCES usms.event_inbox(instance_id, event_id),
    FOREIGN KEY (machine_id, machine_version)
        REFERENCES usms.machine_definitions(machine_id, machine_version)
);

CREATE INDEX IF NOT EXISTS branch_hypotheses_instance_status_idx
    ON usms.branch_hypotheses(instance_id, branch_status, created_at);

CREATE TABLE IF NOT EXISTS usms.action_effects (
    effect_id UUID PRIMARY KEY,
    instance_id UUID NOT NULL REFERENCES usms.machine_instances(instance_id),
    execution_id UUID REFERENCES usms.execution_records(execution_id),
    action_id TEXT NOT NULL,
    handler_version TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    effect_class TEXT NOT NULL CHECK (effect_class IN (
        'pure', 'context_write', 'external_reversible',
        'external_irreversible', 'human_effect'
    )),
    effect_status TEXT NOT NULL CHECK (effect_status IN (
        'intent_recorded', 'started', 'succeeded', 'failed',
        'compensation_started', 'compensated', 'indeterminate'
    )),
    request_digest CHAR(64),
    result_reference JSONB,
    error_detail JSONB,
    compensation_for UUID REFERENCES usms.action_effects(effect_id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (action_id, idempotency_key)
);

CREATE TABLE IF NOT EXISTS usms.outbox_events (
    outbox_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    instance_id UUID NOT NULL REFERENCES usms.machine_instances(instance_id),
    event_id TEXT NOT NULL UNIQUE,
    event_type TEXT NOT NULL,
    payload JSONB NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    published_at TIMESTAMPTZ,
    publish_attempts INTEGER NOT NULL DEFAULT 0 CHECK (publish_attempts >= 0),
    last_error JSONB
);

CREATE INDEX IF NOT EXISTS outbox_unpublished_idx
    ON usms.outbox_events(created_at)
    WHERE published_at IS NULL;

-- Immutable records: corrections are appended as new records with references.
CREATE OR REPLACE FUNCTION usms.reject_mutation()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'USMS record is append-only; append a correction or superseding record';
END;
$$;

CREATE OR REPLACE FUNCTION usms.protect_machine_definition_identity()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF ROW(NEW.machine_id, NEW.machine_version, NEW.schema_version, NEW.definition,
           NEW.definition_sha256, NEW.created_at, NEW.created_by)
       IS DISTINCT FROM
       ROW(OLD.machine_id, OLD.machine_version, OLD.schema_version, OLD.definition,
           OLD.definition_sha256, OLD.created_at, OLD.created_by) THEN
        RAISE EXCEPTION 'USMS machine definition content and version identity are immutable';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS machine_definitions_immutable ON usms.machine_definitions;
DROP TRIGGER IF EXISTS machine_definitions_identity_immutable ON usms.machine_definitions;
CREATE TRIGGER machine_definitions_identity_immutable
BEFORE UPDATE ON usms.machine_definitions
FOR EACH ROW EXECUTE FUNCTION usms.protect_machine_definition_identity();

DROP TRIGGER IF EXISTS machine_definitions_no_delete ON usms.machine_definitions;
CREATE TRIGGER machine_definitions_no_delete
BEFORE DELETE ON usms.machine_definitions
FOR EACH ROW EXECUTE FUNCTION usms.reject_mutation();

DROP TRIGGER IF EXISTS execution_records_immutable ON usms.execution_records;
CREATE TRIGGER execution_records_immutable
BEFORE UPDATE OR DELETE ON usms.execution_records
FOR EACH ROW EXECUTE FUNCTION usms.reject_mutation();

DROP TRIGGER IF EXISTS branch_hypotheses_immutable ON usms.branch_hypotheses;
CREATE TRIGGER branch_hypotheses_immutable
BEFORE DELETE ON usms.branch_hypotheses
FOR EACH ROW EXECUTE FUNCTION usms.reject_mutation();

-- machine_instances, event_inbox processing status, action_effects, and outbox
-- delivery status are operational mutable records with explicit versioning/
-- idempotency controls; their immutable source payloads should be guarded by
-- application permissions and, where required, additional column triggers.


CREATE OR REPLACE FUNCTION usms.protect_event_inbox_identity()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF ROW(NEW.instance_id, NEW.event_id, NEW.event_type, NEW.schema_version,
           NEW.payload, NEW.producer, NEW.occurred_at, NEW.received_at,
           NEW.sequence_number, NEW.correlation_id, NEW.causation_id)
       IS DISTINCT FROM
       ROW(OLD.instance_id, OLD.event_id, OLD.event_type, OLD.schema_version,
           OLD.payload, OLD.producer, OLD.occurred_at, OLD.received_at,
           OLD.sequence_number, OLD.correlation_id, OLD.causation_id) THEN
        RAISE EXCEPTION 'USMS event identity and payload are immutable';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS event_inbox_identity_immutable ON usms.event_inbox;
CREATE TRIGGER event_inbox_identity_immutable
BEFORE UPDATE ON usms.event_inbox
FOR EACH ROW EXECUTE FUNCTION usms.protect_event_inbox_identity();

CREATE OR REPLACE FUNCTION usms.protect_branch_hypothesis_identity()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF ROW(NEW.instance_id, NEW.parent_branch_id, NEW.event_id, NEW.machine_id,
           NEW.machine_version, NEW.target_configuration, NEW.assumption,
           NEW.context_snapshot, NEW.context_version, NEW.created_at)
       IS DISTINCT FROM
       ROW(OLD.instance_id, OLD.parent_branch_id, OLD.event_id, OLD.machine_id,
           OLD.machine_version, OLD.target_configuration, OLD.assumption,
           OLD.context_snapshot, OLD.context_version, OLD.created_at) THEN
        RAISE EXCEPTION 'USMS branch hypothesis content and lineage are immutable';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS branch_hypotheses_identity_immutable ON usms.branch_hypotheses;
CREATE TRIGGER branch_hypotheses_identity_immutable
BEFORE UPDATE ON usms.branch_hypotheses
FOR EACH ROW EXECUTE FUNCTION usms.protect_branch_hypothesis_identity();


CREATE OR REPLACE FUNCTION usms.protect_instance_identity()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF ROW(NEW.instance_id, NEW.machine_id, NEW.machine_version, NEW.schema_version, NEW.created_at)
       IS DISTINCT FROM
       ROW(OLD.instance_id, OLD.machine_id, OLD.machine_version, OLD.schema_version, OLD.created_at) THEN
        RAISE EXCEPTION 'USMS machine instance identity and pinned versions are immutable';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS machine_instance_identity_immutable ON usms.machine_instances;
CREATE TRIGGER machine_instance_identity_immutable
BEFORE UPDATE ON usms.machine_instances
FOR EACH ROW EXECUTE FUNCTION usms.protect_instance_identity();

CREATE OR REPLACE FUNCTION usms.protect_action_effect_identity()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF ROW(NEW.effect_id, NEW.instance_id, NEW.execution_id, NEW.action_id,
           NEW.handler_version, NEW.idempotency_key, NEW.effect_class,
           NEW.request_digest, NEW.compensation_for, NEW.created_at)
       IS DISTINCT FROM
       ROW(OLD.effect_id, OLD.instance_id, OLD.execution_id, OLD.action_id,
           OLD.handler_version, OLD.idempotency_key, OLD.effect_class,
           OLD.request_digest, OLD.compensation_for, OLD.created_at) THEN
        RAISE EXCEPTION 'USMS action effect identity and idempotency fields are immutable';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS action_effect_identity_immutable ON usms.action_effects;
CREATE TRIGGER action_effect_identity_immutable
BEFORE UPDATE ON usms.action_effects
FOR EACH ROW EXECUTE FUNCTION usms.protect_action_effect_identity();

CREATE OR REPLACE FUNCTION usms.protect_outbox_event_identity()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF ROW(NEW.instance_id, NEW.event_id, NEW.event_type, NEW.payload, NEW.created_at)
       IS DISTINCT FROM
       ROW(OLD.instance_id, OLD.event_id, OLD.event_type, OLD.payload, OLD.created_at) THEN
        RAISE EXCEPTION 'USMS outbox event identity and payload are immutable';
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS outbox_event_identity_immutable ON usms.outbox_events;
CREATE TRIGGER outbox_event_identity_immutable
BEFORE UPDATE ON usms.outbox_events
FOR EACH ROW EXECUTE FUNCTION usms.protect_outbox_event_identity();

# USMS Reference Runtime 0.2c

This is an executable reference implementation of a deliberately bounded subset of USMS 1.0.0-draft.1.

## Implemented

- Event-triggered transitions.
- Eventless completion transitions with run-to-completion processing.
- A configurable positive `max_microsteps` bound (default 100).
- Whole-macrostep staging: the external event transition and all completion transitions are committed together only after the configuration reaches stability.
- Nested compound states with recursive initial-state entry.
- Parallel states with two or more explicit orthogonal regions.
- Initialization of every region and preservation of the other regions during a region-local transition.
- Complete active configuration representation, including all active compound ancestors and one active subconfiguration per parallel region.
- Atomic and final leaf states.
- Deterministic and priority selection with explicit conflict on unresolved ties.
- Three-valued guards: true, false, unknown.
- Alternative branch proposals that preserve hypotheses without executing actions or committing a winner (eventless transitions are not supported in branching mode).
- Deterministic state exit/entry ordering: deepest-first exits, transition actions, shallowest-first entries.
- Pure and context-write action staging.
- Pre-commit invariant hooks.
- In-memory event-ID deduplication and append-only in-memory/JSON Lines journals.
- Explicit rejection of unsupported features.

## Run-to-completion semantics

One call to `dispatch(event)` processes the matching event-triggered transition, if any, then evaluates enabled eventless transitions until none remain. Completion transitions are evaluated against the configuration and context staged by the preceding microstep. They run before the caller dispatches another external event.

The configured `max_microsteps` counts all transitions in the macrostep, including the event-triggered transition. If the limit is reached while another completion transition remains enabled, the entire macrostep is rolled back and a `microstep_limit` failure is recorded. An unknown completion guard under block/defer policy also prevents the macrostep from committing. The context version increments once per successful macrostep, not once per internal microstep.

If no event-triggered transition matches, enabled eventless transitions may still run. The runtime does not maintain its own external event queue; callers control when they submit the next event.

## Parallel-region execution boundary

A parallel state initializes every declared region. Each region has exactly one active direct child, which may itself be a nested compound state. A region-local transition must remain inside the same region and preserves the active configurations of all other regions.

If one event or completion evaluation enables transitions in multiple orthogonal regions, Runtime 0.2c reports a conflict rather than silently selecting one by priority or list order. It does not yet combine disjoint regional transitions into one atomic multi-region microstep. Transitions that exit an active parallel state or cross a region boundary are also rejected.

## Not yet implemented

- Atomic simultaneous transition sets across orthogonal regions.
- Exiting parallel states through cross-region synchronization.
- History states.
- External effects, retry orchestration, saga compensation, and reconciliation.
- Automated crash-recovery workers, outbox replay, and action-effect reconciliation.
- Multi-region/distributed deployment guarantees and state migration execution.

The in-memory MachineEngine alone provides only process-local deduplication and journaling. The optional PostgreSQL adapter adds durable event deduplication, deferred-event retry, per-instance row locking, and transactional persistence of the instance snapshot plus execution evidence. It does not provide an external-effect dispatcher or an automated recovery worker.

## Action and failure boundary

State exit actions execute deepest-first, transition actions next, and state entry actions shallowest-first. Equal-depth state actions use ascending state ID as a deterministic tie-breaker. Actions are staged against a copied context. A pure action must return no patch; a context-write action must return a mapping patch. Any action exception, invalid patch, failed invariant, unknown completion guard, or microstep-limit breach prevents the staged macrostep from being committed.

This is an in-process staging guarantee, not a distributed transaction guarantee. Handlers must remain free of external side effects; the runtime cannot roll back an external system that a handler improperly modifies.

## Explicitly unsupported

Runtime 0.2c rejects history pseudostates, eventless transitions in branching mode, multiple active roots, transitions with multiple sources or targets, external/irreversible/human action categories, and unsupported cross-region execution. Specification support does not imply runtime support.

## Run tests

From this directory:

    python -m pip install -e ".[test]"
    pytest

The in-memory runtime core uses only the Python standard library. Pytest is needed for tests; the optional PostgreSQL adapter additionally requires psycopg 3 (install with the postgres extra).


## PostgreSQL persistence adapter

The optional `PostgresRuntimeAdapter` wraps a runtime dispatch in a PostgreSQL transaction. It uses row locking, durable event-inbox deduplication, immutable machine-definition digests, execution records, branch-hypothesis persistence, and atomic instance snapshot updates. Deferred events can be retried with the same event identity; reusing an event ID with a different payload raises an idempotency conflict.

Install with:

    python -m pip install -e ".[postgres,test]"

The adapter accepts a DB-API connection factory, so psycopg is optional and is not imported by the runtime core. The adapter's database transaction is authoritative; the configured local journal is a best-effort mirror. See [the PostgreSQL persistence profile](../persistence/postgresql/README.md) for its transaction boundary and production limitations.

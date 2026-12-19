# PostgreSQL Persistence Profile

The SQL migration in `001_core.sql` is a reference relational persistence baseline. It is applied by GitHub Actions against PostgreSQL 16 and covered by migration smoke tests. The Python runtime also includes an optional DB-API adapter in `runtime/usms/postgres.py`; its integration tests run after the migration in CI using psycopg 3.

## Runtime adapter

Install the optional dependency from the runtime directory:

    python -m pip install -e ".[postgres,test]"

The adapter is initialized with a connection factory and exposes:
- `create_instance(engine, created_by=...)`: registers the immutable machine definition by canonical SHA-256 digest and persists the initial instance snapshot.
- `dispatch(engine, event)`: locks the instance row, inserts or resumes the durable event-inbox record, synchronizes the engine from the persisted snapshot, dispatches the event, and writes execution evidence plus the new instance snapshot in one transaction.

The adapter enforces durable event identity. Reusing an event ID with a different immutable payload/provenance raises `IdempotencyConflict`. Terminal inbox outcomes are returned as duplicates. Deferred inbox events may be retried with the same event identity; each attempt is counted. Machine definition versions are immutable and their canonical content digest must match the stored definition.

The PostgreSQL execution record is authoritative. The engine's configured local journal is a best-effort mirror; a mirror append error is exposed as `last_journal_error` and does not undo an already committed database transaction.

## Tables

- `machine_definitions`: immutable, version-pinned machine definitions.
- `machine_instances`: current configuration, context, lifecycle, and optimistic-lock versions.
- `event_inbox`: durable event receipt, per-instance deduplication, retry status, and attempt count.
- `execution_records`: append-only execution outcomes and transition evidence.
- `branch_hypotheses`: separately persisted alternative configurations and lineage.
- `action_effects`: idempotency keys, effect outcomes, and compensation relationships.
- `outbox_events`: reliable publication queue for events emitted after state changes.

## Transaction boundary

The adapter uses one database transaction for:
1. locking the machine instance row;
2. inserting or resuming the event inbox row;
3. synchronizing the runtime snapshot from the locked instance;
4. staging the in-process state-machine macrostep;
5. persisting the new configuration/context and incremented versions when committed;
6. appending the execution record and any branch hypotheses;
7. marking the inbox outcome.

The instance update is guarded by the expected `lock_version`, even though the row lock serializes updates for the current adapter.

External effects cannot be made atomic with a PostgreSQL transaction. Runtime 0.3.0 restricts actions to pure/context-write handlers. Future external effects require idempotent providers, durable action intents, outbox/saga orchestration, and reconciliation. A timeout after an external request may be indeterminate and must not be blindly retried if duplicate execution is harmful.

## Version pinning

Each instance references an exact `(machine_id, machine_version)` pair. Publishing a newer definition does not alter existing instances. Migration is a separate audited operation.

## Append-only policy

Machine-definition content and version identity reject UPDATE; the lifecycle status field may change. Machine definitions reject DELETE. Execution records reject UPDATE and DELETE. Branch hypothesis content and lineage are immutable; lifecycle status, resolution time, and resolution execution reference may change under controlled transactions. Deletion is rejected. Operational rows such as instances, inbox status, action-effect status, and outbox delivery state remain mutable under controlled transactions.

## Verification and remaining production work

CI verifies the migration, SQL smoke tests, and PostgreSQL adapter integration tests against PostgreSQL 16. Before production deployment, additional work remains:
- migration rollback/forward-compatibility strategy;
- configuration legality constraints and cross-table branch-lineage validation at the database boundary;
- role grants, row-level security where needed, tenant boundaries, encryption, and retention policies;
- crash recovery, outbox replay, action reconciliation, and distributed concurrency tests;
- event payload/context redaction and field-level retention decisions.

Passing CI demonstrates the tested reference behavior, not production readiness or multi-region distributed transaction guarantees.

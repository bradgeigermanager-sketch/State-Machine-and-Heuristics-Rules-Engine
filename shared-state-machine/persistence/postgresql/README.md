# PostgreSQL Persistence Profile

The SQL migration in `001_core.sql` is a proposed relational persistence baseline for USMS. It has not yet been executed against a PostgreSQL server and is not a production-ready database adapter.

## Tables

- `machine_definitions`: immutable, version-pinned machine definitions.
- `machine_instances`: current configuration, context, lifecycle, and optimistic-lock versions.
- `event_inbox`: durable event receipt and per-instance deduplication.
- `execution_records`: append-only execution outcomes and transition evidence.
- `branch_hypotheses`: separately persisted alternative configurations and lineage.
- `action_effects`: idempotency keys, effect outcomes, and compensation relationships.
- `outbox_events`: reliable publication queue for events emitted after state changes.

## Transaction boundary

A production adapter should use one database transaction for:
1. locking or compare-and-swapping the machine instance at its expected `lock_version`;
2. moving the inbox record into processing;
3. inserting action intents before external calls;
4. persisting the new configuration/context and incremented versions;
5. appending the execution record;
6. inserting emitted events into the outbox;
7. marking the inbox record complete.

External effects cannot be made atomic with a PostgreSQL transaction. Use idempotent action providers and an outbox/saga/reconciliation protocol. A timeout after an external request may be indeterminate and must not be blindly retried if duplicate execution is harmful.

## Version pinning

Each instance references an exact `(machine_id, machine_version)` pair. Publishing a newer definition does not alter existing instances. Migration is a separate audited operation.

## Append-only policy

Machine-definition content and version identity reject UPDATE; the lifecycle status field may change. Machine definitions reject DELETE. Execution records reject UPDATE and DELETE. Branch hypothesis content and lineage are immutable; lifecycle status, resolution time, and resolution execution reference may change under controlled transactions. Deletion is rejected. Operational rows such as instances, inbox status, action-effect status, and outbox delivery state remain mutable under controlled transactions.

## Required verification before production

- Execute migration against supported PostgreSQL versions.
- Add migration rollback/forward-compatibility strategy.
- Add constraints for configuration legality and cross-table branch lineage.
- Add role grants, row-level security where needed, encryption/retention policy, and tenant boundaries.
- Add transactional integration tests for duplicate event races, optimistic-lock conflicts, crash recovery, outbox replay, and action reconciliation.
- Decide whether event payloads and context require field-level redaction or external object storage.

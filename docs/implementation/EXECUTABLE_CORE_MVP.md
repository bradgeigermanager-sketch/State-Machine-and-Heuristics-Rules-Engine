# Executable State-Machine Core — MVP 0.1

**Status:** Proposed implementation baseline, subject to review. This package is a deliberately narrow executable foundation; it does not implement the full 21-engine architecture.

## Scope

The MVP provides typed case lifecycle states, explicit decision outcomes, a declarative transition registry, guard checks, optimistic aggregate-version checks, append-only event history, correction events, idempotency protection, and an in-memory event-store adapter.

## Lifecycle and outcome are separate

`CaseState` describes workflow progress. `DecisionOutcome` describes the substantive result. An approved and a rejected case can both be `COMPLETED`; they remain distinguishable through `decision_outcome`.

## Transition safety

- Only registered source-state/event pairs are accepted.
- Reviewer actions require a trusted authorization adapter to supply the `reviewer` role.
- Approval and rejection require completed checks and at least two distinct reviewer identities. The acting reviewer must be one of them.
- A blocked case retains its prior lifecycle state. Resumption requires an explicit resolved-block condition.
- A correction increments the aggregate version, appends a new event, and leaves the lifecycle and decision outcome unchanged.
- A stale expected version is rejected.
- Idempotency retries return the original result without appending a second event. Reuse of a key for a different command is rejected.

## Event history

Events are append-only within the store interface. Sequence numbers are assigned by the store. `occurred_at` and `recorded_at` are separate. A production store must make event append and aggregate version advancement atomic, enforce unique sequence numbers and idempotency keys, and provide durable replay.

## Limitations

The included `InMemoryEventStore` is process-local and non-durable. It is not suitable for production persistence or distributed concurrency. The package does not authenticate actors, implement a complete permission model, evaluate the full policy engine, provide cryptographic tamper evidence, or make legal/safety determinations. The `TransitionContext` must be constructed by trusted services, not accepted directly from untrusted clients.

The replay adapter uses the reviewer identities recorded in the event payload to reproduce the approval guard. A production event should additionally retain immutable review-record identifiers, the authorization decision reference, policy version, and rule versions that justified the action.

## Running

```bash
python -m pip install -e '.[test]'
pytest
```

## Next production requirements

1. Durable transactional event store with compare-and-swap.
2. Authentication and authorization adapter with auditable role grants.
3. JSON serialization/deserialization and schema validation tests.
4. Cryptographic event-chain or equivalent tamper-evidence strategy, with key management.
5. Rule/policy version resolution and effective-date evaluation.
6. Property-based and concurrency tests.
7. Database migration and backup/restore/replay verification.

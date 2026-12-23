# Durable Procedure Run Store

**Status:** Reference implementation; local filesystem only.

## Purpose

Persist procedure-run state across process restarts while retaining immutable revisions and a verifiable append-only journal. The store complements the in-memory procedure engine; it does not execute steps, evaluate arbitrary expressions, grant authority, or perform external side effects.

## Storage model

- Each run has a stable run ID and monotonically increasing storage revision.
- Each saved revision is a canonical JSON snapshot addressed by run ID, revision, and SHA-256 digest.
- Existing snapshots are never modified or deleted by the store.
- `procedure-runs.jsonl` records creation and updates. Each entry contains the snapshot path and digest, revision, timestamp, operation, and the preceding journal entry hash.
- Journal entries are hash-linked in append order. Verification checks entry hashes, chain continuity, per-run revision sequences, snapshot digests, and snapshot identity.
- Updates use optimistic concurrency: callers supply the revision they loaded. A stale writer is rejected rather than overwriting a newer revision.

## API

```python
store = ProcedureRunStore(".procedure-data")
saved = store.create(run)                 # returns revision 1
loaded = store.get(saved["id"])           # latest verified snapshot
loaded["context"]["checkpoint"] = "x"
saved = store.update(loaded, expected_revision=1)
report = store.verify()
runs = store.list_runs()
```

The caller must persist the returned revision after each successful update. A process restart can resume from `get(run_id)`; the caller must still validate that the referenced procedure definition version is available and matches the run's pinned identity.

## Integrity and concurrency boundaries

- SHA-256 detects accidental corruption and unsophisticated edits; it is not a digital signature.
- Hash chaining makes journal edits detectable when the chain is not recomputed. A privileged actor able to rewrite the entire store can recompute hashes.
- The lock serializes writers on a single local filesystem. Stale-lock recovery is intentionally not automatic; an operator must inspect a stranded lock before removing it.
- This implementation does not claim safe multi-host/NFS coordination, distributed consensus, authenticated actors, access control, encryption at rest, backup, retention, or disaster recovery.
- A crash after a snapshot is written but before its journal entry is appended can leave an unreferenced snapshot. Such an orphan is not treated as a committed revision.
- The journal is authoritative for committed revisions; snapshots alone do not establish that a revision was committed.

## Safe use

Treat store records as execution history, not proof that an external action occurred. External actions require a separate runtime with authorization, idempotency, reconciliation, and independently verifiable outcome evidence.

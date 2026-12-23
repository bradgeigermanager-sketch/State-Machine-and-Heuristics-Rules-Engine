# Workflow and Processing Integration Test Matrix

**Status:** Proposed test plan; not evidence of implemented or passing tests.

## 1. Workflow definition tests

- Sequential happy path.
- Conditional branches with every outcome.
- Missing default branch / unresolved condition.
- Parallel fork and all-of join.
- Any-of and quorum joins.
- Late branch completion after any-of join.
- Join with failed, cancelled, and timed-out branches.
- Nested subprocess and pinned subprocess version.
- Retry loop with maximum attempts and backoff.
- Rework loop with changed artifact and recorded reason.
- Intentional continuous workflow with cancellation path.
- Unreachable node, dead end, invalid reference, duplicate ID.
- Cycle without declared loop semantics is rejected.
- Mandatory gate cannot be bypassed by an alternate edge.

## 2. Runtime and durability tests

- Worker crashes before task start.
- Worker crashes after side effect but before acknowledgment.
- Duplicate event delivery.
- Out-of-order event delivery.
- Workflow restart from checkpoint.
- Timer survives process restart.
- Event wait is correlated to correct run.
- Cancellation while task is queued, running, and completed.
- In-flight run remains pinned to its definition version.
- Explicit migration maps pending nodes and timers correctly.
- Stale worker lease cannot commit after reassignment.

## 3. Assignment and queue tests

- Role / capability assignment.
- Multiple assignees and single accountable owner.
- Queue claim lease expiry and safe reassignment.
- Priority aging prevents starvation.
- Tenant quota and fair scheduling.
- Deadline expiry triggers configured escalation.
- No eligible worker yields a visible blocked state.
- Unauthorized assignee cannot access task artifacts.

## 4. Evidence and approval tests

- Required evidence absent.
- Evidence hash mismatch.
- Evidence from wrong workflow version.
- Reviewer differs from executor where independence is required.
- Approval bound to exact parameters and candidate version.
- Changed action invalidates prior approval.
- Evidence is structurally valid but semantically invalid.
- Unknown validation does not count as pass.
- Sensitive artifact cannot be accessed by unauthorized tenant.

## 5. Execution reliability tests

- Idempotent retry.
- Non-idempotent external action with deduplication.
- Timeout after remote effect; reconciliation before retry.
- Partial saga failure invokes compensation.
- Compensation failure remains visible as partial failure.
- Dead-letter replay requires authorization and records replay identity.
- Backpressure prevents unbounded queue growth.
- Rate limits and retry budgets are enforced.
- Local transaction rollback does not claim to reverse external side effects.

## 6. Pipeline and dataflow tests

- Valid and invalid port type compatibility.
- Schema evolution backward / forward compatibility.
- Missing value distinct from zero / false / empty.
- Unit conversion and dimensional mismatch.
- Numeric overflow, precision, rounding, NaN, infinity.
- Deterministic operator replay.
- Nondeterministic operator records seed / dependency where possible.
- One-to-many and many-to-one cardinality.
- Partitioned output completeness.
- Late and out-of-order streaming events.
- Window boundary and watermark behavior.
- Duplicate source event and deduplication.
- Checkpoint / sink commit recovery.
- Quarantine and dead-letter behavior.
- Lineage traces output back to every contributing input.

## 7. Privacy and tenant isolation tests

- Cross-tenant read / write denied by default.
- Cross-tenant workflow requires explicit authorization.
- Sensitive labels propagate through joins and aggregates.
- Redaction operation records policy and lineage.
- Secrets absent from logs and metrics.
- Retention expiry propagates to derived artifacts as policy requires.
- Untrusted operator cannot escape its sandbox or resource limits.

## 8. Observability tests

For each run, reconstruct:
- workflow and pipeline definition versions;
- trigger and input identities;
- task/operator attempts;
- state transitions and event order;
- assignments, approvals, and authority;
- artifacts, hashes, and lineage;
- retries, timeouts, compensation, and partial outcomes;
- queue and resource metrics;
- terminal result and outstanding work.

Verify traces are correlated, append-only where required, access-controlled, and do not leak protected payloads.

## 9. Tracker projection tests

- Simple linear workflow produces a one-current-stage tracker.
- Parallel workflow shows multiple active tasks.
- Rework is visible without creating duplicate work-item identity.
- Hold view includes expiry / review semantics appropriate to the hold type.
- Batch size is configurable, not fixed at 20.
- Stage timer distinguishes active work time from waiting time.
- Board view is derived from run state, not independently mutable duplicate state.
- Tracker refresh does not lose or overwrite workflow events.

## 10. Postmortem and learning tests

- Timeline facts are separated from interpretations.
- Multiple contributing causes can be recorded.
- Action item has owner, deadline, measurable completion criterion, and follow-up.
- "Be careful" alone is not accepted as a complete corrective action.
- Good-faith error is not automatically treated as misconduct.
- Intentional misconduct is not automatically excused by blameless language.
- Successful runs can generate learning reviews.
- Follow-up checks whether the corrective action reduced recurrence.

## 11. Property-based invariants

Generate random graphs, events, failures, and schedules and assert:
- no execution through an unauthorized gate;
- no task completes without required evidence;
- no stale lease commits;
- no duplicate protected side effect for one idempotency identity;
- no unbounded queue growth under configured backpressure;
- no cross-tenant data flow without explicit authorization;
- no run silently changes definition version;
- replay from a checkpoint preserves declared delivery semantics;
- every output has traceable lineage;
- every active task belongs to a valid run and definition.

## 12. Release gates

Do not label the subsystem production-ready until graph validation, runtime durability, fault injection, data correctness, security, privacy, load, migration, and recovery tests are implemented and pass for the declared operating profile.

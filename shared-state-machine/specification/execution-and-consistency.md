# Execution and Consistency Profile

**Applies to:** USMS 1.0.0-draft.1

## 1. Default processing model

The default processing model is run-to-completion per machine instance: one external event is processed through all of its required microsteps before the next external event is selected for that instance. A deployment MAY use queued or controlled-concurrent dispatch, but MUST declare ordering and isolation semantics.

## 2. Event ordering

Events SHOULD carry producer sequence numbers and occurrence timestamps. Receipt time MUST be stored separately when it differs from occurrence time. Distributed systems MUST NOT assume that receipt order equals occurrence order.

The runtime MUST define:
- ordering scope (instance, partition, aggregate, or global);
- duplicate detection window or durable deduplication policy;
- behavior for late events;
- behavior for missing sequence numbers;
- whether events may be deferred;
- dead-letter and replay policy.

## 3. Idempotency

An event identifier identifies one event record. An idempotency key identifies one intended effect. They are not interchangeable.

A repeated event with the same event ID SHOULD be treated as a duplicate. A repeated command with the same idempotency key MUST NOT create a second equivalent external effect when the action provider supports idempotency.

## 4. Commit model

The runtime SHOULD separate preparation from commit:
1. load a pinned machine definition and current instance version;
2. validate event and current configuration;
3. evaluate candidates and guards;
4. select transitions;
5. validate target configuration and invariants;
6. stage internal context changes;
7. perform declared external actions;
8. persist state, context version, and execution record atomically where possible.

If the database cannot atomically commit state and execution history, the implementation MUST provide a recovery/reconciliation mechanism and MUST NOT claim stronger guarantees than it provides.

## 5. External effects and sagas

External effects may be irreversible. Database rollback does not undo an email, payment, notification, physical act, or third-party API call.

For multi-step external workflows, use a saga-like action sequence:
- record each action intent;
- execute with idempotency protection;
- record observed outcome;
- run compensating action only when defined;
- record compensation outcome independently.

Compensation is a new effect, not deletion of the original effect.

## 6. Concurrency and optimistic control

A machine instance SHOULD expose a monotonically increasing context or aggregate version. A commit MUST detect if the instance changed since it was read. Conflicting writes MUST be retried from a fresh state or surfaced as a conflict; they MUST NOT silently overwrite one another.

Parallel regions may progress independently only if their shared-data access and synchronization rules are explicit. Branch alternatives must remain separate hypotheses and must not be merged as if they were parallel task completion.

## 7. Timeouts and retries

Every external action SHOULD have a timeout. Retry policy MUST define maximum attempts, retryable failures, backoff, jitter policy if used, and terminal handling. A timeout may mean the effect did not occur or that the response was lost after the effect occurred. Such cases may require reconciliation and an indeterminate outcome.

## 8. Persistence requirements

A durable execution record SHOULD include:
- execution ID and idempotency/correlation identifiers;
- machine ID, definition version, schema version, instance ID;
- event ID and immutable event reference;
- source and target configurations;
- candidate transitions and selection rationale;
- guard results and evaluator versions;
- action intents, results, and compensation links;
- invariant results;
- outcome and failure classification;
- actor/process identity;
- occurred, received, started, committed, and recorded timestamps;
- context version before and after commit.

## 9. Recovery rules

Recovery MUST be deterministic from persisted facts and declared policy. The runtime MUST distinguish:
- known not executed;
- known executed;
- execution failed;
- compensation completed;
- compensation failed;
- outcome indeterminate.

An indeterminate external effect MUST be reconciled before blindly retrying when duplication could cause harm.

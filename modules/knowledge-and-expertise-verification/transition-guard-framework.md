# Guarded state transitions and lifecycle ledger

## Purpose

Connect decision validity and scoped authorization to actual state-machine transitions. A transition is not merely a label change: it is a controlled operation with an identified source state, destination state, actor, action, resource, purpose, revision, prerequisites, decision record, timing constraints, approvals, and invariants.

The guard returns an evaluation only. The application that owns the state must perform its own atomic compare-and-swap, authorization check, and side effects. A successful evaluation is not a durable permission token.

## Evaluation outcomes

- `ALLOW`: all declared mandatory gates pass at evaluation time.
- `DENY`: an applicable mandatory condition is affirmatively refuted.
- `DEFER`: required evidence, approval, timing, or recovery information is missing or unresolved.
- `CONFLICT`: material evidence or guard results conflict.
- `STALE`: expected revision does not match current revision; reload and reevaluate.

Fail-closed means missing data never becomes permission. It does not mean missing data is treated as proof of misconduct or wrongdoing.

## Required checks

1. Registered transition ID and exact from/to state pair.
2. Stable request/entity identity and actor/action/resource/purpose.
3. Exact authorization subject, action, resource, and purpose match.
4. Authorization evidence is supported, within its timezone-aware effective interval, and not revoked.
5. Optimistic concurrency revision matches.
6. Required approval count and independent approval are satisfied.
7. Linked decision record is `VALID_FOR_RELIANCE` when policy requires it.
8. Every mandatory guard is present and PASS.
9. Every declared invariant is verified and PASS.
10. Warm-up, onboarding, cooling-off, or other not-before constraints have elapsed; deadlines have not passed.
11. Reversible operations declare a compensation transition; irreversible operations declare a recovery plan.

Exact matching is intentional. Wildcards, inherited permissions, implied purposes, and scope expansion require separately defined policy and tests; this module does not infer them.

## Lifecycle and recovery

The append-only lifecycle ledger permits only:

`PROPOSED → EVALUATED → AUTHORIZED → COMMITTED → VERIFIED`

Alternative paths include abort before commit, failure after commit, and either compensation or recovery-required handling. A failed committed operation cannot be silently marked successful. A compensation action is itself a new, independently authorized transition. Irreversible actions require a recovery plan rather than a fictional rollback.

The ledger validates event order and identity but does not prove that an external side effect occurred. A production adapter must record the external operation's idempotency key, result, state revision, and verification evidence.

## Atomic execution contract for adapters

A production adapter should:

1. Load the entity and current revision.
2. Evaluate this guard with the current authorization and decision evidence.
3. If not ALLOW, stop without side effects.
4. In one transaction, re-check authorization/revocation and compare the revision.
5. Apply the transition and append the event with a unique idempotency key.
6. Verify the resulting state and append VERIFIED, or append FAILED and invoke a separately authorized compensation/recovery workflow.
7. On retry, return the prior result for the same idempotency key; never repeat a non-idempotent side effect blindly.

The re-check in step 4 is essential: authorization may be revoked or state may change between evaluation and execution (time-of-check/time-of-use race).

## OWL, SHACL, and executable rules

- `transition-guard-rules.ttl` defines the vocabulary and state taxonomy.
- `transition-guard-shapes.ttl` constrains records.
- `python/transition_guard.py` evaluates gates and lifecycle edges.
- `python/test_transition_guard.py` exercises success, denial, deferral, conflict, staleness, timing, compensation, and lifecycle constraints.

OWL describes concepts and relationships; SHACL validates shape; Python enforces closed-world operational gates. RDF absence is not interpreted as false. The application-level UNKNOWN state remains explicit.

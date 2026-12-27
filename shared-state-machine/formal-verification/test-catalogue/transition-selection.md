# Transition Selection and Determinism

**IDs:** TR-001–TR-012

## Verification contract

The verifier evaluates transition eligibility using the machine's declared event, guard, priority, conflict, and unknown-result semantics. It must not infer determinism merely because a particular test fixture selected one transition.

| ID | Test | Required evidence |
|---|---|---|
| TR-001 | Single eligible transition | Selected transition ID and resulting configuration. |
| TR-002 | No eligible transition | Explicit no-transition outcome and unchanged-state guarantee where required. |
| TR-003 | Multiple eligible transitions | Resolution follows the declared selection/conflict policy. |
| TR-004 | Priority selection | Higher priority wins only where the specification says priority applies. |
| TR-005 | Equal-priority ambiguity | Ambiguity is surfaced or resolved by a declared deterministic tie-breaker. |
| TR-006 | Guard overlap | Produce a witness input satisfying both guards, or establish disjointness over the declared finite domain. |
| TR-007 | Unknown guard result | Apply the configured unknown policy; never coerce unknown to true. |
| TR-008 | Evaluation-order independence | Permuting definition order does not change outcomes where order is not semantic. |
| TR-009 | Duplicate event idempotency | Duplicate delivery does not duplicate state changes or side effects. |
| TR-010 | Concurrent event serialization | Show the declared ordering/linearization contract under concurrent submissions. |
| TR-011 | Replay duplicate prevention | Replaying an already committed event ID cannot apply it again. |
| TR-012 | Deterministic replay | Same journal and pinned versions reconstruct the same state/context or produce an explicit incompatibility. |

## Counterexample format

For overlap and nondeterminism, record the machine version, source configuration, event, context valuation, eligible transition IDs, selection result, and expected policy. Do not treat incidental array ordering as a policy unless the specification explicitly makes it normative.

## Limits

Concurrent/distributed guarantees require tests against the actual persistence and delivery boundary. An in-memory unit test cannot establish distributed exactly-once processing.

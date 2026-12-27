# Invariant and Constraint Verification

**IDs:** IN-001–IN-012  
**Status:** Draft catalogue; see the machine-readable registry for per-test status.

## Verification contract

An invariant is a predicate over a declared machine configuration and its trusted context. A verifier must state the checkpoints at which it is evaluated, whether the property is local or cross-region, and whether the explored transition relation is complete for the claimed scope.

| ID | Test | Required evidence |
|---|---|---|
| IN-001 | Invariant preservation | For each explored reachable transition, show the pre/post configuration and invariant result; return a violating trace. |
| IN-002 | Mutually exclusive outcomes | Show that incompatible outcome flags cannot both be true; the current runtime includes an invariant integration test for this case. |
| IN-003 | Required evidence before approval | Demonstrate that approval is unreachable when required evidence is absent, invalid, stale, or out of scope. |
| IN-004 | Actor identity integrity | Prove event payload fields cannot override authenticated actor identity supplied by the trusted boundary. |
| IN-005 | Aggregate version integrity | Show stale versions cannot overwrite newer committed state. |
| IN-006 | Referential integrity | Resolve every referenced state, actor, policy, evidence item, and related object. |
| IN-007 | Ownership constraints | Show only the declared owner/authority can mutate protected resources. |
| IN-008 | Resource limits | Verify declared state-space, depth, event-size, and execution bounds are enforced. |
| IN-009 | Expired permission | Show permissions outside their validity interval cannot authorize an action. |
| IN-010 | Cross-region invariants | Evaluate invariants over the combined parallel configuration, not each region in isolation only. |
| IN-011 | Failed-transition atomicity | Inject an invariant failure and verify no staged state/context mutation is committed. |
| IN-012 | Checkpoint coverage | Verify every required commit boundary re-evaluates all applicable invariants. |

## Failure semantics

A violation must identify the property ID, transition/event, machine version, checkpoint, and counterexample configuration. A runtime error is not a successful invariant check. Missing data must produce UNKNOWN/ERROR or a policy-defined block, never an implicit pass.

## Limits

A finite test suite samples behavior. Exhaustive invariant claims require a complete bounded transition graph or a sound symbolic method, with bounds and assumptions recorded.

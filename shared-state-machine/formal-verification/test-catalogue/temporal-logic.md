# Temporal Logic and Workflow Progression

**IDs:** TL-001–TL-012  
**Status:** Planned evaluator layer; these properties are not proved by the current propositional truth-table evaluator.

| ID | Test | Required model/check |
|---|---|---|
| TL-001 | Safety | No reachable trace enters a prohibited state. |
| TL-002 | Liveness | Under stated assumptions, an eligible process has a path to progress. |
| TL-003 | Eventual completion | Completion eventually occurs under explicit fairness/environment assumptions. |
| TL-004 | Bounded response | Required event occurs within a declared number of steps or time bound. |
| TL-005 | Persistent blocking | A blocked process cannot proceed until the required resolution event/evidence exists. |
| TL-006 | Block resolution | Valid resolution permits only the specified continuation. |
| TL-007 | Fairness | Continuously enabled work is not starved under the declared fairness model. |
| TL-008 | Timeout | Deadline and clock semantics produce the specified timeout behavior. |
| TL-009 | Cancellation | Cancellation reaches the declared terminal/recovery condition and prevents prohibited continuation. |
| TL-010 | Recovery | Recoverable failure has a reachable recovery path with preserved history. |
| TL-011 | Deadlock freedom | No unintended reachable configuration has no permitted progress. |
| TL-012 | Event ordering | Required before/after and exclusion constraints hold over traces. |

## Required model metadata

Pin the temporal-logic profile/version, transition relation, initial states, fairness assumptions, clock model, environment assumptions, and exploration bounds. Results must include a counterexample trace or progress witness when available.

## Soundness boundary

A bounded model-checking PASS applies only to the modeled system and explored bound. Liveness claims without fairness/environment assumptions are often misleading. The current runtime has no temporal model checker; report these properties as planned or blocked until one is integrated.

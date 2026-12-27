# State-machine structural properties

**Category:** `SM`  
**Catalogue version:** 1.0.0-draft.1

This document specifies reusable test cases. The catalogue's `implementation_status` field distinguishes executable coverage from planned verification. A test marked planned is a requirement, not a claim of current capability.

| Test ID | Test | Purpose | Expected result | Status |
|---|---|---|---|---|
| `SM-001` | Initial state validity | Every configured initial state is declared. | `PASS_OR_DEFINITION_ERROR` | `partially_implemented` |
| `SM-002` | Transition source validity | Every transition source refers to a declared state. | `PASS_OR_DEFINITION_ERROR` | `partially_implemented` |
| `SM-003` | Transition target validity | Every transition target refers to a declared state. | `PASS_OR_DEFINITION_ERROR` | `partially_implemented` |
| `SM-004` | Required-state reachability | Every state marked required is reachable from an initial configuration. | `REACHABLE` | `planned` |
| `SM-005` | Unreachable-state detection | Unreachable states are reported without silently deleting them. | `DIAGNOSTIC` | `planned` |
| `SM-006` | Dead-end detection | Nonterminal configurations with no eligible progress are reported. | `NO_UNINTENDED_DEAD_END` | `planned` |
| `SM-007` | Terminal-state behavior | Terminal states have no prohibited outgoing transitions. | `NO_PROHIBITED_EXIT` | `planned` |
| `SM-008` | State identity uniqueness | Duplicate state identifiers are rejected. | `DEFINITION_ERROR` | `implemented` |
| `SM-009` | Nested-state consistency | Parent-child references and active configurations are structurally valid. | `VALID_CONFIGURATION` | `partially_implemented` |
| `SM-010` | Parallel-region consistency | Parallel regions satisfy declared activation and completion constraints. | `VALID_CONFIGURATION` | `partially_implemented` |
| `SM-011` | Eventless completion bound | Eventless completion terminates within the configured microstep bound. | `BOUNDED_TERMINATION` | `implemented` |
| `SM-012` | Cycle classification | Cycles are detected and classified as intentional or hazardous. | `CYCLE_REPORT` | `planned` |

## Execution notes

- Bind each test to a specific machine, policy, rule-set and evaluator version when executing it.
- Record assumptions, input model, explored bounds and any counterexample or witness.
- Do not interpret a bounded PASS as an unbounded proof.
- Preserve UNKNOWN and INCONCLUSIVE outcomes; do not coerce them into PASS.

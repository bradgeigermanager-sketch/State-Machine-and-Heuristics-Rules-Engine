# Three-valued logic and uncertainty

**Category:** `TV`  
**Catalogue version:** 1.0.0-draft.3

This document specifies reusable test cases. The catalogue's `implementation_status` field distinguishes executable coverage from planned verification. A test marked planned is a requirement, not a claim of current capability.

| Test ID | Test | Purpose | Expected result | Status |
|---|---|---|---|---|
| `TV-001` | True AND Unknown | Strong Kleene conjunction returns Unknown. | `UNKNOWN` | `implemented` |
| `TV-002` | False AND Unknown | False dominates conjunction with Unknown. | `FALSE` | `implemented` |
| `TV-003` | True OR Unknown | True dominates disjunction with Unknown. | `TRUE` | `implemented` |
| `TV-004` | False OR Unknown | Strong Kleene disjunction returns Unknown. | `UNKNOWN` | `implemented` |
| `TV-005` | NOT Unknown | Negation preserves Unknown. | `UNKNOWN` | `implemented` |
| `TV-006` | Unknown implies False | Unknown antecedent and false consequent evaluate Unknown. | `UNKNOWN` | `implemented` |
| `TV-007` | Unknown authorization evidence | Unknown evidence cannot grant protected authorization. | `DENY_OR_BLOCK` | `planned` |
| `TV-008` | Missing versus negative evidence | Absence of a record is distinct from evidence of falsity. | `DISTINCT_STATES` | `planned` |
| `TV-009` | Conflicting evidence | Incompatible evidence produces conflict or indeterminate result. | `CONFLICT` | `planned` |
| `TV-010` | Implicit unknown coercion | Implicit conversion of Unknown to Boolean is rejected. | `ERROR` | `planned` |

## Execution notes

- Bind each test to a specific machine, policy, rule-set and evaluator version when executing it.
- Record assumptions, input model, explored bounds and any counterexample or witness.
- Do not interpret a bounded PASS as an unbounded proof.
- Preserve UNKNOWN and INCONCLUSIVE outcomes; do not coerce them into PASS.

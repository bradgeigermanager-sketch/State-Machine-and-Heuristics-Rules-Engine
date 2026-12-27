# Propositional logic and inference

**Category:** `PL`  
**Catalogue version:** 1.0.0-draft.3

This document specifies reusable test cases. The catalogue's `implementation_status` field distinguishes executable coverage from planned verification. A test marked planned is a requirement, not a claim of current capability.

| Test ID | Test | Purpose | Expected result | Status |
|---|---|---|---|---|
| `PL-001` | Excluded middle | P OR NOT P is true under every two-valued assignment. | `TAUTOLOGY` | `implemented` |
| `PL-002` | Contradiction | P AND NOT P has no satisfying assignment. | `UNSATISFIABLE` | `implemented` |
| `PL-003` | Modus ponens | P and P implies Q entail Q. | `ENTAILED` | `implemented` |
| `PL-004` | Modus tollens | NOT Q and P implies Q entail NOT P. | `ENTAILED` | `implemented` |
| `PL-005` | Affirming the consequent | Q and P implies Q do not entail P. | `COUNTEREXAMPLE` | `implemented` |
| `PL-006` | Denying the antecedent | NOT P and P implies Q do not entail NOT Q. | `COUNTEREXAMPLE` | `implemented` |
| `PL-007` | De Morgan equivalence | NOT(P AND Q) is equivalent to NOT P OR NOT Q. | `EQUIVALENT` | `implemented` |
| `PL-008` | Associativity and commutativity | Reordering/grouping AND or OR preserves equivalence. | `EQUIVALENT` | `implemented` |
| `PL-009` | Contradictory premises | An inconsistent premise set has no satisfying model. | `UNSATISFIABLE` | `implemented` |
| `PL-010` | Irrelevant premise | Adding an independent premise does not invalidate an existing entailment. | `ENTAILED` | `implemented` |
| `PL-011` | Missing assignment | Evaluation without an atom's truth assignment fails explicitly. | `ERROR` | `implemented` |
| `PL-012` | Malformed formula | Unknown operators and invalid arities are rejected. | `ERROR` | `implemented` |

## Execution notes

- Bind each test to a specific machine, policy, rule-set and evaluator version when executing it.
- Record assumptions, input model, explored bounds and any counterexample or witness.
- Do not interpret a bounded PASS as an unbounded proof.
- Preserve UNKNOWN and INCONCLUSIVE outcomes; do not coerce them into PASS.

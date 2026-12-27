# Predicate logic and quantified rules

**Category:** `FO`  
**Catalogue version:** 1.0.0-draft.1

This document specifies reusable test cases. The catalogue's `implementation_status` field distinguishes executable coverage from planned verification. A test marked planned is a requirement, not a claim of current capability.

| Test ID | Test | Purpose | Expected result | Status |
|---|---|---|---|---|
| `FO-001` | Universal quantification | A universal claim holds only when every modeled member satisfies the predicate. | `ALL_MEMBERS_SATISFY` | `planned` |
| `FO-002` | Existential quantification | An existential claim requires a concrete witness. | `WITNESS_REQUIRED` | `planned` |
| `FO-003` | Empty universal domain | Universal quantification over an empty domain follows declared vacuous-truth semantics. | `TRUE` | `planned` |
| `FO-004` | Empty existential domain | Existential quantification over an empty domain is false. | `FALSE` | `planned` |
| `FO-005` | Quantifier negation | NOT FORALL x P(x) is equivalent to EXISTS x NOT P(x). | `EQUIVALENT` | `planned` |
| `FO-006` | Variable substitution | Substitution does not capture bound variables. | `NO_CAPTURE` | `planned` |
| `FO-007` | Entity identity | Distinct entity identifiers are not conflated by matching attributes alone. | `DISTINCT` | `planned` |
| `FO-008` | Relationship direction | Directed relations are not assumed symmetric. | `DIRECTION_PRESERVED` | `planned` |
| `FO-009` | Scope restriction | A predicate applies only within its declared scope. | `OUT_OF_SCOPE` | `planned` |
| `FO-010` | Inconsistent quantified constraints | Unsatisfiable quantified constraints are reported with a witness or proof trace where supported. | `INCONSISTENT` | `planned` |

## Execution notes

- Bind each test to a specific machine, policy, rule-set and evaluator version when executing it.
- Record assumptions, input model, explored bounds and any counterexample or witness.
- Do not interpret a bounded PASS as an unbounded proof.
- Preserve UNKNOWN and INCONCLUSIVE outcomes; do not coerce them into PASS.

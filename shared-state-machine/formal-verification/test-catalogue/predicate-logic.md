# Predicate logic and quantified rules

**Category:** `FO`  
**Catalogue version:** 1.0.0-draft.2

The reference evaluator implements a deliberately bounded, finite-domain fragment of first-order logic. It is not a general first-order theorem prover and does not establish claims outside the supplied finite structure.

| Test ID | Test | Purpose | Expected result | Status |
|---|---|---|---|---|
| `FO-001` | Universal quantification | Every member of the selected finite domain satisfies the predicate. | `ALL_MEMBERS_SATISFY` | `implemented` |
| `FO-002` | Existential quantification | An existential claim requires at least one concrete witness. | `WITNESS_REQUIRED` | `implemented` |
| `FO-003` | Empty universal domain | Universal quantification over an empty domain follows vacuous-truth semantics. | `TRUE` | `implemented` |
| `FO-004` | Empty existential domain | Existential quantification over an empty domain is false. | `FALSE` | `implemented` |
| `FO-005` | Quantifier negation | NOT FORALL x P(x) agrees with EXISTS x NOT P(x) on the same finite domain. | `EQUIVALENT` | `implemented` |
| `FO-006` | Variable substitution | Substitution does not capture bound variables. | `NO_CAPTURE` | `planned` |
| `FO-007` | Entity identity | Distinct entity identifiers are not conflated merely because attributes match. | `DISTINCT` | `implemented` |
| `FO-008` | Relationship direction | Directed relations are not assumed symmetric. | `DIRECTION_PRESERVED` | `implemented` |
| `FO-009` | Scope restriction | A quantified predicate applies only within its declared domain. | `OUT_OF_SCOPE` | `implemented` |
| `FO-010` | Inconsistent quantified constraints | Unsatisfiable quantified constraints are reported with a witness or proof trace where supported. | `INCONSISTENT` | `planned` |

## Data-only formula grammar

A formula is JSON data, never executable source code.

- Boolean constants: `true`, `false`
- Predicate: `{"op":"pred","name":"Approved","args":[{"var":"person"}]}`
- Equality: `{"op":"eq","left":{"var":"x"},"right":"person-1"}`
- Quantifier: `{"op":"forall","var":"x","domain":"people","body":FORMULA}` or `exists`
- Connectives: `not`, `and`, `or`, `implies`, `iff`, `xor`

Variables use the explicit `{"var":"name"}` term form. Other JSON scalar terms are constants. A structure supplies finite named domains and predicate extensions (sets of tuples). A predicate must be declared even when its extension is empty; absence is not silently treated as a fact.

## Semantic and safety boundaries

- Quantifiers range only over the named finite domain. Empty-domain universal truth and existential falsity are explicit.
- The evaluator uses a closed-world interpretation for each declared predicate extension within the supplied finite structure. This is not an open-world OWL entailment result.
- Identity is identifier equality; matching descriptive attributes do not merge entities.
- Relations are ordered tuples. Symmetry must be explicitly declared or separately derived.
- Undeclared domains, predicates, unbound variables, malformed terms, duplicate domain members, and resource-limit exhaustion raise explicit errors.
- A successful evaluation means true in this finite structure only. It is not a proof over all possible individuals.
- Variable capture-avoiding substitution and quantified satisfiability are not implemented by this evaluator.

## Execution notes

Bind each test to exact machine, policy, rule-set, ontology, catalogue, and evaluator versions. Preserve assumptions, finite-domain contents, witness assignments, and bounds with each result. Never coerce UNKNOWN or INCONCLUSIVE into PASS.

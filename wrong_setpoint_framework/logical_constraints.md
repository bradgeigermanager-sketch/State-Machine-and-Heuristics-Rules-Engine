# Logical Constraints and Guardrails

## Predicates
Let Goal(g) mean g is an authorized overall goal; Supports(o,g) mean objective o is evidenced to support g; ProcedureFor(p,o) mean procedure p implements o; Validated(s,g) mean setpoint s is independently validated against g; OutcomeSupports(y,g) mean outcome evidence y supports g; ConstraintSatisfied(c) mean hard constraint c is satisfied; Authorized(change) mean a change has valid authority.

## Invariants
1. **No unsupported objective:** every operational objective must trace to at least one authorized goal.
2. **Procedure traceability:** every procedure must implement a defined operational objective.
3. **Setpoint validation:** a setpoint must be validated against its parent goal before consequential use.
4. **No compliance-to-success inference:** procedure followed does not imply outcome supports goal.
5. **No stability-to-safety inference:** stable state does not imply safe state.
6. **No proxy identity substitution:** proxy metric does not imply equivalence to actual goal.
7. **Constraint precedence:** hard constraints must remain satisfied or the domain-approved safe-mode/escalation path must be invoked.
8. **Audited change:** every material change requires valid authority and recorded provenance.
9. **Explicit uncertainty:** an unverified claim cannot be reported as verified fact.
10. **Recovery evidence:** recovery may be declared only after criteria are met over the required observation window.
11. **Independent validation:** target-maintainer status alone does not establish independent-validator status.
12. **No silent baseline replacement:** preserve prior baseline, record rationale, and revalidate dependencies.

## Runtime guardrail
Before consequential action: verify goal/authority; objective trace; target and data freshness; hard constraints; expected effects and uncertainty; and delegated authority. If a required check fails or is indeterminate, invoke the domain-defined safe fallback or escalation rule.

## OWL, SHACL, and rules
Use OWL/RDF for classes and declared relationships; SHACL for structural/cardinality validation; a rules engine for operational inference; executable tests for behavior; and signed/versioned evidence for provenance. OWL alone does not prove empirical validity or execute procedural guardrails. A graph edge asserting validatedAgainst must be backed by evidence and review metadata.

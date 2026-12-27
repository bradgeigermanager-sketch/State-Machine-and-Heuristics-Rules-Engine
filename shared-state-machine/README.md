# Shared State-Machine Foundation

**Specification:** Universal State-Machine Specification (USMS)  
**Version:** 1.0.0-draft.1  
**Status:** Proposed normative baseline; not yet frozen

This directory establishes reusable state-machine contracts for the Fact-Checked Decision Engine and the planned separate Linguistic State-Machine Library. It supplements, and does not replace, the existing repository architecture.

## Specification

- [Universal State-Machine Specification](specification/universal-state-machine-specification.md)
- [Execution and Consistency Profile](specification/execution-and-consistency.md)
- [Transition Selection and Conflict Resolution](specification/transition-selection.md)
- [Semantic Validation Checklist](specification/semantic-validation.md)
- [Hierarchical and Parallel State Semantics](specification/hierarchical-and-parallel-state-semantics.md)
- [Hierarchy Capability and Migration Rules](specification/hierarchy-migration-and-capability-negotiation.md)

## Domain profiles

- [Decision-Processing Profile](profiles/decision-processing-profile.md)
- [Linguistic-Processing Profile](profiles/linguistic-processing-profile.md)

The profiles share the generic execution contract but retain separate domain objects, invariants, and semantics.

## Formal verification

- [Formal Verification and Test Catalogue](formal-verification/README.md): 128 reusable test definitions across 11 categories, with a machine-readable registry, JSON Schema, and category specifications.
- [Formal Logic Testing and Conformance](specification/formal-logic-testing.md): currently implemented finite propositional logic, strong Kleene three-valued evaluation, portable vectors, and runtime invariant integration.

The catalogue is broader than the current evaluator. Predicate logic, comprehensive graph analysis, policy/evidence verification, and temporal model checking remain planned or partial. Consult each test's implementation status; catalogue inclusion is not evidence of execution or success.

## Contracts and validation

- [JSON Schemas](schemas/), including explicit orthogonal-region definitions
- [Example machines](examples/)
- [Conformance vectors](conformance/test-vectors.json)
- [Formal logic vectors](conformance/formal-logic-vectors.json)
- [Schema and semantic validator](validation/README.md)
- [PostgreSQL persistence profile](persistence/postgresql/README.md)

## Reference runtime

See [runtime/README.md](runtime/README.md). Runtime 0.3.0 executes nested compound states, initializes parallel states with explicit orthogonal regions, and processes eventless completion transitions to stability within a bounded run-to-completion macrostep. Independent transitions in separate regions of the same active parallel parent can be jointly selected and committed as one atomic microstep, subject to disjoint state deltas, compatible staged writes, and combined invariant checks. Unsupported transition domains and cross-region barriers remain explicit rejection boundaries. History remains specification/schema/validation work only. External effects are also rejected rather than silently approximated.

## Conformance levels

- **Definition-conformant:** definition validates against schemas and semantic checks.
- **Runtime-conformant:** implementation passes required behavioral tests.
- **Profile-conformant:** implementation satisfies a domain profile.

A schema-valid document is not automatically behaviorally correct. Semantic validation and runtime tests are separate requirements.

## Compatibility policy

Definitions pin machine and schema versions. Runtime implementations MUST reject unsupported major schema versions and MUST NOT silently reinterpret a running instance using a newer definition.

## Current scope and limitations

This initial delivery establishes the normative model, interoperable JSON contracts, examples, conformance vectors, and an early reference runtime. It is not a production-ready workflow engine. The PostgreSQL DDL baseline is included and exercised by CI smoke tests; transactional runtime behavior, distributed event deduplication, and saga recovery remain distinct capabilities requiring their own verification. The hierarchy extension is specification/schema/validation work only; it is not yet fully executable.

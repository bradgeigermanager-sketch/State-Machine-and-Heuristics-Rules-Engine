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

## Domain profiles

- [Decision-Processing Profile](profiles/decision-processing-profile.md)
- [Linguistic-Processing Profile](profiles/linguistic-processing-profile.md)

The profiles share the generic execution contract but retain separate domain objects, invariants, and semantics.

## Contracts and validation

- [JSON Schemas](schemas/)
- [Example machines](examples/)
- [Conformance vectors](conformance/test-vectors.json)
- [Schema and semantic validator](validation/README.md)
- [PostgreSQL persistence profile](persistence/postgresql/README.md)

## Reference runtime

See [runtime/README.md](runtime/README.md). Runtime 0.1 is intentionally limited to one active atomic/final state per instance. It rejects hierarchical/parallel states and external effects rather than silently approximating them.

## Conformance levels

- **Definition-conformant:** definition validates against schemas and semantic checks.
- **Runtime-conformant:** implementation passes required behavioral tests.
- **Profile-conformant:** implementation satisfies a domain profile.

A schema-valid document is not automatically behaviorally correct. Semantic validation and runtime tests are separate requirements.

## Compatibility policy

Definitions pin machine and schema versions. Runtime implementations MUST reject unsupported major schema versions and MUST NOT silently reinterpret a running instance using a newer definition.

## Current scope and limitations

This initial delivery establishes the normative model, interoperable JSON contracts, examples, conformance vectors, and an early reference runtime. It is not a production-ready workflow engine. The PostgreSQL DDL baseline is now included and is exercised by CI smoke tests; a transactional runtime adapter, distributed event deduplication, hierarchical/parallel execution, and saga recovery remain future milestones.

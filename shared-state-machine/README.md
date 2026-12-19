# Shared State-Machine Foundation

**Specification:** Universal State-Machine Specification (USMS)  
**Version:** 1.0.0-draft.1  
**Status:** Proposed implementation baseline; not yet frozen

This directory establishes reusable state-machine contracts for the Fact-Checked Decision Engine and the planned Linguistic State-Machine Library. It supplements, and does not replace, the existing repository architecture.

## Contents

- specification/universal-state-machine-specification.md — normative foundation
- specification/execution-and-consistency.md — execution lifecycle, ordering, retries, and external effects
- schemas/ — JSON Schema Draft 2020-12 contracts
- examples/ — decision and linguistic example machines
- conformance/ — behavioral test vectors and acceptance criteria

## Conformance levels

- **Definition-conformant:** definition validates against the schemas and semantic checks.
- **Runtime-conformant:** implementation passes the required behavioral tests.
- **Profile-conformant:** implementation satisfies a domain profile, such as decision processing or linguistic interpretation.

A schema-valid document is not automatically behaviorally correct. Semantic validation and runtime tests are separate requirements.

## Compatibility policy

Definitions pin both the machine version and schema version. Runtime implementations MUST reject unsupported major schema versions and MUST NOT silently reinterpret a running instance using a newer definition.

## Current scope

This initial delivery establishes the normative model, interoperable JSON contracts, examples, and conformance vectors. It does not claim that a production runtime, database adapter, or linguistic parser has been implemented.

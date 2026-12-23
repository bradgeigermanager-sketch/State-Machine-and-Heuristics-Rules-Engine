# Specialized Element Models

**Status:** Proposed schema contracts  
**Version:** 0.1.0

The `schemas/elements/` directory defines the first specialized framework element contracts.

| Schema | Kind | Responsibility |
|---|---|---|
| `state-model.schema.json` | StateModel | States, transitions, triggers, guards, variables, invariants |
| `rule.schema.json` | Rule | Explicit condition and conclusion |
| `heuristic.schema.json` | Heuristic | Defeasible method, applicability, quality, fallback |
| `policy.schema.json` | Policy | Normative effect, scope, exceptions, enforcement |
| `data-contract.schema.json` | DataContract | Schema, semantics, quality, privacy, compatibility |
| `processing-operator.schema.json` | ProcessingOperator | Typed ports, effects, execution, failure, security |
| `component-manifest.schema.json` | ComponentManifest | Registry identity, kind, digest, dependencies, compatibility, conformance |

## Semantic boundaries

- State models describe state and legal transitions; workflow graphs describe orchestration.
- Rules express explicit conditional logic; heuristics express defeasible guidance.
- Policies express normative requirements and prohibitions; enforcement is a separate capability.
- Data schemas describe shape; data contracts also describe meaning and operational expectations.
- Operator declarations describe interfaces and effects; they do not make an implementation executable.
- Component manifests describe reusable artifacts and dependencies; a resolver must pin exact versions and digests.

## Validation and implementation boundary

These contracts target JSON Schema Draft 2020-12. They are design-time schemas, not interpreters or runtime enforcement. The first validation pass should check schema loading and positive/negative fixtures. Semantic validation remains a separate layer and should cover duplicate identifiers, dangling references, transition endpoints, dependency cycles, version constraints, and port compatibility.

Dependency ranges are currently represented as strings. A version-constraint grammar must be specified and tested before resolution is implemented; consumers must not guess range semantics.

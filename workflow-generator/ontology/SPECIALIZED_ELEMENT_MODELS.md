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
| `rule-set.schema.json` | RuleSet | Rule grouping, evaluation strategy, conflicts, firing bounds |
| `rule-evaluation-profile.schema.json` | RuleEvaluationProfile | Matching, agenda ordering, determinism, trace, bounds |
| `statechart-profile.schema.json` | StatechartProfile | Hierarchy, orthogonal regions, history, transition semantics |
| `petri-net.schema.json` | PetriNet | Places, transitions, typed arcs, tokens, firing policy |
| `event-contract.schema.json` | EventContract | Event identity, payload, causality, ordering, delivery, idempotency |

## Semantic boundaries

- State models describe state and legal transitions; workflow graphs describe orchestration.
- Rules express explicit conditional logic; heuristics express defeasible guidance.
- Policies express normative requirements and prohibitions; enforcement is a separate capability.
- Data schemas describe shape; data contracts also describe meaning and operational expectations.
- Operator declarations describe interfaces and effects; they do not make an implementation executable.
- Component manifests describe reusable artifacts and dependencies; a resolver must pin exact versions and digests.

## Validation and implementation boundary

These contracts target JSON Schema Draft 2020-12. They are design-time schemas, not interpreters or runtime enforcement. The first validation pass should check schema loading and positive/negative fixtures. Semantic validation remains a separate layer and should cover duplicate identifiers, dangling references, transition endpoints, hierarchy cycles, region membership, Petri-net arc direction and endpoint types, event schema references, dependency cycles, version constraints, and port compatibility.

Rule sets require bounded evaluation; ambiguous rule conflicts must follow an explicit strategy. Statechart hierarchy and region semantics must not be approximated as flat FSM behavior. Petri-net variants retain distinct arc and token semantics. Event delivery guarantees are declarations, not evidence that an implementation provides them.

Dependency ranges are currently represented as strings. A version-constraint grammar must be specified and tested before resolution is implemented; consumers must not guess range semantics.

The advanced contracts are documented in [Advanced Element Contracts](ADVANCED_ELEMENT_MODELS.md). Positive fixtures and schema meta-validation are maintained in `tests/test_advanced_element_schemas.py`; cross-reference and graph-semantic validation remain the next implementation layer.

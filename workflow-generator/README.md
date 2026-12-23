# Workflow Generator and Processing System

**Status:** Initial formal specification and reusable template set  
**Version:** 0.1.0  
**Location:** `workflow-generator/`

## Purpose

Convert process requirements, supplied as prose, documents, existing procedures, structured records, or partial knowledge, into validated, versioned, reusable workflow definitions and execution artifacts.

The generator is a design-time system. It does not execute generated external actions merely because a workflow was described or generated. Execution requires a separate authorized runtime and explicit activation.

## Canonical lifecycle

`INTAKE → NORMALIZE → ANALYZE → MODEL → VALIDATE → SIMULATE → PACKAGE → REGISTER → INSTANTIATE`

A generated definition is reusable; each use creates a separate workflow instance pinned to a specific immutable definition version.

## Files

- `specifications/framework-operating-procedures.md` — end-to-end procedures for intake, composition, validation, approval, release, authorization, runtime operation, recovery, change, and retirement.
- `templates/procedure-execution-record.yaml` — reusable record for an individual procedure invocation.
- `schemas/procedure-definition.schema.json` — machine-readable declarative procedure contract.
- `src/workflow_generator/procedure_engine.py` — procedure-run tracker with ordered steps, checks, evidence gates, and event history.
- `src/workflow_generator/procedure_store.py` — durable local store with immutable snapshots, revision checks, and a hash-linked journal.
- `specifications/procedure-engine.md` — engine behavior and implementation boundaries.
- `specifications/procedure-store.md` — persistence, integrity, concurrency, and recovery boundaries.

- `schemas/workflow-definition.schema.json` — JSON Schema contract for workflow definitions.
- `templates/workflow-template.yaml` — blank reusable workflow definition.
- `templates/requirements-intake.md` — requirements capture and ambiguity register.
- `examples/structured-process-register.json` — structured input example with conditional routing and a processing operator.
- `examples/release-readiness-procedure.json` — machine-readable example of a gated procedure definition.
- `specifications/generator-procedure.md` — generation algorithm, validation, simulation, packaging, and reuse rules.
- `examples/workflow-generator-self-hosting.yaml` — the generator's own process expressed using the template.

## Design principles

1. Requirements are source material, not executable instructions by default.
2. Preserve source wording, provenance, and uncertainty.
3. Separate facts, user requirements, assumptions, recommendations, and unresolved questions.
4. Never invent missing steps, authority, evidence, thresholds, or approvals.
5. Use the simplest workflow model that faithfully represents the process.
6. Support linear, branching, parallel, event-driven, cyclic, nested, scheduled, streaming, and adaptive workflows.
7. Keep control-flow dependencies distinct from data dependencies.
8. Make failure, retry, timeout, cancellation, compensation, and escalation explicit where relevant.
9. Validate graph structure and policy gates before activation.
10. Keep definitions immutable and executions separately identifiable.
11. Generate human-facing trackers as projections of the canonical definition and runtime state.
12. Treat simulation as analysis, not proof that production execution is safe.

## Initial implementation boundary

This release establishes the formal contract, intake, generator procedure, templates, and self-hosting example. The reference implementation provides baseline structural checks, optional full JSON Schema validation, topology-only simulation, and tracker projections. It is not a production workflow runtime, YAML parser, durable queue, scheduler, distributed executor, or production processing engine.

## Reference implementation

A dependency-light Python reference package now implements the first design-time slice:

- source text intake and provenance-preserving requirement normalization;
- structured process-model generation, including explicit dependencies, branches, parallel roots/sinks, actors, and processing operators;
- conservative draft workflow generation;
- structural graph and requirement-reference validation;
- bounded topology-only path enumeration;
- read-only tracker projection;
- CLI and unit-test suite.

Install and run from this directory:

```bash
python -m pip install -e ".[test,schema]"
python -m pytest
workflow-generator intake requirements.md -o requirements.json
workflow-generator generate requirements.json -o workflow.json --name "Example"
# Or generate from a structured register:
workflow-generator generate examples/structured-process-register.json -o workflow.json
workflow-generator validate workflow.json
workflow-generator simulate workflow.json
workflow-generator tracker workflow.json
```

See [implementation status](IMPLEMENTATION_STATUS.md), the [framework and immutable registry design](REGISTRY_AND_FRAMEWORK.md), and [approval-record schema](schemas/approval-record.schema.json). CI is defined in `.github/workflows/workflow-generator-tests.yml`.

This is an initial reference implementation, not a production orchestration service. In particular, simulation explores graph topology without evaluating conditions, executing operators, predicting timing, or touching external systems. Generated definitions remain inactive drafts.

## Framework ontology

The shared structural vocabulary is being developed under [`ontology/`](ontology/taxonomy.md): see the [element taxonomy](ontology/taxonomy.md), [machine-readable element catalog](ontology/element-catalog.json), [relationship catalog](ontology/relationship-catalog.json), [common element envelope schema](ontology/element-envelope.schema.json), and [lifecycle/governance model](ontology/lifecycle-model.md). These are proposed baseline contracts; specialized schemas and runtime implementations are being developed incrementally.
The specialized contracts are available in [`schemas/elements/`](schemas/elements/): state models, rules, heuristics, policies, data contracts, processing operators, reusable component manifests, rule sets, rule-evaluation profiles, statechart profiles, Petri nets, and event contracts. See [specialized element models](ontology/SPECIALIZED_ELEMENT_MODELS.md) and [advanced element models](ontology/ADVANCED_ELEMENT_MODELS.md) for semantic boundaries and the validation roadmap.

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

- `schemas/workflow-definition.schema.json` — JSON Schema contract for workflow definitions.
- `templates/workflow-template.yaml` — blank reusable workflow definition.
- `templates/requirements-intake.md` — requirements capture and ambiguity register.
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

This release establishes the formal contract, intake, generator procedure, template, and self-hosting example. It does not claim to provide a production workflow runtime, YAML parser, JSON Schema validator, simulator, queue, scheduler, or processing engine. Those are subsequent implementation milestones.

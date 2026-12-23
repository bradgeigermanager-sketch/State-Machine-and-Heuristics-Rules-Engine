# Implementation Status — 0.1.0

## Implemented

- [x] Text-source intake and provenance-preserving requirement normalization.
- [x] Conservative draft workflow generation in canonical JSON form.
- [x] Structured process-model graph generation with explicit edges, dependencies, parallel roots/sinks, actors, and processing operators.
- [x] Stable generated IDs and requirement references.
- [x] Structural graph checks: IDs, edge endpoints, start/end reachability, dangling requirements, decision branch warnings.
- [x] Full JSON Schema validation when the optional `schema` extra is installed.
- [x] Processing-operator baseline checks, including external side-effect/idempotency warning.
- [x] Explicit rejection of activation requests by the reference validator.
- [x] Topology-only path enumeration with bounded depth/path count.
- [x] Read-only tracker projection.
- [x] CLI commands for intake, generate, validate, simulate, and tracker.
- [x] Unit tests and GitHub Actions CI (including JSON Schema validation).\n- [x] Initial specialized JSON Schema contracts for state models, rules, heuristics, policies, data contracts, processing operators, and reusable component manifests (schema validation and semantic validators remain pending).
- [x] Framework facade composing generation, validation, simulation, tracker projection, and registry operations.\n- [x] Append-only, content-addressed workflow registry with immutable semantic versions, digest-bound approval evidence, retrieval, listing, and integrity verification.\n- [x] CLI commands for registry registration, listing, retrieval, and verification.

## Deliberately not implemented yet

- YAML input/output parsing (PyYAML is an optional dependency candidate, but no YAML adapter is implemented).
- Condition evaluation, expression sandbox, heuristic engine, and executable operator plugins.
- Durable run state, event store, queues, leases, scheduling, retries, and distributed coordination.
- Real parallel execution, stream processing, exactly-once transactions, and external side effects.
- Full simulation of timing, concurrency, resource use, policy semantics, or data values.
- Human identity, authentication, approval signing, or production activation.
- Tracker persistence or live synchronization.
- Automated enforcement of the framework-wide operating procedures, including production review/approval identity, activation authorization, durable run/event records, runtime policy rechecks, recovery orchestration, and operational conformance evidence. The procedures and test matrix are specifications, not implemented runtime controls.

## Verification

Run:

```bash
python -m pip install -e ".[test,schema]"
python -m pytest
```

The GitHub Actions job installs the schema extra, runs the unit tests, and compiles the Python modules.

CLI examples:

```bash
workflow-generator intake requirements.md -o requirements.json
workflow-generator generate requirements.json -o workflow.json --name "Example"
workflow-generator validate workflow.json
workflow-generator simulate workflow.json
workflow-generator tracker workflow.json
```

A generated definition remains a draft and is not execution-authorized.

- [x] Advanced design-time contracts for rule sets, rule-evaluation profiles, statechart profiles, Petri nets, and event contracts, with positive fixtures and JSON Schema meta-validation; cross-element semantic validation remains pending.
- [x] Initial in-memory procedure engine: definition checks, run identity, ordered/dependent steps, single active step, required check/evidence gates, and sequenced event history. Persistence, evidence verification, authorization, and external execution remain unimplemented.

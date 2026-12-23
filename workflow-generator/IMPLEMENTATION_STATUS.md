# Implementation Status — 0.1.0

## Implemented

- [x] Text-source intake and provenance-preserving requirement normalization.
- [x] Conservative draft workflow generation in canonical JSON form.
- [x] Stable generated IDs and requirement references.
- [x] Structural graph checks: IDs, edge endpoints, start/end reachability, dangling requirements, decision branch warnings.\n- [x] Full JSON Schema validation when the optional `schema` extra is installed.
- [x] Processing-operator baseline checks, including external side-effect/idempotency warning.
- [x] Explicit rejection of activation requests by the reference validator.
- [x] Topology-only path enumeration with bounded depth/path count.
- [x] Read-only tracker projection.
- [x] CLI commands for intake, generate, validate, simulate, and tracker.
- [x] Unit tests for baseline behaviors.

## Deliberately not implemented yet

- YAML input/output parsing (optional PyYAML dependency is declared).
- Full JSON Schema validation (optional jsonschema dependency is declared).
- Condition evaluation, expression sandbox, heuristic engine, and executable operator plugins.
- Durable run state, event store, queues, leases, scheduling, retries, and distributed coordination.
- Real parallel execution, stream processing, exactly-once transactions, and external side effects.
- Full simulation of timing, concurrency, resource use, policy semantics, or data values.
- Human identity, authentication, approval signing, or production activation.
- Tracker persistence or live synchronization.

## Verification

Run:

```bash
python -m pip install -e ".[test,schema]"
python -m pytest
```

The baseline CI job installs the schema extra and runs the full schema checks. The CLI can be run from this directory after installation:

```bash
workflow-generator intake requirements.md -o requirements.json
workflow-generator generate requirements.json -o workflow.json --name "Example"
workflow-generator validate workflow.json
workflow-generator simulate workflow.json
workflow-generator tracker workflow.json
```

A generated definition remains a draft and is not execution-authorized.

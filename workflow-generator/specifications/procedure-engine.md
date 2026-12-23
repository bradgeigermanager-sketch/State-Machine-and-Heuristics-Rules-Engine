# Procedure Engine — Initial Reference Implementation

**Status:** Implemented in-memory reference slice; not durable or production-authoritative.

The initial engine turns a declarative procedure definition into a separately identified run. It enforces ordered steps, explicit dependencies, declared check/evidence requirements, and completion gates. Each accepted mutation appends a sequenced event to the run history.

## Definition contract

A ProcedureDefinition uses API version framework-procedures/v1alpha1 and declares stable identity/version, ordered steps, optional dependencies, required checks and evidence references, step criticality, and purpose. The JSON Schema checks document shape. The Python semantic validator additionally checks unique step IDs/order, dangling dependencies, self-dependencies, and dependency ordering.

## Run lifecycle

IN_PROGRESS → COMPLETED | FAILED | ON_HOLD

A step follows PENDING → IN_PROGRESS → COMPLETED | FAILED | HELD.

A step cannot start until its declared dependencies and all earlier required steps are complete. A step cannot complete successfully while a required check is absent, failed, unknown, warning, or not applicable, or while required evidence references are absent.

## Important boundaries

- Check results are supplied by the caller; this engine does not execute validators or independently verify evidence.
- Evidence values are references, not uploaded content or cryptographic proof.
- Event history is append-only by API convention in this in-memory object, not tamper-proof storage.
- There is no persistence, locking, multi-process coordination, authentication, identity verification, authorization, scheduling, external action execution, retry orchestration, or recovery engine.
- The initial safe behavior is fixed: all declared checks must be PASS and all declared evidence references must be present for successful completion.
- This is a reference state tracker, not a production process-control system.

## Example

    run = create_run(procedure, initiated_by="reviewer")
    start_step(procedure, run, "validate")
    record_check(procedure, run, "validate", "schema", "PASS")
    add_evidence(procedure, run, "validate", "validation-report:123")
    complete_step(procedure, run, "validate")

The evidence reference must be declared by the step. No external action is performed.

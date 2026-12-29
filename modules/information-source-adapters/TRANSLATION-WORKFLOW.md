# Governed storage translation workflow

**Status:** Draft reference implementation v1.0.0. The workflow records decisions and evidence; it does not execute migrations, grant infrastructure permissions, or independently inspect translated data.

## 1. Lifecycle

`DRAFT → (assessment) → READY_FOR_REVIEW | CONDITIONAL_REVIEW | NEEDS_EVIDENCE | BLOCKED`

From review:
- `READY_FOR_REVIEW → AUTHORIZED` only after a separate approver confirms the exact scope.
- `CONDITIONAL_REVIEW → AUTHORIZED` only when the approver explicitly accepts the recorded assumptions and conditions.
- `NEEDS_EVIDENCE` accepts additional evidence but remains there until a new assessment is recorded.
- `BLOCKED` cannot be overridden by approval; the route or requirements must change and be reassessed.

After authorization:
`AUTHORIZED → EXECUTION_RECORDED → VERIFYING → VERIFIED | FAILED`

Execution is recorded as an external operation. A successful execution result enters VERIFYING; it is not completion. Verification must independently establish every dimension in the approved test plan. Any failed or missing dimension prevents VERIFIED.

Any nonterminal workflow may be cancelled with a recorded reason. VERIFIED and CANCELLED are terminal.

## 2. Independent roles and authority

- Requester defines purpose, scope, and required properties.
- Assessor records the compatibility plan and supporting evidence.
- Approver confirms the assessed scope and, for conditional plans, explicitly accepts conditions.
- Executor records the external execution reference and result.
- Verifier is independent of requester, approver, and executor.

The reference implementation requires distinct requester/approver, executor, and verifier identities. Organizations may impose stricter separation, multiple approvals, separation by risk class, or dual control. Identity references are opaque IDs; authentication and authorization must be enforced by the host system.

## 3. Evidence and event log

Every state change appends an immutable event reference, actor reference, and relevant evidence references. Duplicate event IDs are rejected. Evidence addition does not silently change an assessment. A new assessment must be recorded after evidence review.

The log is an in-memory immutable value in this reference implementation, not a durable database or tamper-proof audit store. A production host must persist events append-only, protect integrity, record timestamps and policy versions, and control access.

## 4. Verification dimensions

The workflow carries forward the dimensions in the approved translation plan. Verification records passed and failed dimensions separately. A dimension cannot appear in both sets, and tests outside the approved plan cannot be used to inflate the result.

A workflow reaches VERIFIED only if:
1. execution has a recorded successful result;
2. verifier is independent of requester, approver, and executor;
3. verification evidence references are present;
4. every required dimension is explicitly passed; and
5. no dimension is failed.

Physical, byte, structural, schema, semantic, and operational equivalence remain independent. No successful dimension substitutes for another. Operational checks are limited to the operations explicitly included in the plan.

## 5. Formal guardrails

1. Assessment is not authorization.
2. Authorization is not execution.
3. Execution success is not verification.
4. A blocked route cannot be approved around.
5. Additional evidence requires reassessment; it does not mutate an old plan.
6. Conditional assumptions require explicit acceptance.
7. The requester cannot be the sole approver.
8. Executor must differ from requester and approver.
9. Verifier must differ from requester, approver, and executor.
10. Verification requires evidence and complete coverage of the approved dimensions.
11. Contradictory, failed, or incomplete verification cannot produce VERIFIED.
12. Events are append-only; repeated event references are rejected.
13. This workflow does not call converters, storage APIs, or external systems.

## 6. Reference implementation and tests

- `python/translation_workflow.py`: pure state-transition and audit-event model.
- `tests/test_translation_workflow.py`: tests assessment gates, approval, conditional acceptance, execution reference, role separation, verification completeness, failure, cancellation, and event identity.

The workflow is a host-integratable reference model. It does not yet implement persistent storage, authentication, signed approvals, clocks/expiry, rollback execution, or connector orchestration.


## 7. Contradictory and inconclusive findings

Assessors may attach scoped findings to an assessment:
- SUPPORTS: evidence supports the stated property within the exact assessed scope.
- CONTRADICTS: evidence conflicts with the requested preservation claim; the workflow is forced to BLOCKED, even when the route planner says READY.
- INCONCLUSIVE: evidence does not resolve the property; an otherwise reviewable plan is downgraded to NEEDS_EVIDENCE.

Each finding must identify a property already included in the plan's required properties, match the plan's scope exactly, and cite an evidence reference. Findings outside scope or about unrequested properties are rejected rather than silently blended into the assessment. Additional evidence requires a new assessment; it does not erase the earlier contradiction or mutate the prior event.

## 8. Requirements-driven test selection

Use REQUIREMENTS-TO-TESTS.md and python/translation_requirements.py before constructing a TranslationRequest. Compile declared preservation properties and operational requirements into independent dimensions and named test operations. If any requirement remains unmapped, stop before assessment readiness and obtain an explicit reviewed mapping. Do not silently drop it or substitute a nearby property.

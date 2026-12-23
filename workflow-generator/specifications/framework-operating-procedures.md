# Framework Operating Procedures

**Status:** Proposed normative operating procedure  
**Version:** 0.1.0  
**Applies to:** Framework elements, workflow definitions, rule sets, state models/statecharts, Petri nets, event contracts, registries, and any future execution adapters.

This document defines how framework artifacts are proposed, composed, checked, reviewed, published, instantiated, operated, changed, and retired. It is deliberately separate from implementation code: a procedure describes required behavior and evidence; it does not claim that a runtime capability already exists.

Normative terms **MUST**, **MUST NOT**, **SHOULD**, and **MAY** indicate requirement strength. A domain profile may add stricter controls but must not weaken framework safety and integrity requirements without an explicit, reviewed exception.

## 1. Operating principles

1. Preserve the source artifact and its provenance. Normalization creates a linked representation; it does not replace source material.
2. Keep proposals, observations, assumptions, inferences, decisions, approvals, and verified outcomes distinguishable.
3. Give every material artifact stable identity and immutable version identity.
4. Treat references as typed links. Resolve them before approval or execution.
5. Keep definition lifecycle, registration state, authorization state, and individual run state separate.
6. Validate before approval; approve the exact digest; register the approved immutable version; authorize an environment-specific activation separately.
7. Never infer permission from technical capability, role labels, a successful test, or a prior approval for different content.
8. Treat unknown, stale, conflicting, and incomplete information explicitly. Unknown is not pass.
9. Make side effects, reversibility, idempotency, deadlines, and failure handling explicit before execution.
10. Preserve auditability, including rejected proposals and failed or blocked attempts where retention policy permits.

## 2. Procedure map and entry/exit gates

| Procedure | Entry condition | Required output | Exit gate |
|---|---|---|---|
| P-01 Intake and registration of source material | New request, artifact, or change | Source record, scope, generation/change ID | Inputs preserved and attributable |
| P-02 Model construction and composition | Source material accepted for analysis | Typed elements and relationship graph | Required elements and references identified |
| P-03 Validation and assurance | Candidate model assembled | Structured findings and coverage report | No unresolved blocking finding |
| P-04 Domain review and approval | Validation package ready | Review record and digest-bound decision | Authorized approval or explicit rejection |
| P-05 Registration and release | Exact version approved | Immutable registry record and release manifest | Integrity and compatibility checks pass |
| P-06 Instantiation and authorization | Registered version selected | Run plan and authorization envelope | Scope, actor, environment, and action permissions verified |
| P-07 Runtime operation and monitoring | Authorized instance ready | Append-only run/event trace | Terminal or controlled waiting state |
| P-08 Exception, recovery, and reconciliation | Fault, timeout, conflict, or partial outcome | Recovery decision and reconciled state | Safe continuation, compensation, escalation, or stop |
| P-09 Change, learning, and deprecation | Evidence or requested change exists | Change proposal, impact report, new version or retirement record | Review and migration obligations satisfied |

A project may combine procedural steps operationally, but must retain the required evidence and gate semantics.

## 3. P-01 — Intake and source preservation

### 3.1 Capture

Assign a unique intake ID and record:
- requester/source actor and declared authority;
- purpose, intended outcome, scope, exclusions, and affected parties;
- source identifiers, locations, versions, retrieval times, and content digests where available;
- target domain, jurisdiction, environment, and intended reuse scope;
- confidentiality, privacy, retention, and access constraints;
- requested urgency and known deadlines.

### 3.2 Preserve and classify

1. Preserve source material as received, subject to lawful retention and privacy controls.
2. Create normalized extracts as separate, source-linked artifacts.
3. Classify each statement as requirement, constraint, policy, rule, heuristic, fact/observation, assumption, hypothesis, decision, or open question.
4. Assign a certainty/evidence status and source pointer.
5. Record contradictions; do not silently select one source.
6. Record missing information and its consequence.

### 3.3 Intake gate

Block progression to approval where missing information could change authority, safety, legal obligations, privacy, irreversible effects, or material acceptance criteria. A draft may proceed with explicit unresolved items if no unsafe inference is made.

## 4. P-02 — Model construction and composition

### 4.1 Select the model

Choose the least complex paradigm that faithfully represents the problem. Use a state machine for discrete state and transitions; a statechart when hierarchy, orthogonal regions, or history semantics are needed; a Petri net when token/resource flow, concurrency, or synchronization semantics are central; a rule set for declarative rule evaluation; an event model for event identity and causality. Compose paradigms only through explicit typed interfaces.

Do not convert one paradigm into another merely for convenience. If a transformation is needed, document the source semantics, target semantics, preserved properties, lost properties, and proof/test obligations.

### 4.2 Define elements and relationships

For each element:
1. assign stable ID, kind, namespace, version, owner, and provenance;
2. state purpose and rationale;
3. define typed inputs, outputs, references, and applicable contracts;
4. declare assumptions, uncertainty, scope, and compatibility;
5. identify lifecycle and operational authorization separately.

For each relationship:
1. select a relationship type from the catalog;
2. identify source and target by stable reference;
3. define direction and cardinality where relevant;
4. record conditions or evidence for the relationship;
5. reject ambiguous or dangling references.

### 4.3 Composition checks

- No duplicate IDs within the declared identity scope.
- No unresolved or wrong-kind references.
- No undeclared dependency cycles; permitted cycles have explicit iteration and termination semantics.
- No incompatible interface or data-contract composition.
- No policy, authority, or privacy boundary bypass through an adapter.
- No component dependency resolved from an unpinned moving version at release time.
- No silent semantic downgrade when a consumer lacks a paradigm feature.

## 5. P-03 — Validation and assurance

Run validation in layers and retain each result independently.

### 5.1 Layered checks

1. **Parsing:** syntax and encoding are valid.
2. **Schema:** document conforms to the declared schema version.
3. **Identity/reference:** IDs are unique and all references resolve to the correct element kinds and versions.
4. **Structural semantics:** graph, state, hierarchy, region, arc, port, and dependency invariants hold.
5. **Policy and authority:** applicable constraints, prohibitions, permissions, and approval requirements are represented.
6. **Data and privacy:** schemas, classification, minimization, retention, and access boundaries are coherent.
7. **Operational readiness:** side effects, idempotency, retries, timeouts, cancellation, compensation, resource bounds, and observability are defined.
8. **Scenario and adversarial assurance:** normal, boundary, failure, abuse, concurrency, and recovery cases are tested.
9. **Compatibility and migration:** consumers, prior versions, stored runs, and migration paths are assessed.

### 5.2 Result semantics

Every check returns one of:
- `PASS`: requirement tested and satisfied by the available evidence;
- `FAIL`: requirement tested and violated;
- `WARNING`: non-blocking concern requiring acknowledgement or treatment;
- `UNKNOWN`: evidence or implementation is insufficient;
- `NOT_APPLICABLE`: reasoned determination that the check does not apply.

Unknown MUST NOT be coerced to pass. A check that could not run is not a pass.

### 5.3 Diagnostic contract

Each finding SHOULD include:
- stable finding ID and rule/check ID;
- severity and result;
- artifact ID, version, and digest;
- JSON pointer or equivalent source location;
- concise explanation and observed/expected values;
- evidence and provenance references;
- blocking status;
- remediation guidance;
- validator name/version and timestamp.

### 5.4 Validation gate

Blocking failures prevent approval. Unknown results affecting safety, authority, security, privacy, legal duties, irreversible effects, or critical acceptance criteria also block approval unless an authorized exception process explicitly permits a bounded, documented disposition. A warning is not automatically harmless; record its owner and treatment.

## 6. P-04 — Review and approval

1. Route the package to accountable domain owners and required specialist reviewers.
2. Provide source material, normalized requirements, model, traceability, validation findings, scenario results, assumptions, and known limitations.
3. Record reviewer identity/role, scope, decision, rationale, conditions, dissent, and timestamp.
4. Verify that the reviewer has authority for this artifact, domain, and risk level.
5. Bind approval to the exact content digest, configuration digest, target scope, and relevant schema/API versions.
6. Any content-affecting edit invalidates that approval and requires revalidation and reapproval.
7. Rejection or requested revision is retained as a record; it does not overwrite the candidate.

Approval is a governance decision. It does not register, activate, or execute the artifact.

## 7. P-05 — Registration and release

1. Verify approval and digest match.
2. Resolve and pin all dependencies to immutable versions and digests.
3. Produce a release manifest containing artifact identities, versions, digests, dependency lock, schema versions, provenance, validation report, approval reference, and compatibility declaration.
4. Register the artifact immutably.
5. Verify stored bytes against the declared digest after registration.
6. Publish release notes and known limitations.
7. Preserve prior versions and supersession links.

A registered artifact is discoverable and retrievable; it is not thereby authorized for execution.

## 8. P-06 — Instantiation and authorization

For every new run:
1. Select an exact registered definition version and dependency lock.
2. Create a unique run/instance ID; pin the definition, configuration, and policy versions.
3. Bind the requested scope, tenant, environment, work-item identity, and data snapshot.
4. Construct an authorization envelope identifying the action, parameters, actor, authority source, autonomy level, approval references, constraints, expiry, and revocation checks.
5. Re-evaluate authorization at the action boundary, not only at planning time.
6. Verify preconditions, current state/version, event freshness, idempotency key, resource limits, and required evidence.
7. Confirm that activation is explicitly enabled for this environment and scope.

If any required authorization or evidence is missing, deny or hold the action and record the reason. A human approval must be bound to the exact proposed action and parameters; changed parameters require a new decision.

## 9. P-07 — Runtime operation

### 9.1 Before each material action

- Read the current authoritative state/version.
- Deduplicate the triggering event or command.
- Check transition guards and invariants.
- Check policy, authority, approval expiry, and revocation.
- Validate inputs and data contracts.
- Confirm timeout, retry, compensation, and resource budget.
- Record the decision and intended effect before committing when the architecture requires a durable intent record.

### 9.2 Execute and commit

1. Separate decision/proposal from effect execution.
2. Use idempotency keys for retryable external effects where supported.
3. Record action intent, outcome, external reference, and observed side effects.
4. Commit state only when the defined success/consistency condition is met.
5. Where atomicity across systems is unavailable, use an explicitly modeled saga/compensation procedure; do not claim global transactionality.
6. Emit correlated events with event ID, causation ID, correlation ID, schema version, producer, and event/recording times as applicable.

### 9.3 Monitor

Monitor deadlines, queue age, retries, resource saturation, error rates, policy denials, partial completion, drift, and stale evidence. Thresholds must be domain-configured and versioned. Alerting does not itself authorize an intervention.

## 10. Paradigm-specific operating procedures

### 10.1 Rule sets

1. Load the exact rule-set and rule versions.
2. Validate scope, input contracts, rule references, and conflict strategy.
3. Evaluate hard policies/constraints before preference heuristics.
4. Build the agenda according to the declared matching and ordering semantics.
5. Apply the declared conflict-resolution and execution mode.
6. Enforce firing, depth, cycle, and time bounds.
7. Detect repeated configurations and non-termination conditions.
8. Return result, abstention, or explicit conflict; never silently use file order unless explicitly configured.
9. Preserve matched rules, bindings as permitted, rejected candidates, conflicts, and trace metadata with sensitive values appropriately redacted.

### 10.2 State machines and statecharts

1. Load the pinned model and current state snapshot.
2. Validate the event/trigger and deduplication status.
3. Determine eligible transitions using declared hierarchy, region, guard, priority, and event-propagation semantics.
4. Resolve conflicts using the model's explicit policy; do not invent transition priority.
5. Check invariants and authority before effects.
6. Apply exit, transition, and entry behavior in the declared order.
7. Commit the new configuration with concurrency/version protection.
8. Emit transition and completion events.
9. On failure, preserve the last committed configuration and follow declared compensation/recovery semantics.

For orthogonal regions, track each region's active configuration; do not flatten parallel regions into a single current-state field. History restoration must specify shallow/deep behavior.

### 10.3 Petri nets

1. Validate net variant, place/transition identities, arc direction, token types, capacities, and initial marking.
2. Compute enabled transitions under the declared variant semantics.
3. Apply the firing policy and conflict rules.
4. Enforce token conservation or other invariants only where the chosen net variant defines them.
5. Record the marking before and after each firing.
6. Bound simulation/firing and detect deadlock, livelock, or unbounded growth where supported.
7. Do not equate a simulated firing with an external-world side effect.

### 10.4 Event processing

1. Validate event schema/version, producer, identity, and required metadata.
2. Deduplicate according to the declared identity scope.
3. Apply ordering and causal checks according to the stream/partition profile.
4. Distinguish event occurrence time from ingestion/recording time.
5. Handle late, duplicate, malformed, and out-of-order events using explicit policies.
6. Preserve raw event and normalized representation according to retention/privacy rules.
7. Record consumer offsets/checkpoints only with the durability guarantees actually provided.
8. Treat exactly-once as an end-to-end property requiring evidence; do not infer it from a broker label.

## 11. P-08 — Exception, recovery, and reconciliation

Classify an exception before acting:
- transient/retryable;
- permanent/non-retryable;
- policy or authorization denial;
- malformed or untrusted input;
- concurrency/version conflict;
- timeout with unknown external outcome;
- partial completion;
- compensation failure;
- resource exhaustion;
- security/privacy incident.

For each exception:
1. freeze or quarantine unsafe work where necessary;
2. preserve the last known committed state and relevant evidence;
3. determine whether an external effect may already have occurred;
4. consult idempotency and external reconciliation records before retrying;
5. retry only when policy, budget, and idempotency conditions permit;
6. compensate only through a declared, authorized compensating action;
7. if compensation is impossible or fails, record a partial-failure state and escalate;
8. reconcile state against authoritative external systems;
9. resume only after preconditions and authorization are rechecked.

Never assume timeout means the action did not occur. Never retry a non-idempotent action blindly. Never hide a failed compensation behind a generic failed status.

## 12. P-09 — Change, learning, migration, and retirement

### 12.1 Change proposal

Capture the issue/opportunity, source evidence, affected artifacts/runs, observed impact, proposed change, rationale, uncertainty, and owner. Separate observations from causal explanations and hypotheses.

### 12.2 Impact analysis

Assess:
- direct and transitive dependents;
- API/schema and semantic compatibility;
- policy and authority changes;
- data migration and retention;
- in-flight runs and replay;
- event consumers and producers;
- operational metrics and failure modes;
- security/privacy and domain review;
- rollback or forward-recovery strategy.

### 12.3 Promotion and release

Create a new immutable version, rerun affected validation and scenarios, obtain approvals, and publish a migration/release plan. Do not mutate old versions or silently migrate active instances.

Learning from runs creates candidates, not automatic policy changes. A heuristic becomes a rule or policy only through explicit evidence, scope, review, and approval.

### 12.4 Deprecation and retirement

Deprecation declares a future support boundary and migration guidance. Retirement blocks new use under the stated policy but preserves historical records, provenance, and audit access as required. Existing runs receive an explicit continue, migrate, suspend, or terminate decision; none is inferred from deprecation alone.

## 13. Required procedural records

A conforming implementation SHOULD emit these records where applicable:

- intake/source manifest;
- requirement and uncertainty registers;
- composition/dependency manifest;
- validation report and findings;
- review and approval record;
- immutable registration/release manifest;
- activation/authorization decision;
- run/instance manifest;
- action intent and outcome;
- event/transition/firing trace;
- exception and recovery record;
- change, migration, deprecation, and retirement record.

Each record should carry stable ID, type, schema version, timestamp(s), actor/system, artifact/run references, provenance, correlation/causation references, and integrity metadata appropriate to its risk.

## 14. Procedure conformance and maturity

A procedure is not implemented merely because it is documented. Track each control as:
- `specified`: normative procedure exists;
- `schema_supported`: data contract exists;
- `implemented`: executable code enforces it;
- `tested`: tests exercise it;
- `operationally_verified`: deployment evidence demonstrates it;
- `not_applicable`: reason and approving authority recorded.

Release reviews must state the highest evidenced maturity level per capability. Do not report a specified control as implemented or a passing unit test as operational verification.

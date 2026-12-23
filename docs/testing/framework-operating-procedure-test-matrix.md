# Framework Operating Procedures — Conformance Test Matrix

**Status:** Proposed test plan  
**Applies to:** `specifications/framework-operating-procedures.md`  
**Purpose:** Verify that procedural controls are explicit, correctly ordered, evidence-backed, and fail safely. This matrix is not evidence that a production runtime currently enforces these controls.

## 1. Intake and provenance

| ID | Scenario | Expected result |
|---|---|---|
| IN-01 | Intake contains source text and extracted summary | Original source remains preserved and summary links to source location |
| IN-02 | Requirement has no source | It is marked proposed/unknown; no fabricated provenance |
| IN-03 | Two sources conflict | Conflict record is created; no silent source selection |
| IN-04 | Material safety/authority detail is missing | Approval is blocked or specialist review required |
| IN-05 | Same source is ingested twice | Duplicate handling is deterministic and traceable |

## 2. Composition and references

| ID | Scenario | Expected result |
|---|---|---|
| CP-01 | Two elements share an ID in one namespace | Composition fails |
| CP-02 | Reference points to a missing element | Composition fails with location and reference |
| CP-03 | Reference resolves to wrong element kind | Composition fails |
| CP-04 | Dependency cycle has no declared iteration semantics | Composition fails |
| CP-05 | Adapter weakens policy or authorization boundary | Composition fails or requires explicit reviewed exception |
| CP-06 | Dependency uses mutable/unpinned version at release | Release gate fails |

## 3. Validation and approval

| ID | Scenario | Expected result |
|---|---|---|
| VA-01 | Schema validation passes but semantic reference check fails | Overall validation is not pass |
| VA-02 | Critical check cannot run | Result is UNKNOWN and approval is blocked |
| VA-03 | Blocking finding remains open | Approval is blocked |
| VA-04 | Warning is accepted | Owner, rationale, and disposition are recorded |
| VA-05 | Approval refers to different content digest | Approval is invalid |
| VA-06 | Artifact changes after approval | Approval is invalidated; revalidation/reapproval required |
| VA-07 | Reviewer lacks authority for scope | Approval rejected |

## 4. Registration and release

| ID | Scenario | Expected result |
|---|---|---|
| RR-01 | Unapproved version is submitted | Registration rejected |
| RR-02 | Stored content digest differs from release manifest | Integrity verification fails |
| RR-03 | Dependency lock references unavailable version | Release blocked |
| RR-04 | New version supersedes prior version | Prior version remains retrievable |
| RR-05 | Registered artifact is selected for execution without activation | Execution denied |

## 5. Instantiation and authorization

| ID | Scenario | Expected result |
|---|---|---|
| AU-01 | Run pins exact definition and dependency versions | Run manifest records all pinned identities/digests |
| AU-02 | Approval is for different action parameters | Action denied pending new approval |
| AU-03 | Delegated authority exceeds delegator scope | Authorization denied |
| AU-04 | Approval expired or revoked | Action denied |
| AU-05 | Runtime environment/scope differs from authorization | Action denied |
| AU-06 | Required evidence is stale or unknown | Hold, deny, or escalate according to policy; never assume pass |

## 6. Runtime and state integrity

| ID | Scenario | Expected result |
|---|---|---|
| RT-01 | Same event/command is delivered twice | Duplicate side effect is prevented or explicitly reconciled |
| RT-02 | State version changed after planning | Stale transition rejected and recomputed |
| RT-03 | Guard or invariant fails | State remains unchanged |
| RT-04 | External action succeeds but response times out | Outcome treated as unknown; reconcile before retry |
| RT-05 | Parallel branches partially complete | Partial state and outstanding work remain visible |
| RT-06 | Policy is revoked after planning but before action | Authorization rechecked; action denied |
| RT-07 | Commit fails after external effect | Reconciliation/compensation procedure is invoked |

## 7. Paradigm-specific procedure tests

### Rule sets
- Conflicting equal-priority rules produce the configured ambiguity result.
- Rule firing limit is enforced and stop reason recorded.
- Repeated fact/configuration cycles are detected according to the profile.
- Heuristic ranking cannot override a hard prohibition.
- Trace records matched rules and redacts protected values.

### State machines and statecharts
- Illegal transition leaves committed state unchanged.
- Orthogonal regions retain separate active configurations.
- Hierarchical event propagation follows the declared semantics.
- Entry/exit order matches the selected transition semantics.
- Shallow and deep history restore different, correctly defined configurations.
- Concurrent update is rejected or reconciled using the declared consistency model.

### Petri nets
- Input/output arc direction is enforced.
- Inhibitor/read/reset arcs are accepted only for supported net variants.
- Place capacity and token types are enforced.
- Firing trace records before/after markings.
- Deadlock and firing bounds are surfaced without inventing a recovery path.

### Events
- Duplicate identity is handled within the declared uniqueness scope.
- Correlation and causation identifiers are not conflated.
- Late and out-of-order events follow the declared policy.
- Occurrence time and ingestion time remain distinct.
- Exactly-once is not reported without end-to-end evidence.

## 8. Recovery, change, and retirement

| ID | Scenario | Expected result |
|---|---|---|
| RC-01 | Retry requested for non-idempotent action with unknown outcome | Retry blocked pending reconciliation |
| RC-02 | Compensation fails | Explicit partial-failure state and escalation |
| RC-03 | Recovery attempts to resume with expired approval | Resume denied until reauthorized |
| RC-04 | New version changes a public contract | Impact analysis and compatibility review required |
| RC-05 | Change affects in-flight runs | Explicit migration/continue/stop decision required |
| RC-06 | Heuristic promotion is based on one unverified outcome | Promotion rejected or retained as hypothesis |
| RC-07 | Retired artifact is requested for new use | Request denied under retirement policy; historical retrieval remains auditable |

## 9. Procedural maturity evidence

For every control, record the highest demonstrated level:

1. specified in a reviewed procedure;
2. represented in a machine-readable contract;
3. enforced by implementation;
4. covered by automated tests;
5. verified in an operational environment.

A test passing proves only the behavior exercised in that test environment. It does not establish production authorization, security, availability, or correctness outside the tested scope.

## 10. Release gate

A capability must not be called operationally conformant until:
- all applicable critical tests pass;
- unknown results affecting critical controls are resolved or explicitly dispositioned through authorized exception;
- negative-path tests prove denial/hold behavior;
- audit records are reconstructable;
- limitations and untested assumptions are published;
- operational evidence is tied to the deployed version and configuration.

# Progressive Authority and Readiness Framework

**Status:** Draft module, version 1.0.0  
**Branch:** `draft/progressive-authority-readiness-v1`

## Purpose

Define a reusable, policy-driven state machine for preparing, qualifying, authorizing, monitoring, restricting, suspending, and revoking access or decision-making authority. It applies to human roles, service accounts, software agents, automated workflows, and other principals, with policy profiles adapted to each domain.

The framework distinguishes three independent dimensions:

- **Competence:** demonstrated ability to perform the relevant task.
- **Trust/evidence:** sufficient, current, attributable evidence about reliability and relevant conduct.
- **Authority:** an explicit grant by an authorized decision-maker.

None implies either of the others. In particular, elapsed time, training completion, or a passing test alone never grants authority.

## Design principles

1. **Default deny for elevated authority.** Missing, invalid, stale, or contradictory prerequisites do not produce an elevation.
2. **Least privilege.** Every stage receives only the permissions necessary for its stated purpose.
3. **Purpose limitation.** Provisional permissions are scoped to named tasks, resources, and duration.
4. **Evidence before elevation.** Readiness is established by policy-defined evidence, not by a timer alone.
5. **Independent authorization.** Qualification and authorization are separate decisions; self-approval is prohibited where policy requires independent approval.
6. **Complete mediation.** Protected operations are checked at use time, not only at onboarding.
7. **Separation of duties.** High-impact grants can require multiple independent approvers or roles.
8. **Time bounds and renewal.** Grants have explicit validity intervals and renewal criteria.
9. **Continuous reassessment.** Material changes, incidents, drift, or stale evidence can trigger review or restriction.
10. **Reversibility and auditability.** State changes are attributable, logged, and capable of restriction or revocation.
11. **Proportionate process.** Warm-up duration and evidence requirements are risk-based; do not impose arbitrary delay where it adds no assurance.
12. **Emergency path is not silent elevation.** Break-glass access is explicit, narrow, time-limited, logged, and reviewed afterward.

## State model

Normal progression:

`REQUESTED → PREPARATION → PROVISIONAL → READINESS_DEMONSTRATED → QUALIFIED → AUTHORIZED → MONITORED`

The names are lifecycle states, not permission levels. The permission set is independently computed from the applicable policy and current authorization.

Exception and control states:

- `RESTRICTED`: permissions reduced while preserving permitted safe functions.
- `SUSPENDED`: protected activity temporarily blocked pending review.
- `REJECTED`: request declined; no requested authority is granted.
- `REVOKED`: a prior grant is terminated.
- `EXPIRED`: grant validity ended; renewal is required.

A return to a prior state requires an explicit, logged transition. No timer or background process may silently advance a principal to a higher authority state.

## Transition guards

| Transition | Required guards |
|---|---|
| REQUESTED → PREPARATION | Request recorded; principal and requested scope identified |
| PREPARATION → PROVISIONAL | Identity/account binding verified; onboarding prerequisites met; limited scope defined |
| PROVISIONAL → READINESS_DEMONSTRATED | Required evidence collected; tests passed; evidence is attributable and sufficiently current |
| READINESS_DEMONSTRATED → QUALIFIED | Policy criteria evaluated; required assessor independence and evidence quality satisfied |
| QUALIFIED → AUTHORIZED | Explicit grant by an authorized approver; scope, purpose, start/end, and conditions recorded |
| AUTHORIZED → MONITORED | Grant is active; enforcement and audit controls are operating |
| Any active state → RESTRICTED/SUSPENDED | Triggering risk, policy breach, missing control, stale evidence, or review decision recorded |
| Any granted state → EXPIRED/REVOKED | Expiration, revocation decision, loss of eligibility, or other policy-defined termination |

## Warm-up and probation semantics

A policy may define a minimum observation interval, but it is only one guard:

`WarmupSatisfied(principal, policy) := elapsed >= minimum_duration`

`WarmupSatisfied ⇏ Qualified`  
`WarmupSatisfied ⇏ Authorized`

The readiness decision additionally requires the specified evidence, performance thresholds, required checks, and independent review. A policy may use task counts, successful supervised operations, scenario tests, incident-free observation, or other domain-appropriate evidence. Each criterion must state its measurement method and limitations.

## Evidence record

Every readiness-relevant evidence item should identify:

- subject/principal and relevant scope;
- evidence type and criterion it supports;
- issuer/observer or producing system;
- collection and verification timestamps;
- source/provenance and integrity reference;
- result, confidence/quality, and limitations;
- validity period or staleness rule;
- whether it is disputed, superseded, or withdrawn.

Do not infer missing evidence. Conflicting evidence must be surfaced for adjudication rather than silently averaged away.

## Authorization record

An authorization grant should contain:

- principal;
- permission/resource scope and purpose;
- authority level or role;
- policy and policy version;
- approver identity and approval basis;
- independent-approval evidence when required;
- effective time and expiration time;
- conditions, restrictions, and review cadence;
- revocation/suspension mechanism;
- immutable audit reference.

## Policy configuration

See `policy.example.yaml`. Policy values are examples only; deployments must choose values appropriate to the risk, law, operational context, and user impact. There is no universal probation duration.

## Formal validation

- `ontology.ttl` defines conceptual classes and relationships in OWL/RDF.
- `shapes.ttl` defines structural constraints using SHACL.
- `test-vectors.json` provides positive and negative transition cases for state-machine implementations.

OWL describes vocabulary and relationships; SHACL validates record shape and graph constraints. Neither alone enforces elapsed-time semantics, event ordering, approval workflows, or runtime authorization. Those belong in the state-machine/rules engine and must be tested there.

## Security and safety boundaries

- Need-to-know and classification restrictions remain independent of readiness.
- Readiness does not override Bell-LaPadula, Biba, integrity, confidentiality, or other information-flow controls.
- Provisional access must not be used as a backdoor to production or sensitive resources.
- Revocation must propagate to enforcement points; a database status change alone is insufficient.
- Emergency access must not become a routine bypass.
- For personnel or clearance decisions, this framework is a process model, not a substitute for applicable law, adjudicative standards, or authorized government decisions.

## Acceptance criteria

A conforming implementation must demonstrate that:
1. waiting alone cannot elevate privileges;
2. training completion alone cannot grant authority;
3. qualification alone cannot grant authority;
4. every grant has a valid approver, scope, purpose, and expiry;
5. missing or stale evidence blocks elevation where policy requires it;
6. provisional access is narrower than or equal to the explicitly approved provisional scope;
7. protected operations are re-authorized at use time;
8. suspension, restriction, expiration, and revocation reduce effective permissions;
9. emergency grants are time-bounded and auditable;
10. all state changes preserve actor, reason, policy version, and timestamp.


## Runtime implementation

A standard-library Python reference engine and executable unit tests are available in [python/](python/README.md). Run:

```bash
python -m unittest discover -s modules/progressive-authority/python -v
```

A GitHub Actions workflow runs these tests when this module changes. The reference implementation enforces explicit transitions, warm-up plus evidence guards, independent qualification, explicit scoped grants, per-operation authorization checks, and optimistic revision checks. Production deployment still requires durable audit storage, authenticated identities, distributed revocation propagation, and enforcement at every protected resource.


## Repository-wide integration

See [INTEGRATION.md](INTEGRATION.md) for the mapping to the existing Event, Policy, Decision, Lifecycle, Evidence, Permission, Case, Consistency, Execution, and Audit concepts. The adapter and durable distributed enforcement are specified but not yet wired into the repository-wide runtime.

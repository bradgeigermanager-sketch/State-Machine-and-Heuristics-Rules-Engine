# Integration with the existing state-machine and policy engine

This module is an authorization lifecycle domain module. It is not a replacement for the repository's generalized Event, Policy, Decision, Entity, Case, Lifecycle, Consistency, and Execution concepts.

## Architectural mapping

| Existing engine concept | Progressive-authority responsibility |
|---|---|
| Event | Request, identity verification, training completion, evidence submission, assessment, approval, review, incident, expiry, revocation |
| Entity / principal | Human, service account, software agent, or workflow requesting authority |
| Policy | Readiness criteria, warm-up interval, provisional permission allowlist, approval requirements, grant duration, reassessment triggers |
| Decision | Allow transition, deny transition with reason code, or require review |
| Lifecycle / state engine | Owns the explicit authority lifecycle and validates every transition |
| Evidence | Attributable records supporting a qualification criterion |
| Permission / grant | Explicit scoped authorization with purpose and expiry |
| Case / review | Handles disputed evidence, exceptions, appeals, and adjudication |
| Audit log | Records requests, evidence decisions, state transitions, grants, operation checks, suspension, and revocation |
| Consistency layer | Prevents concurrent/stale updates from overwriting newer authority decisions |
| Execution layer | Enforces the decision at the resource that performs the protected operation |

## Event contract

Use the repository's common event envelope. The following event types are suggested; implementations may add domain-specific fields without changing the core semantics.

- `authority.requested`
- `authority.identity_verified`
- `authority.preparation_started`
- `authority.provisional_activated`
- `authority.evidence_submitted`
- `authority.readiness_assessed`
- `authority.qualified`
- `authority.grant_requested`
- `authority.granted`
- `authority.operation_authorized`
- `authority.review_triggered`
- `authority.restricted`
- `authority.suspended`
- `authority.expired`
- `authority.revoked`
- `authority.emergency_grant_requested`
- `authority.emergency_grant_reviewed`

Each event should carry a unique event ID, subject/principal reference, actor reference, timestamp, source, policy ID/version, correlation ID, and an immutable provenance reference. Grant and evidence payloads must be validated before state mutation.

## Decision vocabulary

Map runtime decisions to the repository's existing policy verdict vocabulary without collapsing distinctions:

- `ALLOW`: requested transition or protected operation satisfies every guard.
- `HOLD`: waiting for required evidence, assessment, or independent review.
- `DENY`: a mandatory guard fails, authority is absent, or a transition is prohibited.
- `ESCALATE`: disputed/conflicting evidence, policy gap, or exceptional risk requires an authorized reviewer.

A missing policy is a policy gap, not implicit permission. Non-overridable prohibitions remain hard blocks; an approval grant must not override them.

## Required ordering

1. Authenticate the actor and establish the principal/resource identity.
2. Load the current principal state, policy version, evidence, and active grants.
3. Evaluate policy and transition guards.
4. Commit the state/grant mutation and audit event atomically.
5. Propagate grant/revocation changes to enforcement points.
6. Recheck authorization at the destination for every protected operation.

If atomic persistence is unavailable, use an outbox or equivalent durable event pattern. Do not report a grant as active before both the authoritative record and enforcement path can honor it.

## Concurrency and replay

- Require an expected record revision or equivalent compare-and-swap condition.
- Make event processing idempotent using event IDs.
- Reject stale revisions; do not resolve conflicting grants by last-write-wins.
- Serialize conflicting grants/revocations for the same principal and scope.
- Preserve prior decisions and grants in the audit history; supersede rather than silently overwrite.

The reference Python engine implements an in-memory revision check. A production adapter must provide transactional compare-and-swap and durable idempotency.

## Integration boundaries

- Authentication establishes identity; it does not establish authorization.
- Competence and trust evidence are separate from the grant itself.
- Need-to-know, classification, data-protection, safety, and non-overridable prohibitions are additional policy gates.
- A readiness module must never widen an existing permission set by implication.
- Human personnel decisions, legal clearances, and regulated approvals remain subject to their governing authorities and procedures.
- Emergency/break-glass access requires a separately implemented and reviewed path; it must not be inferred from ordinary qualification.

## Implementation status

| Capability | Status |
|---|---|
| Domain specification and lifecycle | Drafted |
| OWL vocabulary and SHACL record validation | Drafted |
| Python reference transition engine | Implemented on this branch |
| Standard-library unit tests | Added; awaiting CI result |
| GitHub Actions test workflow | Added; awaiting CI result |
| Adapter to repository-wide event/policy interfaces | Design specified; not yet wired |
| Durable audit/event store and distributed enforcement | Deployment integration required |
| Emergency grant runtime | Not implemented; specification only |

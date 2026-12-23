# Lifecycle and Governance Model

**Status:** Proposed canonical model  
**Version:** 0.1.0

## Separate lifecycle dimensions

Do not represent every lifecycle concept as one overloaded status field. At minimum, distinguish:

- **Artifact maturity:** proposed, draft, review, approved, rejected.
- **Catalog status:** unregistered, registered, deprecated, retired.
- **Operational authorization:** not_authorized, authorized, suspended, revoked.
- **Instance/run status:** pending, ready, running, waiting, succeeded, failed, cancelled, compensated, abandoned.

An artifact can be approved but not registered; registered but not authorized; authorized but not currently running. A run's status must never be inferred from the artifact's lifecycle status.

## Governance transitions

Typical artifact progression:

`proposed → draft → review → approved → registered → deprecated → retired`

Possible branches:
- `review → draft` when revision is requested.
- `review → rejected` when not accepted.
- `proposed/draft → withdrawn` when abandoned.
- `registered → active` only through a separate authorization decision and environment-specific activation process.
- `deprecated → registered` may be allowed only through an explicit reinstatement record and policy.

The progression is not universally linear. Each transition must declare its preconditions, actor/authority requirements, evidence, timestamp, and resulting immutable event.

## Required governance record

A lifecycle event should capture:
- event ID and event type;
- artifact ID, exact version, and content digest;
- prior and resulting status;
- actor and acting role;
- authority/approval reference;
- timestamp;
- rationale and evidence references;
- scope/environment, when applicable;
- correlation/change-request ID.

## Non-equivalences

- Validation is a technical assessment, not approval.
- Approval is a governance decision, not registration.
- Registration is cataloging, not activation.
- Activation is authorization for a declared scope, not execution.
- Execution creates an instance/run; it does not modify the immutable definition.
- Deprecation does not erase history or automatically terminate existing instances.
- Retirement ends supported use but preserves audit and provenance records.

## State transition controls

Each lifecycle transition should be modeled as a typed transition with:
- allowed source states;
- target state;
- guard/preconditions;
- required authority;
- required evidence;
- side-effect profile;
- notification/recording obligations;
- failure and rollback/compensation semantics.

Never allow a status string update to bypass these transition controls.

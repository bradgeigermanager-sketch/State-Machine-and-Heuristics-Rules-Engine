# Universal workflow and registry model

## 1. Scope and architecture

This module standardizes the infrastructure shared by workflow systems without forcing every domain into one universal business process.

```text
Domain modules
  ├─ research / retrieval / source evaluation
  ├─ fact-checking / claims / evidence assessment
  ├─ scientific and mathematical method / validation
  ├─ location and spatial comparison
  ├─ storage translation / migration
  ├─ onboarding / access / authority
  └─ future domain workflows
          │
          ▼
Domain adapter contract
  ├─ domain definition + version
  ├─ domain requirements and test plans
  ├─ domain-specific state meanings
  └─ domain-specific execution and verification
          │
          ▼
Universal workflow foundation
  ├─ definition registry
  ├─ instance registry
  ├─ transition evaluator
  ├─ evidence registry
  ├─ authorization registry
  ├─ append-only event ledger
  └─ integrity verification
```

The universal layer governs record structure and reusable safeguards. It does not decide the substantive truth of domain claims or replace domain expertise.

## 2. Registry entities

| Entity | Purpose | Identity/version rule |
|---|---|---|
| Workflow definition | Declares states, transitions, roles, and evidence requirements | Stable definition ID; immutable version |
| Workflow instance | One application of a definition to a particular scope | Stable instance ID; binds to one definition version |
| Transition rule | Defines one allowed state edge and its gates | Versioned as part of its definition |
| Requirement | States what must be established or performed | Stable domain requirement ID |
| Evidence record | Records an observation or source-backed finding | Immutable evidence ID; exact workflow, requirement, and scope |
| Authorization | Records explicit permission for a defined action and scope | Unique reference; issuer, recipient, policy, expiry |
| Event | Records a fact about a workflow's history | Unique event ID; append-only sequence and hash chain |
| Policy version | Captures the rules used to evaluate a transition | Immutable version reference |

Definition changes create a new version. Existing instances retain their original definition and policy versions unless a governed migration creates a new binding event. Never silently reinterpret old events using a newer definition.

## 3. Domain-neutral lifecycle

A common lifecycle can be expressed as:

1. **Define** — register a versioned workflow definition.
2. **Instantiate** — create a workflow instance with a declared scope and requester.
3. **Gather** — register evidence and observations with provenance.
4. **Assess** — evaluate requirements, uncertainty, contradictions, and applicable rules.
5. **Review** — obtain independent review when required.
6. **Authorize** — record explicit scoped authority, where required.
7. **Execute** — invoke a domain executor only after its own execution gate passes.
8. **Verify** — independently test the result against requirements.
9. **Close / fail / cancel / supersede** — record the outcome without erasing history.

Not every workflow needs every stage. A read-only classification may not need execution authorization. A high-impact change may require multiple approvals, cooling-off periods, staged access, or independent verification. These are definition-level policies, not hard-coded universal assumptions.

## 4. Evidence semantics

The registry deliberately distinguishes these dispositions:

- `SUPPORTS`: evidence supports a specified requirement within the declared scope.
- `CONTRADICTS`: evidence conflicts with the requirement; a transition relying on that requirement is blocked.
- `INCONCLUSIVE`: evidence does not resolve the requirement.
- `NOT_APPLICABLE`: an explicit determination that the requirement does not apply; only accepted when the rule expressly permits it and the reason is recorded.
- `NOT_PERFORMED`: a required check/action was not performed. This is not a pass or a negative finding.
- `UNAVAILABLE`: evidence could not be accessed or obtained. This is not evidence of absence.
- `MISSING`: no evidence record was supplied for the requirement.
- `UNKNOWN`: the status or interpretation has not been established.

An absence of a record is not equivalent to a failed test, a passed test, or proof that an activity did not occur. An unavailable source is not proof that its contents do not exist. Not-applicable is not interchangeable with not-performed.

Every evidence record carries source reference, scope, observation time, capture time, limitations, access classification, and an optional integrity digest. The registry records claims about evidence; it does not independently validate the source.

## 5. Transition gate semantics

A transition rule may specify:
- required actor roles;
- role/identity separation constraints;
- evidence requirements and accepted dispositions;
- whether authorization is required;
- permitted authorization scope and expiry;
- required policy version;
- whether a human review or explicit acceptance is needed.

Gate outcomes:

| Outcome | Meaning |
|---|---|
| `ALLOW` | Declared gates passed; the transition may be recorded |
| `NEEDS_EVIDENCE` | Required evidence is missing, unavailable, inconclusive, unknown, or not performed |
| `BLOCKED` | Contradiction, role violation, invalid authorization, scope mismatch, or prohibited edge |
| `REVIEW_REQUIRED` | A policy requires an additional human or independent review |

These outcomes are not probability estimates. A transition evaluator must report reasons and the exact requirements affected.

## 6. Authorization and role separation

Authorization is an explicit, scoped record. It is not inferred from access, silence, prior participation, role titles, or an earlier unrelated approval.

At minimum, an authorization record identifies:
- authorization reference;
- workflow instance and exact scope;
- action/transition authorized;
- issuer and intended executor/recipient;
- issue and expiry timestamps;
- policy version;
- approval evidence references;
- revocation/supersession status, represented by later events.

Authorization revocation is recorded as a separate append-only record and event; the original authorization is never overwritten. Revoked, expired, wrong-scope, wrong-recipient, or not-yet-issued authorizations cannot satisfy a transition gate. A host must authenticate actors and enforce authorization at the actual execution boundary. The registry's identity strings are references, not proof of identity.

Role separation is configurable. Common patterns include requester ≠ approver, executor ≠ approver, verifier ≠ executor, and assessor ≠ final approver. The policy must state which constraints apply; the engine must not assume one separation pattern fits every task.

## 7. Event ledger and integrity

Events contain:
- event ID and per-instance sequence;
- event type and timestamp supplied by the trusted host;
- workflow instance, definition ID/version, and policy version;
- actor reference and role references;
- state before/after;
- correlation and causation references;
- evidence and authorization references;
- canonical payload and previous-event hash;
- current event hash.

The registry also supports generic domain events that append observations, review notes, and decisions without changing workflow state. Authorization revocation is separately recorded and never overwrites the original grant. The SQLite reference implementation uses transactions, uniqueness constraints, immutable-table triggers, and a SHA-256 previous-hash chain. This provides tamper-evidence only when the chain is later checked against a trusted checkpoint. An administrator able to rewrite the entire database can recompute the chain. Production systems should add protected backups, external checkpoints, authenticated identities, signed approvals, key management, and append-only/WORM storage where appropriate.

## 8. Universal integration contract

A domain adapter should:
1. define its states and transition rules without modifying the shared registry;
2. map domain requirements to stable requirement IDs;
3. attach evidence with exact scope and provenance;
4. translate domain-specific test results into evidence dispositions without discarding their detail;
5. request a transition with actor, roles, timestamp, and authorization reference;
6. execute only after the host's authorization gate succeeds;
7. record execution as a distinct event;
8. attach independent verification evidence before closing the workflow.

Adapters must not:
- treat search rank, model output, or repetition as independent corroboration by itself;
- treat unknown or missing as false, safe, permitted, or not applicable;
- silently replace source information or revise an earlier evidence record;
- convert inconclusive findings into support;
- treat assessment as authorization or execution as verification;
- erase contradictory evidence after a later finding supports a different conclusion.

## 9. Extensibility and future compatibility

The common registry intentionally avoids prescribing domain-specific state names. Definitions can model multi-stage onboarding, warm-up/cooling-off periods, access grants, reviews, appeals, scientific replication, mathematical proof checks, location comparisons, data migrations, or research workflows.

Future extensions should be additive and versioned:
- nested/sub-workflows and dependency graphs;
- timers, deadlines, and expiry evaluators using trusted clocks;
- multi-party and quorum approvals;
- event subscriptions and workflow orchestration;
- JSON Schema validation and schema migration;
- signed evidence manifests and external transparency checkpoints;
- policy simulation and dry-run transition evaluation;
- human-readable and machine-readable workflow catalogs.

Do not add these as implied capabilities until implemented and tested.

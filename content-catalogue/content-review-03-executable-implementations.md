# Content Review 03 — Executable Implementations and Cross-Branch Architecture

**Review date:** 2026-12-27  
**Main baseline:** `de5c5fba3c02eec8c2b41890390f743d9d88c0ed`  
**PR #1 head:** `1052b4c477bc1d0cc5c08701cd61edad9e838591`  
**PR #2 head:** `c9281555f8ad51b0d2525347e937514ee7e25b0b`  
**Status:** Static source and CI-configuration review. No claim of production deployment or independent local execution.

## 1. Executive conclusion

The repository contains two distinct executable implementations:

- **PR #1 — Executable State-Machine Core:** a narrow case/decision workflow lifecycle with a fixed state model, role-gated transitions, review constraints, append-only events, replay, and an in-memory event-store MVP.
- **PR #2 — Universal State-Machine Foundation (USMS):** a configurable, domain-neutral state-machine specification and reference runtime with schemas, examples, compound/parallel states, three-valued guards, deterministic/priority/branching selection, staged actions, invariants, journals, and a PostgreSQL persistence adapter.

These are not duplicate implementations. PR #1 expresses an application-level case workflow; PR #2 provides a more general execution model. They should remain separate until a domain profile or adapter demonstrates that PR #1 behavior can be represented faithfully on USMS.

The six Python files on `main` are separate utilities/experiments (keyword classification, multidimensional navigation/tracking, and URL crawling). They are not the runtime implementation of either PR.

## 2. Verified CI evidence

### PR #1

- Workflow: `.github/workflows/ci.yml`.
- Installs the package and test dependencies, then runs `pytest`.
- GitHub Actions check runs on the inspected PR head reported success.
- This supports the label **CI-tested at the inspected commit**, not production-ready.

### PR #2

- Workflow: `.github/workflows/usms-schema-validation.yml`.
- Runs JSON Schema and semantic-reference validation.
- Runs the USMS runtime pytest suite.
- Starts PostgreSQL 16, applies the SQL migration, runs SQL smoke tests, and runs the PostgreSQL adapter integration tests.
- GitHub Actions check runs on the inspected PR head reported success.
- This supports **CI-tested, including PostgreSQL integration coverage at the inspected commit**, not production deployment or distributed-systems certification.

The checks were successful when inspected. Future changes can invalidate that evidence; always inspect checks for the current PR head before accepting a later revision.

## 3. PR #1 — specialized case/decision lifecycle

### Implemented design

Key files:
- `src/decision_engine/models.py`
- `src/decision_engine/transitions.py`
- `src/decision_engine/engine.py`
- `src/decision_engine/event_store.py`
- `schemas/case.schema.json`
- `schemas/case-event.schema.json`
- `schemas/transition-rule.schema.json`
- `tests/test_state_machine.py`
- `docs/implementation/EXECUTABLE_CORE_MVP.md`

The model separates lifecycle state from substantive decision outcome. The transition registry is declarative and rejects duplicate source/event pairs and duplicate rule IDs. The pure evaluator checks case identity, expected aggregate version, permitted transition, required roles, review checks, reviewer identities, and block/resume conditions.

The in-memory event store adds sequence numbers, event timestamps, idempotency handling, correction-target checks, and replay.

### Strengths

1. Lifecycle and outcome are separate dimensions.
2. The pure transition evaluator does not mutate the supplied case.
3. Stale aggregate versions are rejected.
4. Approval/rejection require a reviewer role, completed checks, two distinct reviewers, and the acting reviewer to be included.
5. Block/resume preserves the prior state and requires a resolved-block condition.
6. Corrections append a new event rather than rewriting an earlier event.
7. Event history is replayable in the MVP store.
8. The MVP documentation explicitly states that authentication and durable transactional persistence are not provided by the in-memory implementation.

### Review finding: replay semantics for RESUME need strengthening

The append path checks `blocking_condition_resolved` in the supplied transition context. However, the persisted event payload does not appear to record that trusted resolution evidence/context for RESUME. During replay, the event store reconstructs a RESUME context with `blocking_condition_resolved=True` unconditionally.

That means replay can reconstruct the accepted state transition, but it cannot independently verify the original basis for the assertion that the blocking condition had been resolved.

**Recommended correction before treating replay as an audit-grade reconstruction:** persist a structured resolution record on the RESUME event, including the resolved blocker identifier, evidence/reference IDs, resolver identity, timestamp, and applicable policy/rule version. Replay should validate the persisted resolution record rather than inventing a true context value. Do not accept a client-supplied boolean as proof; the application authorization/evidence adapter must attest to it.

### Other PR #1 boundaries

- The event store is explicitly process-local and non-durable.
- Trusted authorization context is supplied by an external adapter; the engine itself is not an authentication provider.
- The replay model should be tested against tampered, incomplete, and malformed event histories.
- The correction operation should preserve the correction reason and source/evidence references in a structured, queryable form.
- The in-memory lock does not provide multi-process or distributed concurrency guarantees.

## 4. PR #2 — domain-neutral USMS foundation

### Implemented design

Key files:
- `shared-state-machine/specification/*`
- `shared-state-machine/schemas/*`
- `shared-state-machine/runtime/usms/engine.py`
- `shared-state-machine/runtime/usms/models.py`
- `shared-state-machine/runtime/usms/journal.py`
- `shared-state-machine/runtime/usms/postgres.py`
- `shared-state-machine/runtime/tests/test_engine.py`
- `shared-state-machine/runtime/tests/test_postgres_adapter.py`
- `shared-state-machine/conformance/test-vectors.json`
- `shared-state-machine/validation/validate_usms.py`

The runtime is deliberately bounded. It implements event-triggered transitions, bounded eventless completion, nested compound states, parallel regions, deterministic/priority selection, three-valued guards, branch proposals, staged actions, pre-commit invariants, and append-only journaling.

The PostgreSQL adapter uses per-instance row locking, event-inbox deduplication, transactionally persisted instance snapshots and execution evidence, and immutable machine-definition digests.

### Strengths

1. Clear separation of eligibility, selection, staging and commit.
2. Unknown guards are not silently treated as true.
3. Deterministic conflicts and priority ties are explicit errors.
4. Branch proposals preserve alternatives without executing branch actions.
5. Actions operate against staged context; failed actions/invariants prevent the macrostep from committing.
6. Compound and parallel configurations are modeled explicitly.
7. Joint parallel-region transitions are constrained by compatible state deltas and context writes.
8. Runtime limitations are documented rather than silently approximated.
9. The CI workflow exercises schemas, runtime behavior, SQL smoke tests and adapter integration.

### Important limitations retained by design

The runtime documentation explicitly excludes history states, cross-region synchronization exits, external/irreversible/human action categories, saga compensation, automated crash recovery, outbox replay, and distributed deployment guarantees.

The PostgreSQL adapter is a meaningful persistence step, but it does not itself make arbitrary external effects transactional. An email, payment, physical operation, or third-party API call cannot be rolled back merely because the database transaction rolls back.

### Review questions

1. Confirm event identity and idempotency semantics are consistent between the in-memory engine and PostgreSQL adapter.
2. Confirm that all rejected/failed/deferred outcomes have sufficient durable evidence for audit and retry.
3. Verify that a duplicate event cannot be marked seen in memory and then lost from durable persistence in a way that prevents safe retry. Inspect the adapter's restoration behavior after rollback.
4. Define how machine-definition upgrades and instance migrations are authorized, rehearsed, and rolled back.
5. Ensure branch hypotheses have lifecycle/expiry/selection semantics before being used in consequential applications.
6. Keep external side effects behind an outbox/saga boundary with idempotent handlers and reconciliation.
7. Expand conformance vectors so they are executable, not merely descriptive JSON examples; ensure each vector maps to one or more runtime tests.

## 5. Relationship between PR #1 and PR #2

| Concern | PR #1 | PR #2 | Proposed relationship |
|---|---|---|---|
| State model | Fixed CaseState enum | Machine-defined state graph | PR #1 case lifecycle becomes a domain profile/example |
| Decision outcome | Separate DecisionOutcome | Application context/result contract | Preserve as domain data, not a generic state |
| Transition rules | Fixed declarative registry | Generic transitions, guards and selection | Compile/map lifecycle rules into USMS transitions only after semantic parity tests |
| Role/reviewer controls | Trusted TransitionContext | Registered guards/actions and application adapters | Add a decision-review profile; authorization remains external |
| Event history | CaseEvent and event-store replay | Event and execution journal | Define one event/provenance mapping; do not discard specialized audit fields |
| Idempotency | Command idempotency key | Event ID and PostgreSQL inbox dedupe | Specify both identities and their relationship |
| Persistence | In-memory MVP | PostgreSQL adapter | Prefer a durable adapter contract for PR #1; preserve its existing MVP |
| Corrections | Correction events | General events/context | Define correction as a domain event with immutable target and evidence |

### Proposed integration architecture

- USMS owns generic state configuration, transition selection, guard evaluation, action staging, invariants and execution semantics.
- The Decision/Case profile owns case states, decision outcomes, reviewer requirements, blocking reasons, corrections and domain evidence.
- An application adapter maps trusted identities, roles, policy versions and evidence attestations into the profile's guard/action inputs.
- A persistence adapter stores the domain aggregate and USMS execution journal atomically or through an explicitly reconciled transaction boundary.
- Conformance tests compare the profile behavior with the existing PR #1 lifecycle test cases.

Do not merge the two engines by copying code or renaming classes. Establish behavioral equivalence through profile tests first.

## 6. Existing main-branch utilities

The following main-branch Python files are currently separate from the two state-machine implementations:

| File | Actual role | Suggested disposition |
|---|---|---|
| `classifier.py` | Weighted keyword/phrase classification | Keep as a small classifier utility; add confidence calibration and ambiguity handling before consequential use |
| `nd_nav.py` | Multidimensional metric/whitening and navigation/pursuit examples | Research/algorithm module; document assumptions and numerical tests |
| `nd_nav_examples.py` | Demonstrations for navigation routines | Example code |
| `nd_nav_extended.py` | Structured step tracking and metrics | Observability/example support for navigation |
| `nd_nav_extended_examples.py` | Tracked pursuit example | Example code; verify imports/API compatibility |
| `url_crawler.py` | URL extraction, normalization, retrieval and reporting | Reusable ingestion utility; add SSRF protections and bounded retrieval policy before untrusted deployments |

These files should not be forced into the USMS runtime package. They can become adapters, examples, or separate utilities only where a concrete dependency exists.

## 7. Proposed authority and maturity map

| Artifact | Authority | Maturity supported by current evidence |
|---|---|---|
| USMS specification | Proposed normative baseline | Specified |
| USMS runtime | Reference implementation of bounded profile | Implemented; CI-tested |
| USMS PostgreSQL adapter | Persistence adapter for documented boundary | Implemented; PostgreSQL CI-tested |
| PR #1 decision engine | Specialized case-workflow MVP | Implemented; CI-tested |
| Main-branch Python utilities | Standalone utilities/experiments | Implemented as source; independent test maturity not established by this review |
| Numbered overview design excerpts | Historical/proposed design material | Unverified individually until compared with current source and tests |

No item is classified as operational or production-ready on the basis of source code and CI alone.

## 8. Recommended next work

1. Add a decision/case domain profile for USMS, preserving PR #1 semantics.
2. Add profile conformance tests that replay the PR #1 lifecycle scenarios on USMS.
3. Fix or formally specify the PR #1 RESUME replay-evidence issue.
4. Define a shared event envelope and map specialized CaseEvent fields without loss.
5. Define a domain-neutral authorization/evidence adapter contract.
6. Extend conformance vectors to cover profile behavior, correction, block/resume, reviewer separation, idempotency and replay.
7. Keep external effects disabled until outbox/saga/reconciliation guarantees are implemented and tested.
8. Only after these checks, consider whether PR #1 remains a separate reference package or becomes a profile/example under the shared foundation.

## 9. Review status

- PR #1 source review: preliminary static review completed.
- PR #2 source/spec/runtime review: preliminary static review completed.
- CI workflows and inspected check conclusions: successful at inspected PR heads.
- Local independent execution: not performed in this review.
- Security review: partial; not a penetration test or threat-model signoff.
- Production readiness: not established.
- Integration implementation: not yet started.
- Source files and both draft PRs: unchanged.

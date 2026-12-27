# USMS Reference Runtime 0.3.0

This is an executable reference implementation of a deliberately bounded subset of USMS 1.0.0-draft.1.

## Implemented

- Event-triggered transitions.
- Eventless completion transitions with run-to-completion processing.
- A configurable positive `max_microsteps` bound (default 100).
- Whole-macrostep staging: the external event transition and all completion transitions are committed together only after the configuration reaches stability.
- Nested compound states with recursive initial-state entry.
- Parallel states with two or more explicit orthogonal regions.
- Initialization of every region, region-local transitions, and atomic joint transitions across independent regions.
- Per-region deterministic/priority selection and one-microstep joint commits against a shared pre-macrostep snapshot.
- Conflict detection for overlapping state deltas, unresolved cross-region guards, and duplicate context-key writes across transitions.
- Complete active configuration representation, including all active compound ancestors and one active subconfiguration per parallel region.
- Atomic and final leaf states.
- Deterministic and priority selection with explicit conflict on unresolved ties.
- Three-valued guards: true, false, unknown.
- Alternative branch proposals that preserve hypotheses without executing actions or committing a winner (eventless transitions are not supported in branching mode).
- Deterministic state exit/entry ordering: deepest-first exits, transition actions, shallowest-first entries.
- Pure and context-write action staging.
- Pre-commit invariant hooks.
- In-memory event-ID deduplication and append-only in-memory/JSON Lines journals.
- Explicit rejection of unsupported features.

## Run-to-completion semantics

One call to `dispatch(event)` processes the matching event-triggered transition, if any, then evaluates enabled eventless transitions until none remain. Completion transitions are evaluated against the configuration and context staged by the preceding microstep. They run before the caller dispatches another external event.

The configured `max_microsteps` counts committed microsteps in the staged macrostep, including the event-triggered transition and each eventless completion step. A compatible joint transition set across multiple regions counts as one microstep, not one microstep per selected transition. If the limit is reached while another completion step remains enabled, the entire macrostep is rolled back and a `microstep_limit` failure is recorded. An unknown completion guard under block/defer policy also prevents the macrostep from committing. The context version increments once per successful macrostep, not once per internal microstep.

If no event-triggered transition matches, enabled eventless transitions may still run. The runtime does not maintain its own external event queue; callers control when they submit the next event.

## Parallel-region execution boundary

A parallel state initializes every declared region. Each region has exactly one active direct child, which may itself be a nested compound state. A region-local transition must remain inside the same region and preserves the active configurations of all other regions.

Runtime 0.3 can combine one selected transition from each of multiple independent regions of the same active parallel parent into one atomic microstep. All guards read the same pre-macrostep context snapshot. The engine combines each transition's state delta, validates the complete target configuration, runs all exits before transitions before entries in declared region order, stages context writes, and checks invariants against the final combined state/context before committing. The entire event plus completion run-to-stability remains one macrostep and increments context_version once.

The runtime rejects overlapping exit/entry deltas, transitions from unrelated parallel parents, global-plus-regional combinations, cross-region targets, exits of active parallel parents, duplicate context-key writes across different regional transitions, and unresolved guards in a region that would otherwise be omitted from a partial commit. A joint regional set counts as one microstep, regardless of the number of selected regional transitions.

## Not yet implemented

- Exiting parallel states through cross-region synchronization.
- History states.
- External effects, retry orchestration, saga compensation, and reconciliation.
- Automated crash-recovery workers, outbox replay, and action-effect reconciliation.
- Multi-region/distributed deployment guarantees and state migration execution.

The in-memory MachineEngine alone provides only process-local deduplication and journaling. The optional PostgreSQL adapter adds durable event deduplication, deferred-event retry, per-instance row locking, and transactional persistence of the instance snapshot plus execution evidence. It does not provide an external-effect dispatcher or an automated recovery worker.

## Action and failure boundary

State exit actions execute deepest-first, transition actions next, and state entry actions shallowest-first. Equal-depth state actions use ascending state ID as a deterministic tie-breaker. Actions are staged against a copied context. A pure action must return no patch; a context-write action must return a mapping patch. Any action exception, invalid patch, failed invariant, unknown completion guard, or microstep-limit breach prevents the staged macrostep from being committed.

This is an in-process staging guarantee, not a distributed transaction guarantee. Handlers must remain free of external side effects; the runtime cannot roll back an external system that a handler improperly modifies.

## Explicitly unsupported

Runtime 0.3 rejects history pseudostates, eventless transitions in branching mode, multiple active roots, transitions with multiple sources or targets, external/irreversible/human action categories, and unsupported cross-region execution. Specification support does not imply runtime support.

## Formal logic tests

The runtime includes safe, bounded, data-only propositional and finite-domain predicate-logic evaluators for satisfiability, tautology, contradiction, entailment, counterexamples, equivalence, and strong Kleene three-valued evaluation. An integration test verifies that a logically contradictory decision context is rejected by a pre-commit invariant. See [Formal Logic Testing and Conformance](../specification/formal-logic-testing.md). Predicate evaluation is explicitly finite-domain and closed-world for each declared predicate extension; it does not claim OWL open-world entailment or general first-order theorem proving. These checks do not prove arbitrary Python guards or the entire deployed system.

## Run tests

From this directory:

    python -m pip install -e ".[test]"
    pytest

Predicate logic tests are in `tests/test_predicate_logic.py`.

The in-memory runtime core uses only the Python standard library. Pytest is needed for tests; the optional PostgreSQL adapter additionally requires psycopg 3 (install with the postgres extra).


## PostgreSQL persistence adapter

The optional `PostgresRuntimeAdapter` wraps a runtime dispatch in a PostgreSQL transaction. It uses row locking, durable event-inbox deduplication, immutable machine-definition digests, execution records, branch-hypothesis persistence, and atomic instance snapshot updates. Deferred events can be retried with the same event identity; reusing an event ID with a different payload raises an idempotency conflict.

Install with:

    python -m pip install -e ".[postgres,test]"

The adapter accepts a DB-API connection factory, so psycopg is optional and is not imported by the runtime core. The adapter's database transaction is authoritative; the configured local journal is a best-effort mirror. See [the PostgreSQL persistence profile](../persistence/postgresql/README.md) for its transaction boundary and production limitations.


## Runtime verification enforcement boundary

A machine definition may declare `verification_profile_id`, `verification_audience`, and `verification_report_envelope` to require a verification attestation before every non-duplicate dispatch. Protected-machine construction fails unless the host supplies both a trusted `verification_authorizer` and a trusted `verification_attestation_verifier`. The authorizer receives the exact machine definition, profile ID, and canonical machine-definition SHA-256 digest. The verifier must independently validate the attestation signature, expiry, and exact audience before the engine checks the profile, machine ID/version, and digest claims.

`HmacAttestationVerifier` is a standard-library reference verifier configured with trusted key IDs and keys provisioned outside the machine definition. It is not a production key-management system: deployments needing asymmetric signatures, rotation, revocation, or hardware-backed keys should inject an approved verifier implementation. The engine does not accept a bare `ALLOW` mapping or rely on the authorizer to self-assert that its own signature is valid.

Missing, unavailable, malformed, denied, expired, incorrectly signed, wrong-audience, or machine-mismatched attestations reject dispatch before event processing, action execution, or state/context mutation. A blocked event is not consumed, allowing retry after the verification service recovers. The PostgreSQL adapter calls the same engine dispatch boundary after acquiring and synchronizing the persisted instance row, so this check also precedes persisted state mutation.

The Verification Authority validates signed reports, gate policy, catalogue/evaluator versions, evidence integrity and trusted artifact roots, then atomically consumes the issuer/report-run pair. The PostgreSQL ledger stores the profile, machine identity/version/digest, audience, report and issue timestamps, decision, and signed-attestation digest under an append-only constraint. CI fixture credentials are test material only and must never authorize production machines. Machines without `verification_profile_id` retain existing behavior.


### Durable authorization decision audit

The authority can be configured with `PostgresAuthorizationAuditLog` from the formal-verification guardrails package. It records both ALLOW and BLOCK outcomes, including machine/profile/audience claims and a reason code, in the append-only `verification_authorization_attempts` table. If configured audit persistence fails, the authority fails closed and does not return an ALLOW attestation. The separate replay ledger records one-time consumption and the digest of successful attestations. Apply PostgreSQL migration 002 before enabling either adapter.

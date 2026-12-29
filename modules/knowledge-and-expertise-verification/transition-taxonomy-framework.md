# Transition taxonomy, invariants, and bounded temporal verification

## Purpose and scope

This layer formalizes the shape and admissibility of state transitions, then checks finite state graphs and event traces for structural and temporal defects. It complements rather than replaces `transition_guard.py`: taxonomy describes what a transition is and which properties must hold; the existing guard checks a concrete request against current authorization, revisions, approvals, evidence, and operational gates.

The evaluator is a reference model. It does not mutate a state, issue permission, execute a transition, or substitute for an atomic production adapter.

## 1. Transition classification

Every declared transition belongs to exactly one primary class:

| Class | Meaning | Default handling |
|---|---|---|
| PERMITTED | The transition is allowed by the declared model, subject to all ordinary gates | Evaluate prerequisites and invariants |
| PROHIBITED | The transition is disallowed by the model | Block; do not treat missing policy as permission |
| CONDITIONAL | The transition is possible only when named conditions are affirmatively satisfied | Missing condition = DEFER; failed condition = BLOCK |
| REVERSIBLE | A transition with a declared compensating transition and verification path | Evaluate like any other transition; compensation is a new guarded action |

A reversible transition is not an invitation to erase history or pretend that the original operation did not occur. Compensation is a separate event with its own actor, authority, evidence, and audit trail. A transition that cannot be safely undone must instead declare a recovery procedure and the residual state it may leave behind.

A conditional transition must enumerate its conditions. An undocumented or unspecified condition is not implicitly satisfied. A prohibited transition remains prohibited even if an actor is authorized generally; authority cannot override a model-level prohibition unless a separately governed policy change changes the model itself.

## 2. Preconditions, postconditions, and invariants

- **Preconditions** must hold before the transition begins.
- **Postconditions** describe the result that must be verified after the transition.
- **Invariants** must hold before, during, and after every transition in their declared scope.
- **Compensation conditions** specify what must be true before a compensating action is considered.
- **Recovery conditions** specify safe handling when compensation is impossible, incomplete, or unsafe.

Every condition is an explicit identifier with a defined evidence source, evaluator, scope, and failure behavior in the consuming application. This library's reference evaluator accepts observations in four states: PASS, FAIL, UNKNOWN, CONFLICTED. It never interprets an absent observation as PASS.

A failed precondition blocks a transition. An unknown precondition defers it. A conflicted precondition surfaces a conflict. A failed postcondition means the operation is not verified and must enter a declared failure/compensation/recovery path; it must not be reported as successful.

### Invariant categories

1. Identity and referential integrity: entity, request, and decision references remain stable and resolvable.
2. Authorization: actor, action, resource, purpose, scope, and time remain valid at execution.
3. Separation of duties: a prohibited self-approval or circular approval cannot be introduced by a transition.
4. Evidence integrity: provenance, version, and audit links are preserved.
5. Temporal integrity: effective intervals, deadlines, warm-up periods, and cooling-off periods are respected.
6. Concurrency: state revision and idempotency constraints prevent stale or duplicate side effects.
7. Safety and containment: minimum safe baselines, isolation, and emergency stops remain effective.
8. Privacy and least privilege: transitions do not silently widen access or disclosure.
9. Lifecycle integrity: terminal states cannot be exited except through an explicitly modeled, separately authorized reopening transition.
10. Reversibility and recovery: compensation is itself guarded; recovery records do not erase the failed attempt.

These are categories, not universal substantive requirements. Each deployment must declare which invariants apply, how they are measured, and who is authorized to change them.

## 3. Graph analysis

The graph analyzer checks:
- states reachable from declared initial states;
- states that are unreachable under the modeled transition classes;
- reachable non-terminal states with no outgoing edge (dead ends);
- invalid edges that refer to undeclared states.

Prohibited edges do not contribute to reachability. Conditional edges do contribute structurally because their conditions may be satisfied in a valid execution; runtime evaluation still gates each attempt. A dead end is not automatically an error: a state may be intentionally terminal. Declare such states explicitly. Unreachable states may be intentional reserved states, but they should be documented rather than silently ignored.

The analyzer does not prove liveness under arbitrary external conditions. It reports finite-graph structure; it does not prove that an external actor, scheduler, or dependency will eventually act.

## 4. Temporal properties

The reference checker implements a bounded, finite-trace subset of temporal logic:

- ALWAYS_FORBID: a specified event must never occur in the supplied trace.
- RESPONSE_WITHIN: each trigger must be followed by a response within a declared number of logical ticks.
- PRECEDES: a required event must occur before a dependent event.
- MUTEX: two mutually exclusive events must not both occur in one trace.
- TERMINAL_ABSORBING: after a terminal event, no non-terminal event may occur in the trace.

These correspond to useful fragments of LTL-style safety and bounded-response properties. They are not a full LTL/CTL parser or exhaustive model checker. For example:

`G(not DOUBLE_COMMIT)` — no duplicate commit event.
`G(COMMIT -> F[0..N] VERIFY)` — every commit is verified within N ticks.
`G(COMMIT -> previously APPROVED)` — approval precedes commit.
`G(not (COMMIT and ABORT))` — commit and abort are mutually exclusive.
`G(CLOSED -> X(CLOSED))` — closed is absorbing in the modeled trace.

A finite trace boundary matters. If a response is still pending and the trace is incomplete, the result is UNKNOWN. If the deadline has passed, or the trace is declared complete without a response, the result is FAIL. This avoids treating an unfinished observation window as proof of success or failure.

## 5. Required adversarial scenarios

At minimum, deployment-specific test suites should include:
- duplicate requests with the same idempotency key;
- two concurrent requests evaluated against the same revision;
- authorization revoked or expired between evaluation and execution;
- two authorities issuing conflicting instructions;
- missing, stale, or contradictory guard evidence;
- an interrupted operation after partial side effects;
- failed postcondition verification;
- compensation denied, interrupted, or only partially successful;
- recovery that restores safety but not the original state;
- an attempt to leave a terminal state;
- a transition cycle that bypasses a required approval or waiting period;
- a graph state with no safe exit.

The concrete authorization and revision race checks remain in `transition_guard.py`; this taxonomy adds graph and trace properties that complement them.

## 6. Operational separation

- OWL/Turtle describes concepts and declared relationships.
- SHACL validates record shapes and required declarations.
- Python performs explicit finite-state and finite-trace checks.
- A production adapter performs atomic authorization/revision checks and state mutation.
- A durable append-only ledger records attempts, outcomes, evidence, and compensation/recovery events.

No single layer is a substitute for the others. Open-world RDF absence remains UNKNOWN. A successful static model check does not authorize a live operation. A successful transition evaluation does not prove that the side effect occurred.

## Artifacts

- `python/transition_taxonomy.py`: reference taxonomy, graph analysis, and temporal checker.
- `python/test_transition_taxonomy.py`: executable regression tests.
- `transition-taxonomy-rules.ttl`: vocabulary and declared temporal/invariant concepts.
- `transition-taxonomy-shapes.ttl`: SHACL validation of transition declarations.
- `transition-taxonomy-test-vectors.json`: portable positive, negative, unknown, and conflict scenarios.

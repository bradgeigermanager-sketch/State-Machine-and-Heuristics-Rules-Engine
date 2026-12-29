# Compositional model checking for guarded workflows

## Purpose

The model checker explores combinations of control states and finite policy variables. It is intended to expose defects that isolated transition tests cannot reveal: approval bypasses, authority conflicts, unsafe combinations of otherwise valid flags, deadlocks, cycles that avoid completion, and state-space growth.

It complements:
- `transition_guard.py` for a concrete request's live authorization, revision, approval, timing, and guard checks;
- `transition_taxonomy.py` for transition classes, graph structure, and bounded event-trace properties;
- OWL/Turtle for vocabulary and relationships;
- SHACL for record-shape validation.

The model checker is a separate, deterministic reference tool. It does not authorize, execute, or mutate production state.

## 1. Product-state composition

A model state is a pair:

`(control_state, valuation)`

The valuation is a finite mapping of named variables to explicitly declared values. Examples include:
- `approval = MISSING | GRANTED`
- `authority = A | B | CONFLICTED`
- `request = FRESH | COMMITTED`
- `safe = YES | NO`
- `verified = NO | YES`

The Cartesian product of control states and variable valuations is the product state space. A transition is enabled only when its source control state matches and every declared precondition exactly matches the current valuation. Its updates produce the next valuation. A missing variable never satisfies a precondition.

This simple declarative model makes composition explicit: a transition can require approval, a non-conflicted authority, a current request, and a safe baseline simultaneously.

## 2. Safety invariants

An invariant declares a forbidden valuation. If all values in its `forbidden_when` mapping match a reachable state, the checker returns FAIL with a counterexample path from the initial state.

Examples:
- `request=COMMITTED AND safe=NO` — no unsafe committed state.
- `control=COMMITTED AND approval=MISSING` — commit cannot precede approval (represent control state as a dedicated finite variable if needed).
- `authority=CONFLICTED AND access=GRANTED` — unresolved authority conflict cannot coexist with granted access.
- `terminal=YES AND pending_side_effect=YES` — no pending side effect after terminal closure.

An invariant is a safety property: one reachable violating state is sufficient to disprove it. The checker reports the shortest discovered trace to each newly reached state.

## 3. Universal eventual-goal checks

`check_eventual_goal` checks whether every modeled maximal execution eventually reaches a designated goal control state (optionally constrained by variable values).

It fails if:
- the goal is unreachable;
- a reachable cycle can be followed indefinitely without reaching the goal; or
- an execution can deadlock before reaching the goal.

It returns UNKNOWN if the configured state-space bound is reached. It does not assume fairness. If an environment is allowed to postpone an enabled transition forever, a cycle may be a valid counterexample even when another path reaches the goal. Fairness assumptions must be declared and justified by a domain-specific extension; they are never silently presumed.

## 4. Adversarial compositions

The test suite demonstrates:
1. approval and commit composed as two transitions, with commit gated on a granted approval;
2. conflicting authority that cannot satisfy an exact authority prerequisite;
3. an invariant violation with a counterexample trace;
4. a wait/approval cycle that can avoid completion indefinitely;
5. a deadlock before a required goal;
6. state-space bound exhaustion returning UNKNOWN rather than PASS;
7. invalid finite domains and duplicate transition identifiers rejected.

Recommended domain-specific scenarios:
- approval is granted, then revoked before commit;
- a warm-up timer expires while a scope revision changes;
- two authorities disagree about the same action;
- an interruption occurs after partial side effects but before verification;
- compensation is unavailable or denied;
- a retry repeats a non-idempotent operation;
- a terminal state is reopened without a separately modeled authorization;
- two individually valid transitions compose into an invalid information-disclosure path.

## 5. Result semantics

- `PASS`: exhaustive exploration within the configured finite model found no invariant violation (or all modeled maximal paths reached the liveness goal).
- `FAIL`: a counterexample was found.
- `UNKNOWN`: the state-space bound prevented exhaustive analysis.

These statuses apply only to the model supplied. They do not prove that the model is complete, that its assumptions are true, or that production code conforms to it.

## 6. State-space discipline

Finite domains are required. The checker validates every initial value and update against its declared domain, rejects duplicate transition/invariant IDs, and imposes a maximum explored-state count. State explosion is surfaced as UNKNOWN, never silently truncated into PASS.

Model reduction, symbolic methods, partial-order reduction, fairness constraints, probabilistic transitions, and a full LTL/CTL parser are future extensions. For large or safety-critical systems, independently validated model-checking tools and a reviewed formal specification may be appropriate.

## Artifacts

- `python/compositional_model_checker.py`: bounded exhaustive reference checker.
- `python/test_compositional_model_checker.py`: regression tests.
- `compositional-model-checking-rules.ttl`: ontology vocabulary.
- `compositional-model-checking-shapes.ttl`: SHACL declaration shapes.
- `compositional-model-checking-test-vectors.json`: portable test cases.

## Layer responsibilities

OWL is descriptive, SHACL checks declaration structure, Python explores the explicit finite model, and a production adapter performs atomic operation-time authorization/revision checks. None of these layers should infer authority from expertise, permission from model reachability, or truth from missing data.

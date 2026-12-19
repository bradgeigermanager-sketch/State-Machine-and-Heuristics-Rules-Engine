# USMS Reference Runtime 0.2a

This is an executable reference implementation of a deliberately bounded subset of USMS 1.0.0-draft.1.

## Implemented

- Event-triggered transitions.
- Nested compound states with recursive initial-state entry.
- One active root-to-leaf configuration, represented as the complete active ancestor path.
- Atomic and final leaf states.
- Deterministic and priority selection with explicit conflict on unresolved ties.
- Three-valued guards: true, false, unknown.
- Alternative branch proposals that preserve hypotheses without executing actions or committing a winner.
- Deterministic state exit/entry ordering: deepest-first exits, transition actions, shallowest-first entries.
- Pure and context-write action staging.
- Pre-commit invariant hooks.
- In-memory event-ID deduplication and append-only in-memory/JSON Lines journals.
- Explicit rejection of unsupported features.

## Not yet implemented

- Parallel states and orthogonal regions.
- History states.
- Eventless transitions and run-to-completion microstep loops.
- Durable deduplication across process restarts.
- Transactional database persistence or atomic state-plus-history commit.
- External effects, retry orchestration, saga compensation, and reconciliation.
- Distributed concurrency control, version compare-and-swap, and durable recovery.
- State migration execution.

## Compound-state execution boundary

Runtime 0.2a requires exactly one root initial state. It recursively enters the designated initial child of each compound state until it reaches one atomic or final leaf. A committed configuration contains the root, every active compound ancestor, and exactly one active child at each compound level.

Transitions originate from one active atomic leaf and target one state in the same root tree. Targeting a compound state recursively enters its designated initial descendant. Exits run deepest-first; entries run shallowest-first. State-level entry/exit actions and transition actions are staged as context-only operations. If any action or invariant fails, the prior configuration and context remain committed.

The runtime deliberately rejects parallel regions, history, non-event triggers, multiple roots, and unsupported side effects. Specification support does not imply runtime support.

## Run tests

From this directory:

    python -m pip install -e ".[test]"
    pytest

The runtime uses only the Python standard library. Pytest is needed only for the test suite.

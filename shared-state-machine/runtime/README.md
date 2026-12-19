# USMS Reference Runtime 0.1

This is an executable reference implementation of a deliberately bounded subset of USMS 1.0.0-draft.1.

## Implemented

- Event-triggered dispatch.
- One active atomic/final state per instance.
- Three-valued guard evaluation: true, false, unknown; evaluator exceptions are errors.
- Deterministic and priority selection with explicit conflict on unresolved ties.
- Alternative branch proposals, with no branch action execution or implicit state commit.
- Context-only action staging.
- Pre-commit invariant hooks.
- In-memory event-ID deduplication.
- Append-only in-memory and JSON Lines journals.

## Not yet implemented

- Compound, hierarchical, history, and parallel states.
- Eventless transitions and run-to-completion microstep loops.
- Durable deduplication across process restarts.
- Transactional database persistence or atomic state-plus-history commit.
- External effects, retry orchestration, saga compensation, and reconciliation.
- Distributed concurrency control and version compare-and-swap.
- Full semantic conformance suite and machine migration.

The runtime rejects unsupported hierarchical/parallel state definitions rather than silently approximating them. Branch mode emits alternatives as hypotheses and does not execute actions or commit a selected branch.

## Run tests

From this directory:

    python -m pip install -e ".[test]"
    pytest

The runtime uses only the Python standard library. Pytest is needed only for the test suite.

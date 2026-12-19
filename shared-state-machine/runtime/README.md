# USMS Reference Runtime 0.2b

This is an executable reference implementation of a deliberately bounded subset of USMS 1.0.0-draft.1.

## Implemented

- Event-triggered transitions.
- Nested compound states with recursive initial-state entry.
- Parallel states with two or more explicit orthogonal regions.
- Initialization of every region and preservation of the other regions during a region-local transition.
- Complete active configuration representation, including all active compound ancestors and one active subconfiguration per parallel region.
- Atomic and final leaf states.
- Deterministic and priority selection with explicit conflict on unresolved ties.
- Three-valued guards: true, false, unknown.
- Alternative branch proposals that preserve hypotheses without executing actions or committing a winner.
- Deterministic state exit/entry ordering: deepest-first exits, transition actions, shallowest-first entries.
- Pure and context-write action staging.
- Pre-commit invariant hooks.
- In-memory event-ID deduplication and append-only in-memory/JSON Lines journals.
- Explicit rejection of unsupported features.

See [compound-state profile](compound-state-profile.md) and [parallel-region profile](parallel-region-profile.md) for detailed semantics and conformance boundaries.

## Parallel-region execution boundary

A parallel state initializes every declared region. Each active region has exactly one active direct child, which may itself be a nested compound state. A region-local transition must remain inside the same region and preserves the active configurations of all other regions.

If one event enables transitions in multiple orthogonal regions, Runtime 0.2b reports a conflict rather than silently selecting one by priority or list order. It does not yet combine disjoint regional transitions into one atomic macrostep. Transitions that exit an active parallel state or cross a region boundary are also rejected.

## Not yet implemented

- Atomic simultaneous transition sets across orthogonal regions.
- Exiting parallel states through cross-region synchronization.
- History states.
- Eventless transitions and run-to-completion microstep loops.
- Durable deduplication across process restarts.
- Transactional database persistence or atomic state-plus-history commit.
- External effects, retry orchestration, saga compensation, and reconciliation.
- Distributed concurrency control, version compare-and-swap, and durable recovery.
- State migration execution.

## Action and failure boundary

State exit actions execute deepest-first, transition actions next, and state entry actions shallowest-first. Equal-depth state actions use ascending state ID as a deterministic tie-breaker. Actions are staged against a copied context. A pure action must return no patch; a context-write action must return a mapping patch. Any action exception, invalid patch, or failed invariant prevents the new configuration and staged context from being committed.

This is an in-process staging guarantee, not a distributed transaction guarantee. Handlers must remain free of external side effects; the runtime cannot roll back an external system that a handler improperly modifies.

## Explicitly unsupported

Runtime 0.2b rejects history pseudostates, eventless/completion transitions, multiple active roots, transitions with multiple sources or targets, external/irreversible/human action categories, and unsupported cross-region execution. Specification support does not imply runtime support.

## Run tests

From this directory:

    python -m pip install -e ".[test]"
    pytest

The runtime uses only the Python standard library. Pytest is needed only for the test suite.

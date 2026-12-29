# Guarded State Transitions

This module binds decision validity, exact scoped authorization, temporal constraints, prerequisite guards, invariants, and optimistic concurrency to state-transition requests.

See [guarded transition framework](transition-guard-framework.md), [Python reference](python/transition_guard.py), [tests](python/test_transition_guard.py), [RDF vocabulary](transition-guard-rules.ttl), and [SHACL shapes](transition-guard-shapes.ttl).

The evaluator does not execute transitions. The owning application must atomically re-check authorization and revision immediately before applying side effects.

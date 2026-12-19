# Semantic Validation Rules

JSON Schema validates document structure. The following cross-reference and behavioral checks require a semantic validator.

## Definition checks
1. Machine, state, transition, guard, action, and invariant identifiers are unique in their declared scopes.
2. Every initial state identifier resolves to exactly one state.
3. Every transition source and target resolves to a state in the same machine unless a future, explicitly versioned cross-machine transition extension is used.
4. Every guard and action reference resolves to a registered definition.
5. Compound-state initial child is a direct child.
6. Every parallel region has a valid initial child configuration.
7. Parent references form an acyclic tree; a state cannot be its own ancestor.
8. Initial configuration is legal.
9. A final state has no ordinary outgoing transition.
10. The configured selection mode has an explicit tie behavior.
11. Unknown-guard policy is compatible with the presence of a fallback transition when fallback is selected.
12. Branch limits and microstep limits are finite positive integers for production deployments.

## Runtime checks
1. Guards are pure and evaluator versions are recorded.
2. Action effects and retry/compensation policies are declared.
3. A transition is not committed before target configuration and invariants pass.
4. External action timeout with uncertain outcome is recorded as indeterminate.
5. State/context update and execution history are committed atomically, or reconciliation is defined.
6. Instance version conflicts cannot silently overwrite state.
7. Machine definition version remains pinned until explicit migration.
8. Branch alternatives have stable identifiers and parent lineage.
9. Parallel-region synchronization is not confused with alternative hypotheses.
10. A command acceptance never implies successful execution.

## Security checks
- Reject arbitrary code in guard or action fields.
- Enforce authorization for event producers, command requesters, and action handlers.
- Redact protected values from logs.
- Treat evidence payloads and imported machine definitions as untrusted data.

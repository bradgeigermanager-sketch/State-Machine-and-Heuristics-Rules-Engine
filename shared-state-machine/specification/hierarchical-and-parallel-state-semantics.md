# Hierarchical and Parallel State Semantics

**Status:** Proposed normative extension for the USMS 1.0 draft  
**Runtime status:** Specification only until the conformance suite and reference runtime implement it.

## 1. Purpose and boundary

This document defines the structural and execution meaning of compound states, parallel states, and orthogonal regions. It extends the flat atomic-state runtime without changing the meaning of existing flat definitions. A runtime MUST reject a definition or operation using a feature it does not implement; it MUST NOT approximate hierarchy by flattening state identifiers.

The model is configuration-based: an active configuration is a legal set of active state nodes, not necessarily a single state identifier.

## 2. State kinds

- **Atomic:** A leaf state with no child states.
- **Compound:** A state with one or more direct child states and exactly one designated initial child. At most one direct child is active at a time.
- **Parallel:** A state containing two or more orthogonal regions. Every region has its own initial child and active subconfiguration. All regions are active while the parallel parent is active.
- **Final:** A terminal leaf state. A final state cannot have outgoing transitions.
- **History:** A pseudostate recording a prior child configuration. Shallow and deep history are distinct semantics and MUST be declared separately; the initial extension does not implement either.
- **Initial:** A definition-time pseudostate, not a long-lived active runtime state.
- **Suspended, error, recovery:** Operational states whose semantics must be defined by a profile; they are not substitutes for ordinary atomic/compound/parallel states.

## 3. Hierarchy invariants

1. Every state except a root has exactly one parent_state_id.
2. Parent references MUST resolve; the hierarchy MUST be acyclic.
3. A compound state's initial_child_state_id MUST identify one direct child.
4. A compound state MUST have at least one direct child.
5. An atomic or final state MUST NOT have children.
6. A parallel state MUST define at least two regions.
7. Every region belongs to exactly one parallel parent.
8. Each region MUST have a unique ID, a non-empty member-state set, and exactly one initial state that belongs to that set.
9. Region member sets MUST be disjoint at the direct-child level and collectively cover every direct child of the parallel parent.
10. A state cannot be a member of two regions or two parents.
11. All transition endpoints MUST resolve to valid state or pseudostate identifiers under the declared transition semantics.

## 4. Legal active configurations

A legal configuration contains the active path from each active root to its active leaf or leaves.

- An active compound state has exactly one active direct child.
- An active parallel state has its parent active and exactly one active subconfiguration in every region.
- An active atomic or final state has no active descendants.
- A child cannot be active unless its ancestors are active.
- No configuration may activate two mutually exclusive children of one compound state.
- A configuration MUST satisfy all profile and machine invariants before it is committed.

The initial configuration is derived recursively from root initial states: enter each compound state's designated initial child; for a parallel state, initialize every region independently and recursively. initial_state_ids MUST identify roots, not arbitrary descendants.

## 5. Transition domains and exit sets

A transition identifies source state(s), target state(s), trigger, optional guard, priority, and effects. Hierarchical execution additionally computes an exit set and entry set.

- The transition domain is the least common active compound ancestor that legally contains its source and target.
- States exited are active descendants within the transition domain that are no longer part of the target configuration.
- States entered are target descendants not already active after exits.
- Exit actions run from deepest exited descendant toward the transition domain.
- Entry actions run from the transition domain toward the deepest entered descendant.
- Within one depth, ordering MUST be stable and specified by the execution profile; collection iteration order is not a valid tie-breaker.
- A transition MUST NOT leave a parallel parent active while omitting a required region configuration.

The exact conflict-resolution rules for transitions enabled in different orthogonal regions must be explicit. The baseline policy is: transitions in disjoint regions may be jointly selected only when their exit sets are disjoint and their staged effects can be committed atomically. Otherwise, the runtime reports a conflict; it MUST NOT silently choose one region.

## 6. Run-to-completion and eventless transitions

A run-to-completion step processes one external event and then repeatedly evaluates enabled eventless (completion) transitions until the configuration is stable.

- Each microstep is evaluated against the configuration and context resulting from the preceding committed microstep.
- The engine MUST enforce max_microsteps to prevent infinite completion cycles.
- A limit breach yields a recorded non-success outcome and a recoverable configuration; it MUST NOT be reported as successful completion.
- Eventless transitions MUST be distinguishable from event-triggered transitions in the schema.
- The engine MUST specify whether completion transitions are evaluated before or after queued external events; this baseline evaluates completion transitions to stability before dequeuing the next external event.

## 7. Action ordering and transactional boundary

For a single atomic macrostep, the runtime stages exit actions, transition actions, entry actions, context updates, and invariant checks in a deterministic order. No externally visible state commit occurs until all required pre-commit checks succeed.

External side effects are not made atomic merely by being called in an ordered sequence. They require an outbox/idempotency/reconciliation protocol or a saga with explicit compensation semantics. The initial hierarchical extension does not authorize arbitrary external effects.

## 8. Failure and recovery

The runtime MUST distinguish invalid definition, illegal configuration, transition conflict, guard unknown or evaluation failure, action failure before commit, action outcome indeterminate, invariant failure, microstep limit exceeded, and persistence/commit failure.

A failed staged macrostep MUST leave the prior committed configuration intact. If external effects may already have occurred, the outcome is indeterminate until reconciled; blindly replaying the whole macrostep is unsafe.

## 9. Versioning and conformance

Hierarchical and parallel semantics are versioned behavior. A runtime MUST advertise the supported semantic profile and reject unsupported features. Definitions remain pinned to their machine and schema versions. Existing flat definitions retain their prior semantics.

A conforming implementation must pass the hierarchy-specific vectors in conformance/test-vectors.json, including initialization, nested entry/exit ordering, region completeness, disjoint-region concurrency, overlapping-transition conflicts, completion cycles, and failure atomicity.

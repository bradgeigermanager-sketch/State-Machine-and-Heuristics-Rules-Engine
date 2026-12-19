# Runtime 0.2c Parallel-Region Profile

**Capability identifier:** `usms.runtime.parallel-regions.v1`  
**Implementation:** Python reference runtime 0.2c  
**Status:** Bounded region execution; atomic multi-region macrosteps are not implemented.

## Configuration

An active parallel state has every declared region active. Each region selects exactly one active direct child. That child may be atomic/final or a compound state with its own recursively active child path. Nested parallel states are represented by the union of their region subconfigurations.

The full active configuration is a set of state IDs. It must contain exactly one active root, every active ancestor, exactly one child under each active compound state, and exactly one active direct child in every active parallel region. Every active branch must terminate in an atomic or final leaf.

## Region membership

Each region has a unique non-empty identifier, one initial direct child, and a non-empty set of direct child states. Region member sets must be disjoint and collectively partition all direct children of their parallel parent. The initial state must be a member of its region.

## Initialization

When initialization enters a parallel state, the runtime enters every region's designated initial state and recursively initializes compound descendants. A transition from outside a parallel state must target the parallel state itself to initialize all regions; targeting one descendant would leave sibling regions uninitialized and is rejected.

## Region-local transitions

A transition source must be one active atomic leaf. If that leaf is inside a parallel state, the transition target must remain within the same nearest active parallel parent and the same region. The runtime replaces only that region's active subconfiguration and preserves all other regions. A transition that crosses regions or exits an active parallel state is rejected.

## Simultaneous transitions

Runtime 0.2c does not yet implement an atomic set of simultaneous transitions across orthogonal regions. If one external event or one eventless-completion evaluation enables eligible transitions in multiple regions, the runtime reports a conflict. Priority values and input list order must not silently choose one region and discard another.

A single region-local eventless completion transition may execute within a run-to-completion macrostep while all other regions remain unchanged. If multiple regions have enabled completion transitions at the same evaluation point, the macrostep is rejected rather than partially completing one region.

In branching mode, alternative regional transitions may be represented as separate hypotheses; these are alternatives, not a simultaneous multi-region commit. Actions remain deferred for branch proposals.

## Actions and failure

Exit, transition, and entry actions retain the common ordering: deepest-first exits, transition actions, shallowest-first entries, with deterministic state-ID tie ordering. Effects are staged in memory. A failed action or invariant leaves the prior configuration and context committed.

## Not yet supported

- Atomic simultaneous transitions across multiple regions.
- Cross-region synchronization/barriers.
- Transitions that exit an active parallel parent.
- History states.
- Automated multi-region synchronization/barrier orchestration and distributed concurrency guarantees.

These limits are deliberate capability boundaries, not inferred fallbacks.

# Runtime 0.3 Parallel-Region Profile

**Capability identifier:** `usms.runtime.parallel-regions.v1`  
**Implementation:** Python reference runtime 0.3  
**Status:** Bounded region execution with atomic disjoint-region macrosteps.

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

Runtime 0.3 may select one transition per active region when the same event or completion evaluation enables independent transitions in multiple regions of the same active parallel parent. Each region applies its declared deterministic/priority selection policy independently. The selected set is committed as one macrostep, not as a sequence of partially visible region updates.

All guards in the joint selection are evaluated against the same pre-macrostep configuration and context snapshot. The runtime computes each transition's target against that same source configuration, combines disjoint exit/entry deltas, and validates the complete resulting configuration before actions execute. A global transition cannot be combined with regional transitions; regions belonging to different active parallel parents cannot be combined; cross-region targets and exits of active parallel parents remain rejected.

A joint set is rejected if exit/entry sets overlap, one transition enters a state another exits, or multiple transitions attempt to write the same context key. An unknown guard in a region with no selected transition blocks/defer the whole macrostep under block/defer policy; the runtime never commits only the known region while silently leaving the unresolved region behind. An invariant is evaluated against the combined target configuration and final staged context. Any failure rolls back the entire macrostep.

A joint set counts as one microstep. All exit actions run deepest-first across the combined exit set, with state ID as the stable equal-depth tie-breaker. Transition actions then run in declared region order. Entry actions run shallowest-first across the combined entry set, again using state ID for equal-depth ties. Within each action list, declaration order is preserved. Context writes from different transitions must use distinct keys unless they are coordinated by a single transition. Intra-transition action patches retain their declared sequential order.

In branching mode, alternative regional transitions may be represented as separate hypotheses; these are alternatives, not a simultaneous multi-region commit. Actions remain deferred for branch proposals.

## Actions and failure

Exit, transition, and entry actions retain the common ordering: deepest-first exits, transition actions, shallowest-first entries, with deterministic state-ID tie ordering. Effects are staged in memory. A failed action or invariant leaves the prior configuration and context committed.

## Not yet supported

- Cross-region synchronization/barriers.
- Transitions that exit an active parallel parent.
- History states.
- Automated multi-region synchronization/barrier orchestration and distributed concurrency guarantees.

These limits are deliberate capability boundaries, not inferred fallbacks.

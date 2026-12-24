# Transition Selection and Conflict Resolution

**Applies to:** USMS 1.0.0-draft.1

## 1. Inputs

Selection receives the pinned machine definition, current legal configuration, validated event, immutable context snapshot/version, and registered evaluator versions. It returns a selected transition set, a blocked/deferred result, or a conflict. Selection itself performs no actions and mutates no context.

## 2. Candidate discovery

1. Identify active atomic states in the current configuration.
2. For each active atomic state, collect transitions whose source matches that state.
3. If the machine profile permits ancestor defaults, walk active ancestors from nearest to farthest and collect eligible fallback transitions only when no more-specific matching transition supersedes them.
4. Match the event type, or include eventless transitions only at the explicitly defined eventless-processing point.
5. Remove transitions whose source configuration is not active or whose trigger does not match.
6. Evaluate guards against the same immutable context snapshot.

Implementations MUST declare whether ancestor transitions are fallback transitions and how descendant transitions supersede them. The default profile uses nearest-active-state precedence, then explicit priority.

## 3. Guard handling

- true: transition remains eligible.
- false: transition is removed from the eligible set.
- unknown: apply the machine's unknown-guard policy; never coerce to true.
- error: stop selection for the affected event and record a guard failure unless an explicit fault-containment profile defines a narrower scope.

Unknown policy block produces no selection. Defer retains the event for later reevaluation subject to bounded deferral. Branch creates alternatives only if each branch has a defined assumption and target. Fallback requires a named fallback transition that itself passes validation.

## 4. Selection modes

### Deterministic

Exactly one transition may be selected for the relevant conflict domain. If more than one remains and no explicit priority resolves them, return conflict. Do not use incidental iteration order.

### Priority

Sort by: (1) source specificity, nearest active state first; (2) explicit integer priority, descending; (3) declared stable tie-break key. If a tie remains after all declared keys, return conflict. A transition identifier MUST NOT be used as an implicit semantic priority unless the machine explicitly declares lexical-ID tie-breaking.

### Branching

Preserve each eligible successor configuration allowed by the branch policy. Each branch receives a stable ID, parent branch ID, selected transition IDs, assumptions, and context snapshot/version. Enforce max_branches and a declared pruning policy. Pruning MUST be recorded and MUST NOT be described as proof that a discarded interpretation was false.

## 5. Parallel regions

Parallel-region selection is computed independently for each active region. For one event/completion evaluation, the runtime may select at most one transition per region. A joint set is eligible only when all selected transitions belong to distinct regions of the same active parallel parent; global transitions cannot be combined with regional transitions.

All guards MUST be evaluated against the same pre-macrostep configuration and immutable context snapshot. The runtime computes every selected transition's exit/entry delta against that same source configuration, combines the deltas, and validates the complete target configuration. Overlapping exits/entries, enter/exit intersections, unrelated parallel parents, or attempts to exit an active parallel parent MUST produce a conflict/rejection rather than partial execution.

The joint set executes as one microstep. All exit actions precede all transition actions, which precede all entry actions; region order follows the parent's declared region order. Effects are staged. Context keys written by different selected transitions MUST be disjoint unless a profile supplies an explicit deterministic merge operator. This runtime profile has no merge operator and therefore rejects duplicate cross-transition writes. Multiple sequential actions within one transition retain their declared order.

A block/defer unknown guard in a region without a selected eligible transition prevents the joint commit. Invariants are checked against the combined target configuration and final staged context. The complete joint set is committed or rolled back as a unit.

Parallel regions represent concurrent logical activities. Branches represent alternative possible configurations. They MUST NOT be conflated.

## 6. Post-selection checks

Before execution, validate target configuration, transition compatibility, required action references, authorization requirements, and pre-transition invariants. Selection does not guarantee successful execution.

## 7. Audit output

Record candidate IDs, guard results, source specificity, priorities, tie-break decisions, rejected candidates and reasons, selected transition IDs, branch lineage, evaluator versions, and context version.

## 8. Unknown-guard branching semantics

When a machine selects branching mode and applies the branch unknown-guard policy, an unknown guard is not equivalent to true. The runtime MUST preserve at least:
- a successor hypothesis under the explicit assumption that the unknown guard is true; and
- a no-transition/current-configuration hypothesis under the assumption that the unknown guard is false, unless another independently eligible transition supersedes that configuration under the declared selection policy.

If multiple unknown guards interact, a profile MUST define whether the runtime constructs the full Cartesian set of combinations, a bounded subset, or a staged decision graph. It MUST record any omitted combinations and the reason. The implementation MUST NOT silently treat unknown as true or silently discard the no-transition possibility.

Branch alternatives are proposals. Actions with external effects MUST NOT execute merely because a hypothesis is generated. Branch-specific effects require an explicit selection/commit protocol.

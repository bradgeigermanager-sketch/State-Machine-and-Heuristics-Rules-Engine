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

Parallel-region selection is computed per active region. A region may independently select a transition for the same event. The combined transition set MUST be checked for incompatible exits, writes, and invariants before execution. If two region transitions conflict over shared context, apply the declared synchronization policy or return conflict.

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

# Runtime 0.2c Run-to-Completion Profile

**Capability identifier:** `usms.runtime.run-to-completion.v1`  
**Implementation:** Python reference runtime 0.2c  
**Status:** Bounded eventless execution; branch-mode completion is not supported.

## Macrostep

A call to `dispatch(external_event)` is one macrostep:
1. Evaluate event-triggered transitions against the current committed configuration.
2. If one is selected, stage its target configuration, actions, and context updates.
3. Evaluate enabled eventless transitions against the staged configuration and context.
4. Repeat completion evaluation until no eventless transition is enabled.
5. Commit the complete staged macrostep once.

If no event-triggered transition is enabled, eventless transitions may still run from the current configuration. The caller controls when it dispatches the next external event; the runtime does not provide an external event queue.

## Microstep bound

`max_microsteps` is a positive integer and defaults to 100. It counts every selected transition in the macrostep, including the external-event transition and all eventless completion transitions.

If another completion transition is enabled after the bound has been reached, the runtime records `failure_category=microstep_limit` and rolls back the entire staged macrostep. It does not silently stop at the last internal step and report success.

## Guard uncertainty

Guards retain three-valued results. If an eventless transition guard is unknown and no other completion transition is eligible, block/defer policy prevents the macrostep from committing. Under defer policy, the dispatch outcome is `deferred`; under block policy it is rejected. This avoids committing the event-triggered transition while leaving a required completion decision unresolved.

Unknown transitions in a different orthogonal region also prevent an eligible transition from being selected when their simultaneous execution cannot be ruled out safely.

## Atomicity boundary

Configuration and context are staged in memory across the whole macrostep. Invariants are checked at each staged transition boundary. A guard error, action error, invariant failure, transition conflict, or microstep-limit breach leaves the prior committed configuration and context unchanged.

The context version increments once per successful macrostep. The journal records the full transition sequence and the completion-transition subset.

This is an in-process atomicity guarantee only. External side effects are not rolled back; Runtime 0.2c therefore continues to reject external/irreversible action categories.

## Parallel regions

A single eventless transition in one region may execute while other region configurations remain unchanged. If one completion evaluation enables transitions in multiple orthogonal regions, Runtime 0.2c reports a conflict. It does not yet build and commit a joint multi-region transition set.

## Unsupported combinations

- Eventless transitions with branching selection.
- History-state restoration.
- Atomic simultaneous transitions across multiple regions.
- External effects, saga compensation, and distributed transaction guarantees.

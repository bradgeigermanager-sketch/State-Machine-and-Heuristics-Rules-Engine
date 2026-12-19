# Runtime 0.2b Compound-State Profile

**Capability identifier:** `usms.runtime.compound.v1`  
**Implementation:** Python reference runtime 0.2a  
**Status:** Implemented subset; CI verification pending for the latest branch head.

## Active configuration representation

The runtime stores the complete active root-to-leaf path as a set of state IDs. For a nested machine, the configuration contains:
- exactly one active root;
- every active compound ancestor on the path;
- exactly one active direct child for each active compound state;
- exactly one active atomic or final leaf;
- no inactive siblings or descendants.

The public configuration is serialized as a sorted list in dispatch results. Set iteration order is never used as a semantic ordering rule.

## Initialization

The machine definition supplies exactly one root ID in `initial_state_ids`. The runtime recursively follows each compound state's `initial_child_state_id` until it reaches an atomic or final leaf. Every reference must identify a direct child. Parent references must resolve and the hierarchy must be acyclic.

Other root-level states may exist as alternative destinations. This preserves the earlier flat-state convention in which transitions may move from one top-level atomic state to another.

## Transition boundary

Runtime 0.2a accepts one source and one target per transition. The source must be the active atomic leaf. The target may be an atomic, final, or compound state in the machine's state tree; targeting a compound state recursively enters its designated initial descendant.

A transition may move between top-level root states. The target configuration is the full ancestor path of the target plus its recursively initialized initial descendants. The implementation does not yet implement multi-source/multi-target transitions, compound-source transitions, cross-region barrier/synchronization protocols, or history restoration.

## Entry and exit order

For each selected transition, the runtime computes:
- `exited = source_configuration - target_configuration`;
- `entered = target_configuration - source_configuration`.

Exit actions execute deepest-first. Transition actions execute next. Entry actions execute shallowest-first. Equal-depth state actions use ascending state ID as a deterministic tie-breaker. The execution plan is staged against a copied context.

A pure action must return no patch. A context-write action must return a mapping patch. Any action exception, invalid patch, or failed invariant prevents the new configuration and staged context from being committed.

This is an in-process staging guarantee, not a distributed transaction guarantee. Handlers must remain free of external side effects; the runtime cannot roll back an external system that a handler improperly modifies.

## Explicitly unsupported

Runtime 0.2a rejects:
- parallel states and orthogonal regions;
- history pseudostates;
- eventless/completion transitions;
- multiple active roots or more than one active leaf;
- transitions with multiple sources or targets;
- external, irreversible, or human action categories;
- durable state/history transactions and distributed deduplication.

These capabilities remain separate increments and require their own conformance tests before being advertised.

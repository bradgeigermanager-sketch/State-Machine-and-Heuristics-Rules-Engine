# Advanced Element Contracts

**Status:** Proposed design-time contracts  
**API version:** `framework-elements/v1alpha1`

This increment extends the element taxonomy without collapsing distinct computational paradigms into a single execution model.

## New contracts

| Contract | Purpose | Important boundary |
|---|---|---|
| `RuleSet` | Groups rule references and defines evaluation strategy, conflict handling, firing limits, and match behavior. | A rule set is a policy for organizing/evaluating rules; it is not itself a rule. |
| `RuleEvaluationProfile` | Defines matching, agenda ordering, determinism, trace detail, resource bounds, and error behavior. | An evaluation profile describes expected evaluator behavior; no evaluator is implemented by this schema. |
| `StatechartProfile` | Describes hierarchical states, orthogonal regions, history, transition semantics, event propagation, and entry/exit ordering. | Statechart semantics must be explicit; a flat FSM cannot silently approximate them. |
| `PetriNet` | Models places, transitions, typed arcs, token counts/capacities, and firing policy. | Petri-net variants differ. Inhibitor, read, reset, timed, colored, and stochastic semantics require variant-specific interpretation. |
| `EventContract` | Defines event identity/version, payload schema, producer/consumers, time, causality, ordering, delivery, and idempotency expectations. | Delivery guarantees are declarations, not proof of broker or consumer behavior. In particular, exactly-once claims require implementation-specific evidence. |

## Semantic and validation rules

1. **Schema validation is not semantic validation.** JSON Schema checks local shape and enumerations; a later semantic validator must resolve references and enforce cross-element invariants.
2. **Rule evaluation must terminate.** Rule sets require a positive firing bound. A future evaluator should additionally detect repeated configurations and report why it stopped.
3. **Conflict behavior must be declared.** Ambiguous applicable rules must not be silently resolved by incidental file order unless explicit order is the chosen strategy.
4. **Statechart hierarchy must be acyclic.** Each region's parent and initial state must resolve; its state references must belong to the declared model. Orthogonal regions are not equivalent to parallel workflow branches.
5. **Petri-net arcs are bipartite by construction.** Input-like arcs connect places to transitions; output arcs connect transitions to places. Every endpoint must resolve. Capacity, token, and arc-kind constraints need semantic checks.
6. **Event identity and causality are distinct.** Event ID supports deduplication; correlation groups related work; causation identifies a triggering event. Ordering and delivery are independent dimensions.
7. **No schema activates behavior.** Approval, registration, activation, and execution remain separate lifecycle events.

## Next semantic-validator tranche

- Resolve rule-set rule references and verify referenced elements are of kind `Rule`.
- Detect duplicate IDs within each declared scope and unresolved references.
- Check transition endpoints, initial states, completion states, hierarchy cycles, region membership, and transition legality.
- Check Petri-net endpoint types, arc direction, capacities, initial markings, and variant-specific requirements.
- Check event payload schema references and consistency of identity/time/causality fields.
- Keep diagnostics structured: code, severity, element reference, JSON pointer, explanation, and suggested remediation.

Version-range parsing and dependency resolution remain a separate task. The existing string-valued version range must not be treated as executable syntax until its grammar and conformance tests are defined.

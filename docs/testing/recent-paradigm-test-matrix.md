# Recent Paradigm Integration — Test Matrix

**Status:** Proposed test plan; no claim that these tests currently exist or pass.  
**Goal:** Turn the repository's growing conceptual catalog into testable, falsifiable contracts.

## 1. Lifecycle and transition tests

| Test | Setup | Expected result |
|---|---|---|
| Illegal transition | Attempt transition absent from transition table | Rejected; current state unchanged |
| Stale write | Proposal uses old snapshot version | Conflict response; no silent overwrite |
| Duplicate event | Replay same event ID | Idempotent no-op or same recorded result |
| Out-of-order event | Older event arrives after newer causal version | Quarantine, reconcile, or ignore according to declared policy |
| Terminal state | Attempt ordinary edit after terminal state | Rejected unless explicit restore/reopen transition |
| Tombstone retention | Delete followed by delayed replica update | Tombstone prevents accidental resurrection |
| Safe garbage collection | GC candidate still referenced by active replica | GC blocked |
| Namespace isolation | Same local ID in two namespaces | No identity collision or cross-namespace access |

## 2. Distributed consistency tests

- Concurrent edit/edit with causally independent versions.
- Concurrent delete/edit and delete/replace.
- Concurrent replace/edit with all declared conflict strategies.
- Move/move across namespaces.
- Actor offline during delete propagation, then reconnecting.
- Duplicate, delayed, and reordered messages.
- Partition and heal with divergent local writes.
- Version-vector dominance, equality, and concurrency.
- Clock skew and timestamp collision.
- Deterministic reconciliation across different arrival orders where convergence is promised.

**Invariant:** If the profile promises convergence, equivalent event sets must converge to equivalent state regardless of delivery order. If it does not promise convergence, the divergence must be explicit and observable.

## 3. Knowledge, freshness, and trust tests

- Stale topology snapshot is not treated as current.
- Expired binding is not used for authoritative execution.
- Withdrawal / revocation propagates within the declared bound.
- Revoked actor cannot continue using cached authority beyond permitted grace.
- Authenticated actor attempts action outside its trust scope.
- Compromised relay attempts to alter author identity or payload.
- Partial knowledge correctly yields uncertainty rather than fabricated global state.

## 4. Decision and heuristic tests

- Hard prohibition defeats a lower cost score.
- Infeasible candidates never enter preference ranking.
- Lexicographic comparator handles equal prefixes and missing dimensions.
- Partial-order incomparable candidates return an explicit tie / abstention.
- Multi-objective decision preserves Pareto-incomparable options.
- Tie-breaker is deterministic and recorded.
- Hysteresis prevents repeated switching around a noisy threshold.
- Heuristic confidence is not treated as calibrated probability without calibration evidence.
- Missing input is not silently converted to zero or false.
- Conflicting rules use the configured conflict strategy.
- Rule priority ties are detected and tested.
- Unknown rule operators fail closed with a diagnostic, not silent false that hides configuration errors.

## 5. Governance and autonomy tests

- L0 never executes an autonomous action.
- L1 may notify/log but cannot recommend or execute if profile forbids it.
- L2 emits recommendation without executing.
- L3 waits for approval and binds approval to exact action + parameters.
- L4 override/cancel window is enforced and auditable.
- L5 requires explicit high-assurance authorization and is unavailable by default.
- Delegation scope cannot exceed delegator's own authority.
- Revoked delegation blocks future execution.
- Approval for one candidate cannot be reused for a changed candidate.
- High-risk / irreversible action is escalated when required evidence or authority is missing.
- A human override is recorded without assuming it was correct.

## 6. Ethics and safety tests

- Policy conflict identifies the actual conflicting norms rather than selecting by an undocumented numeric score.
- Emergency exception is limited to its defined scope and duration.
- Advance instruction / consent status is considered where relevant.
- Least-intrusive viable alternative is compared.
- Third-party harm is considered, not only the decision-maker's benefit.
- Uncertainty and possible harms are exposed.
- No general rule silently overrides jurisdiction-specific legal requirements.
- Unresolved ethical conflict produces escalation rather than false certainty.

These are scenario tests for process integrity, not a claim that software can mechanically settle every ethical question.

## 7. Evidence grounding tests

- Missing check returns `UNKNOWN` or `NOT_APPLICABLE`, never a silent pass.
- Future-dated evidence is detected.
- Event time and acquisition time are not conflated.
- Source circularity is detected across multi-hop citations.
- Numeric units are normalized before comparison.
- Zero baseline and negative values are handled correctly.
- Jurisdiction and entity identity mismatch are detected.
- Causation is not inferred from temporal sequence alone.
- Contradictory evidence is preserved and surfaced.
- Primary-source status does not automatically imply reliability.
- Configured freshness windows vary by fact type and domain.
- Grounding score cannot compensate for a critical failed check.

## 8. Learning and precedent tests

- Extractor reads only observed fields, not inferred / model-generated values.
- Missing critical fingerprint dimension blocks promotion.
- No outcome evidence blocks outcome-based precedent learning.
- Adversarial counterexample blocks or qualifies promotion.
- Rejected candidates remain queryable as unproven observations.
- Promotion stores source IDs, versions, and rationale.
- Precedent correction creates a superseding version; it does not rewrite history.
- Similarity search does not turn correlation into causation.
- Learned patterns are evaluated for drift and domain mismatch.
- A model's own prior output cannot serve as independent validation.

## 9. Execution reliability tests

- Duplicate delivery does not duplicate non-idempotent action.
- Timeout after external side effect is reconciled safely.
- Retry respects idempotency key and deadline.
- Partial multi-step execution invokes declared compensation / saga behavior.
- Failed compensation leaves explicit partial-failure state.
- Policy and authorization are rechecked at execution boundary.
- Expired approval prevents execution.
- Execution failure does not falsely commit lifecycle transition.

## 10. Observability and audit tests

Every material decision and transition should answer:
1. What was the input and its provenance?
2. What state and version were read?
3. Which rules, heuristics, policies, constraints, and objectives applied?
4. Which candidates were rejected and why?
5. Who or what authorized the action?
6. What was executed, retried, compensated, or left incomplete?
7. What changed in the resulting state?
8. What evidence or outcome could cause reconsideration?

Test that the trace is append-only, correlated across components, privacy-scoped, and reconstructable from stored versions.

## 11. Property-based and model-based testing

Beyond example tests, generate event sequences and assert invariants:

- No illegal state transition.
- No cross-namespace identity leak.
- No unauthorized action.
- No hard-denied candidate selected.
- No duplicate side effect for one idempotency key.
- No tombstone resurrection without explicit restore policy.
- No loss of concurrent updates when preservation is promised.
- No promotion without required evidence gates.
- Replay of the same event log yields the same snapshot where deterministic replay is promised.

For each domain profile, maintain a small reference model and compare implementation traces against it. Use randomized event ordering, fault injection, partition simulation, and shrinking to minimize failing sequences.

## 12. Release gates

A capability is not production-ready merely because its document exists. Require:
- contract/schema validation;
- unit and property tests;
- concurrency and fault-injection tests where applicable;
- adversarial and abuse-case tests;
- security / privacy review;
- migration and backward-compatibility tests;
- documented limitations and known failure modes;
- reproducible examples and trace fixtures.

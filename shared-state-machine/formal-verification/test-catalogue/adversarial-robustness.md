# Adversarial and Robustness Tests

**IDs:** AD-001–AD-012

| ID | Test | Required evidence |
|---|---|---|
| AD-001 | Malformed event | Invalid structure is rejected before mutation. |
| AD-002 | Unknown event type | Explicit reject/ignore/quarantine policy; no accidental transition. |
| AD-003 | Forged actor | Actor identity is derived from authenticated context, not untrusted event fields. |
| AD-004 | Forged evidence | Untrusted or nonexistent evidence references cannot satisfy a requirement. |
| AD-005 | Duplicate reviewer | Repeated approval by one identity cannot satisfy distinct-reviewer quorum. |
| AD-006 | Obsolete authorization replay | Old grants cannot bypass current revocation/version rules. |
| AD-007 | Manipulated priority | Untrusted input cannot modify transition priority or selection policy. |
| AD-008 | Contradictory context injection | Validation and invariants block unsafe commit. |
| AD-009 | Oversized state space | Exploration halts at explicit resource bounds and returns INCONCLUSIVE/ERROR. |
| AD-010 | Deep formula nesting | Parser/evaluator enforces depth and node-count limits. |
| AD-011 | Malicious formula structure | Only the declared data grammar is accepted; no dynamic code execution. |
| AD-012 | Partial persistence failure | No false success; atomicity or reconciliation result is explicit. |

## Test method

Use adversarial fixtures at trust boundaries: malformed serialization, unexpected types, duplicate identifiers, stale versions, unauthorized fields, oversized structures, and injected conflicting context. Assert both the returned outcome and the absence of prohibited partial mutations.

## Resource safety

Set explicit limits for formula nodes/depth, number of atoms, valuations, reachable states, transition expansions, event size, and execution time. Resource exhaustion is not a proof of safety; it is INCONCLUSIVE or ERROR with the bound recorded.


The bounded evaluators also cap propositional atom count, finite-domain member count, predicate fact count, formula depth, and total evaluation steps to avoid uncontrolled exhaustive work.

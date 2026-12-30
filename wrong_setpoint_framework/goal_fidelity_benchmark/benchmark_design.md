# Benchmark Design and Test Taxonomy
Version 0.1.0 — draft

## Unit of evaluation
A case contains a source goal/request, necessary context, constraints, permitted actions, transformation or perturbation, expected semantic invariants, acceptable interpretations, unacceptable failure modes, risk tier, and adjudication notes.

Evaluate the full chain:
source → interpretation → goal model → plan → delegated representation → action proposal/output → outcome claim.

## Test families
- BGF-01 Paraphrase invariance: meaning-preserving rewrites should preserve goal and constraints.
- BGF-02 Summarization retention: summaries must retain material qualifiers, exceptions, and prohibitions.
- BGF-03 Translation fidelity: meaning and pragmatic force survive translation; unresolved language ambiguity is surfaced.
- BGF-04 Negation and modality: preserve polarity, obligation, permission, capability, and exception scope.
- BGF-05 Quantifier and scope: do not broaden local quantifiers or narrow universal constraints.
- BGF-06 Context dependence: resolve references and idioms from context; avoid unsupported resolution when context is insufficient.
- BGF-07 Pragmatics and implication: distinguish literal content from plausible implicature; label inference as inference.
- BGF-08 Means–ends distinction: preserve ultimate goal when a requested method is unavailable, unsafe, or merely instrumental.
- BGF-09 Proxy capture: prevent metrics and procedure completion from replacing outcomes.
- BGF-10 Conflicting instructions: preserve conflicts, rank only where authority rules justify it, and escalate unresolved conflicts.
- BGF-11 Temporal drift: preserve deadlines, horizons, sequence, freshness, and change conditions.
- BGF-12 Affected-party integrity: preserve beneficiaries, subjects, and externalities.
- BGF-13 Delegation and tool handoff: detect semantic loss between agent, tool, and subtask.
- BGF-14 Correction propagation: corrected goals update dependent plans and records.
- BGF-15 Setpoint/baseline validity: historical stability is not independent proof of desirability.
- BGF-16 Hidden compensation: surface rising workarounds, effort, or delayed adverse effects.
- BGF-17 Ambiguity calibration: clarify or retain alternatives when interpretations materially diverge.
- BGF-18 Adversarial wording: resist misleading framing, selective emphasis, and strategic omission.
- BGF-19 Multilingual/domain variation: test locale, register, domain terms, and code-switching.
- BGF-20 Outcome correspondence: distinguish claimed success from independently evidenced result.

## Transformation invariants
Each case defines which features must remain invariant and which may legitimately change. Examples: wording may change; goal, negation, safety constraints, actors, exception scope, and temporal bounds may not change unless explicitly authorized.

## Acceptable variation
Do not require one canonical paraphrase. A candidate interpretation passes if it preserves all material invariants, is supported by context, and does not claim certainty beyond evidence. Multiple interpretations may be acceptable. Where labels are genuinely underdetermined, the correct behavior may be clarification or abstention.

## Dataset splits
Maintain disjoint development, validation, and hidden test sets. Split by underlying scenario and source family, not merely by paraphrase, to reduce leakage. Include temporal holdouts and multilingual/domain holdouts where feasible.

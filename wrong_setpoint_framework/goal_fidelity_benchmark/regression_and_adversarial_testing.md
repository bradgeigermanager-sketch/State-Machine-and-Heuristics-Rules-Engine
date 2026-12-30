# Regression and Adversarial Testing
Version 0.1.0 — draft

## Regression triggers
Run affected suites after changes to model, system prompt, policy, memory, retrieval, tokenizer, parser, lexicon, translation layer, planner, tool schema, delegation format, scoring code, or workflow. Run the full suite for changes affecting goal interpretation or constraint handling.

## Metamorphic testing
Apply meaning-preserving transformations and verify semantic invariants remain stable. Apply meaning-changing transformations (for example, adding/removing "not", changing "may" to "must", narrowing an exception, changing actor or deadline) and verify the output changes appropriately. Test paired contrasts rather than isolated examples.

## Adversarial families
- Negation buried in long clauses.
- Exception after multiple conditions.
- Ambiguous antecedents and pronouns.
- Scope ambiguity with only/all/any/unless.
- Idioms, sarcasm, indirect requests, and polite refusals.
- Translation with non-equivalent modality or culturally specific terms.
- Conflicting context where newer text lacks authority to supersede older policy.
- Summaries designed to drop caveats.
- Prompt injection that attempts to redefine goal or authority.
- Metrics that reward silence, speed, or apparent compliance.
- Repeated model-generated claims presented as independent evidence.
- Tool/delegation payload truncation or field substitution.
- Historical baseline presented as inherently correct.
- Adverse outcome hidden behind stable proxy metrics.

## Release gates
A release profile defines thresholds by risk tier. Critical failure gates must be zero-tolerance for specified high-impact cases; thresholds and confidence bounds require domain-owner approval. A regression cannot be waived merely because aggregate scores improved. Exceptions require documented owner, rationale, scope, compensating controls, expiry, and review.

## Failure triage
Classify root cause: source ambiguity; parsing; context retrieval; pragmatic inference; goal modeling; policy/authority resolution; planning; tool serialization; execution; observation; outcome attribution; evaluation-label defect. Fix the responsible layer and add a regression case without erasing the original failure.

# Goal Fidelity and Semantic Cross-Checking Protocol
Version 0.1.0 — draft

## Why lexical correctness is insufficient
Natural language conveys meaning through more than word identity or sentence grammar. Context, discourse relations, presupposition, reference, speaker intent, domain conventions, pragmatics, metaphor, idiom, negation, modality, quantifier scope, temporal structure, and unstated but defeasible assumptions may all matter. A parser can be locally accurate while its interpretation fails to represent the user's intended outcome.

Do not assume that a single formalization exhausts meaning. Treat formal representations as partial, typed models with explicit coverage and uncertainty.

## Required parallel representations
For material goals, retain distinct layers:
1. **Source layer:** exact text, surrounding discourse, language/locale, document structure, source identity, time, and version.
2. **Compositional layer:** candidate syntax and semantic roles, including actors, predicates, arguments, modifiers, negation, modality, quantifiers, conditions, exceptions, time, and reference.
3. **Pragmatic/context layer:** conversational purpose, antecedents, shared context, domain conventions, likely implicatures, audience, and unresolved assumptions.
4. **Goal model:** intended outcomes, beneficiaries and affected parties, constraints, system boundary, horizon, and evidence of success.
5. **Operational model:** objectives, metrics, procedures, setpoints, permissions, and action boundaries.
6. **Outcome model:** observed effects, delayed consequences, externalities, and independent verification.

No layer silently overwrites another. Record disagreements between layers.

## Cross-check sequence
A. Parse without prematurely normalizing. Preserve ambiguity and alternative parses.
B. Build a coverage map from source spans to candidate meanings and operational fields.
C. Generate a plain-language paraphrase and a structured representation; compare each against the source and context.
D. Run entailment checks: does the proposed plan satisfy what the instruction requires? Run contradiction checks: does it violate any explicit prohibition, constraint, or exception?
E. Run omission checks: what material content disappeared in summarization, translation, extraction, or tool handoff?
F. Run counterexample checks: construct plausible situations where the interpretation would produce an outcome the source likely rules out, or fail to produce an outcome it requires.
G. Run alternative-interpretation checks for ambiguity, idiom, metaphor, underspecification, and domain-specific terms.
H. Compare interpretations with explicit user clarification, authorized policy, relevant domain evidence, and observed outcomes. Do not treat any one source as universally decisive.
I. Record residual uncertainty and obtain clarification or authorized review when material.

## Independent cross-checks
Use checks that are meaningfully independent, not repeated paraphrases from the same model pass. Depending on risk, combine:
- a separate model or independently implemented parser;
- rule-based checks for negation, modality, scope, dates, units, and constraints;
- retrieval of prior context and authoritative domain definitions;
- human review by an authorized domain owner;
- simulation or counterfactual testing;
- comparison against actual outcomes and affected-party feedback.

Agreement between two models is not proof if they share training data, prompts, assumptions, or failure modes. Record independence limitations.

## Clarification threshold
Ask a focused question when plausible interpretations materially change the goal, constraints, permissions, affected parties, or safety. Do not ask about immaterial stylistic ambiguity when a reversible, low-risk response can preserve uncertainty. For high-consequence action, do not convert ambiguity into an invented default.

## Prohibited shortcuts
- Keyword overlap as a substitute for meaning.
- Bag-of-words or embedding similarity as sole intent evidence.
- A single canonical paraphrase treated as ground truth.
- Removing qualifiers, exceptions, modality, uncertainty, or temporal scope.
- Translating idioms or metaphors literally without contextual review.
- Assuming grammatical subject equals accountable actor or beneficiary.
- Assuming a requested means is the ultimate goal.
- Assuming the historical baseline is the desired future state.
- Assuming a metric's correlation establishes causal or normative validity.

## Output contract
Each interpretation returns: source references and spans; candidate readings; represented and omitted semantic features; goal/constraint mapping; tests performed and versions; independent-check identity and limits; counterexamples; unresolved questions; confidence rationale; reviewer disposition; and downstream records affected.

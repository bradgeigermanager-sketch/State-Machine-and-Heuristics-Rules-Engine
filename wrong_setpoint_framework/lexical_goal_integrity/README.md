# Lexical Goal Integrity
Version 0.1.0 — draft specification

## Purpose
Analyze goal and rule language for operational meaning, ambiguity, logical structure, hidden assumptions, and traceability. This is not spell-checking and must not reduce meaning to keyword matches.

## Questions
1. What does the source literally state?
2. What are its plausible compositional interpretations?
3. What remains ambiguous or underspecified?
4. Which actors, actions, objects, conditions, exceptions, time bounds, and affected parties are implicated?
5. Is the goal distinguishable from its chosen method, metric, or proxy?
6. Can each interpretation be traced to evidence without replacing the original wording?

## Pipeline
1. Preserve exact source text, context, version, location, and provenance.
2. Identify predicates, actors, objects, modifiers, quantifiers, negation, modality, conditionals, exceptions, comparisons, and temporal expressions.
3. Analyze semantic roles and scope.
4. Separate obligation, prohibition, recommendation, permission, capability, and factual possibility.
5. Test completeness, means–ends separation, proxy validity, contradictions, and assumptions.
6. Cross-reference parent goals, constraints, policies, procedures, and versions.
7. Record findings, uncertainty, alternatives, and reviewer disposition.

## Safeguards
A flagged word is a review trigger, not proof of defect. Do not infer intent from wording alone. Preserve multiple plausible readings when unresolved. Never silently remove qualifiers, negation, exceptions, or uncertainty. Machine paraphrases are interpretations, not replacements. A clear goal may still be factually mistaken, unauthorized, unsafe, or misaligned.

## Documents
- lexical_taxonomy.md
- modality_and_negation.md
- ambiguity_and_scope.md
- hidden_assumptions.md
- goal_completeness.md
- lexical_test_registry.md

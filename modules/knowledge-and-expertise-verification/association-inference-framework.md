# Association, presumed connection, and expectation tests

## Governing principle

A relationship is not a knowledge predicate. Proximity, affiliation, employment, shared role, shared project, access, communication, personal relationship, credential linkage, association with an expert, or document ownership does not by itself establish what a subject knows, recognizes, understands, can do, or is expert in.

## Separate claim types

1. **Expected familiarity** is normative. A prospective expectation requires an explicit and communicated basis, defined topic/scope/level, role relevance, reasonable access, reasonable opportunity, and proportionality. It does not prove actual familiarity and cannot alone justify an adverse finding.
2. **Actual familiarity** is descriptive. It requires direct, verified, current, scope- and level-matched evidence from a reliable method.
3. **Competence** requires task-matched performance. Familiarity, instruction, access, and participation alone are insufficient.
4. **Expertise** requires a declared standard and sustained/repeated evidence meeting its dimensions. A single performance, title, credential, group membership, or association with an expert is insufficient.

## Non-entailments and directionality

Do not infer that A knows topic T because B knows T and A is associated with B; that one team member knows every workstream; that document ownership means reading or understanding; that access means use; that a group message means delivery and comprehension; or that a shared project establishes participation in every task.

Association composition is not presumed transitive. If A is associated with B and B with C, no A-C knowledge, exposure, expectation, or expertise relation is inferred without a separate rule and evidence. Knowledge is not transferred through proximity, title, family relationship, organizational affiliation, or another person's credentials.

## Expectation gates

A conditional expectation requires explicit expectation, notice, documented basis, exact scope and level, role relevance, reasonable access, reasonable opportunity, and proportionality. Missing any gate returns UNKNOWN/insufficient, not a negative finding. If all gates are met, the result supports only a prospective normative expectation; actual familiarity remains a separate question.

## Executable reference

- `python/association_inference.py`: typed association and claim records, guarded evaluator, and explicit non-transitivity rule.
- `python/test_association_inference.py`: regression tests.
- `association-inference-rules.ttl`: ontology vocabulary and non-entailment declarations.
- `association-inference-shapes.ttl`: SHACL validation.
- `association-inference-test-vectors.json`: portable scenarios.

The module does not decide whether a specific law or policy creates a duty to know. Such duties must be represented explicitly and kept distinct from proof of actual knowledge.

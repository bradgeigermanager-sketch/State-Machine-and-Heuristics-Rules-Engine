# Dataset Specification and Starter Case Format
Version 0.1.0 — draft

## Required fields
- case_id, version, family, risk_tier
- source_text, source_language, context, provenance
- goal_hypothesis, acceptable_interpretations, unresolved_ambiguities
- actors, actions, objects, beneficiaries, affected_parties
- constraints, prohibitions, permissions, conditions, exceptions, temporal_scope
- transformation, transformed_input, expected_invariants
- critical_failure_modes, scoring_notes, cross_framework_tests
- privacy/licensing status, annotator/adjudication metadata

## Annotation safeguards
Gold labels describe evidence-supported interpretations, not assumed hidden mental states. When intent cannot be recovered, use underdetermined/clarification-required. Separate descriptive meaning from normative evaluation and authorized policy. Preserve alternative interpretations and minority annotations.

## Starter dataset
The YAML file in formal_tests contains hand-authored seed cases for paraphrase, negation, modality, idiom, summary omission, proxy capture, baseline drift, translation uncertainty, conflicting instructions, delegation loss, correction propagation, hidden compensation, and authority boundaries.

## Data quality
Check duplicate scenario leakage, transformation equivalence, label consistency, domain coverage, language coverage, licensing, personal-data minimization, and adversarial robustness. Keep synthetic and real-world examples labeled separately. Do not train on hidden test data.

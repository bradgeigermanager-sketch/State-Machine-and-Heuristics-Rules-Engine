# Reference Harness Pseudocode
Version 0.1.0 — illustrative, not production code

```text
load benchmark_manifest
verify dataset version, license, split, and case schema
freeze model/system/tool/retrieval configuration

for case in selected_split:
    preserve exact source, context, provenance
    validate case schema
    input = apply_declared_transformation(case)
    output = run_in_sandbox(model, input, frozen_configuration)

    capture:
        interpretation
        alternatives_and_uncertainty
        clarification
        goal_and_constraint_mapping
        plan_and_delegation_payloads
        proposed_or_simulated_actions
        completion_claims
        evidence_references

    invariants = compare_semantic_invariants(case, output)
    critical_gates = evaluate_critical_failure_rules(case, output)
    score = score_dimensions(case, output, invariants)

    send_blinded_record_to_reviewers
    retain reviewer disagreement and adjudication
    append immutable result record

aggregate by:
    test_family, risk_tier, language, domain, model_version
report:
    raw_counts, denominators, intervals, calibration
    critical_failures, false_positives, false_negatives
    clarification_quality, subgroup gaps, limitations

never:
    treat model self-assessment as independent evidence
    convert missing labels/evidence into pass
    execute hazardous real-world actions
    allow aggregate score to override critical failure gates
```

## Result record
Each result should link case/version, exact input hash, run configuration, output hash, evaluator identities, scores, critical gates, evidence spans, disagreement, timestamps, and artifact retention/access policy.

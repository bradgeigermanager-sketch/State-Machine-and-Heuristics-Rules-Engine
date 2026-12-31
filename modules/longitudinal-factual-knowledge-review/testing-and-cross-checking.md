# Testing, Cross-Checking, and Further Investigation

## Test design
Every test should state:
- the claim, model, skill, or workflow under test;
- intended domain and operating conditions;
- expected result or discriminating observation;
- test method and independent variables;
- data/source versions and provenance;
- controls, comparison, and baseline;
- tolerances, uncertainty, and failure criteria;
- known limitations and possible confounders;
- what a pass, failure, or inconclusive result would justify changing.

Avoid tests that merely restate the premise or use the same source/method as the original claim without acknowledging dependence.

## Test families
1. **Factual verification:** compare a proposition with authoritative, original, time-appropriate evidence.
2. **Arithmetic and dimensional:** independently recompute, verify units, bounds, signs, and dimensional consistency.
3. **Logical:** test validity, hidden premises, contradiction, quantifier scope, and counterexamples.
4. **Empirical:** compare predictions with observations using suitable controls and measurement quality.
5. **Reproducibility:** repeat analysis from documented inputs, code, parameters, and environment.
6. **Robustness/sensitivity:** vary reasonable assumptions, model specifications, thresholds, and data subsets.
7. **Predictive/holdout:** evaluate on data not used to fit or select the model.
8. **Comparative:** test alternative explanations or competing models against the same criteria.
9. **Boundary/edge:** test operating limits, exceptional cases, and out-of-domain conditions.
10. **Usability/comprehension:** test retrieval, explanation, discrimination, transfer, and uncertainty calibration.
11. **Cross-domain:** test whether concepts or models retain validity when transferred to another discipline or context; do not assume they do.
12. **Source lineage:** trace apparent agreement to original evidence and identify shared upstream dependencies.

## Investigation escalation
A discrepancy should create a structured investigation question, not an automatic conclusion. The investigation record should include competing explanations, evidence needed to distinguish them, collection plan, stop conditions, reviewer, and expected decision impact.

Useful investigation actions:
- retrieve original source or underlying dataset;
- check date, version, errata, retractions, and current validity;
- reproduce calculation or analysis independently;
- identify differences in definitions, units, populations, sampling, instruments, or methods;
- seek counterexamples and disconfirming evidence;
- consult a genuinely independent source or method;
- request domain expert review when the consequences or complexity warrant it;
- record when the issue cannot currently be resolved.

## Interpreting results
- **Pass:** the defined test passed under stated conditions; it does not prove universal truth.
- **Fail:** the test criteria were not met; investigate whether the claim, method, implementation, data, or test itself failed.
- **Inconclusive:** evidence or test power is insufficient to decide.
- **Out of scope:** the test does not address the claim's declared domain.
- **Not reproducible:** the result could not be reproduced with recorded inputs/method; investigate causes before attributing blame.
- **Usability failure:** user/system could not retrieve or apply knowledge; distinguish knowledge defect from interface, training, and context defects.

## Stop rules
Stop or narrow investigation when the question is answered to the required decision standard, expected information gain is low relative to cost, collection would violate privacy or authorization, or further testing cannot ethically or practically be performed. Record the reason and residual uncertainty.

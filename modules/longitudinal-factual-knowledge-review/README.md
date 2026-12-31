# Longitudinal Factual Knowledge and Scientific Understanding Review

## Purpose
A repeatable, evidence-provenance-aware system for testing whether factual information, explanations, models, methods, and generalized scientific understandings remain accurate, useful, reproducible, and appropriately bounded over time.

This is not merely a fact-checking queue. It reviews:
- individual factual claims and their supporting evidence;
- explanations, causal models, hypotheses, theories, and scientific generalizations;
- definitions, taxonomies, measurements, equations, assumptions, and operational procedures;
- the ability to retrieve, interpret, apply, test, and communicate knowledge correctly;
- relationships and dependencies among claims, datasets, models, conclusions, and decisions.

## Core distinctions
1. **Claim truth/status:** what is asserted and what evidence supports or contradicts it.
2. **Knowledge confidence:** how strongly the available evidence warrants the claim within a stated scope.
3. **Model adequacy:** whether an explanation or model predicts, explains, or supports decisions within its declared domain.
4. **Operational usability:** whether a person or system can apply the information correctly for its intended task.
5. **Retrieval/accessibility:** whether the information can be found, parsed, understood, and traced to sources.
6. **Instructional understanding:** whether users can explain, transfer, and apply the concept beyond memorized wording.
7. **Decision suitability:** whether the information is sufficient for a particular decision, given its stakes and uncertainty.

These dimensions can diverge. A correct fact can be inaccessible; a useful model can be incomplete; a reproducible result can be misinterpreted; a widely accepted explanation can have unresolved assumptions.

## Review initiation modes
- **Cyclic:** recurring system pass over due claims, dependencies, stale evidence, open contradictions, and review candidates.
- **Periodic:** planned reassessment of a defined knowledge area, model, dataset, or claim set.
- **Incidental:** a review initiated by a relevant new observation, error, anomaly, failed prediction, correction, or question.
- **Coincidental observation:** relevant information encountered during another legitimate activity; may create a narrow review candidate, not authority for unrelated data collection.
- **Event-triggered:** publication of new evidence, replication failure, measurement revision, source correction, methodological change, standards update, or domain event.
- **Expiry-triggered:** review when evidence, guidance, or an operational fact reaches a declared validity limit.
- **Use-triggered:** review because information is being applied in a new context, relied upon for a consequential decision, repeatedly misunderstood, or found difficult to use.
- **Cross-check-triggered:** review because another independent source, method, dataset, discipline, calculation, or observation produces a discrepancy or useful corroboration.
- **Deep synthesis:** planned broader review of a field, theory, taxonomy, or body of knowledge.

## Why review is needed
At least these distinct reasons can justify review:
- prevent stale or superseded information from being treated as current;
- test whether users can correctly retrieve and apply information;
- detect hidden assumptions, ambiguous definitions, scope drift, and category errors;
- compare independent sources and methods;
- investigate contradictions, anomalies, and failed predictions;
- identify missing evidence, uncertainty, and unsupported generalization;
- check reproducibility, calculations, code, instruments, and data transformations;
- evaluate whether an explanation remains useful under new conditions;
- detect changes in standards, measurement methods, terminology, or consensus;
- improve accessibility, clarity, and practical usability without changing factual meaning;
- identify when a question requires additional research rather than a confident answer.

## Review lifecycle
1. **Define the review question.** State what is being checked, why now, intended use, stakes, and what result would change a decision.
2. **Scope the knowledge object.** Identify claims, definitions, models, datasets, methods, versions, dependencies, domain, population, conditions, and time bounds.
3. **Recover history.** Retrieve prior assessments, source versions, evidence lineages, corrections, known limitations, test results, and open questions.
4. **Check currency.** Determine whether the claim is time-sensitive, stable, superseded, or condition-dependent; identify the relevant date of validity.
5. **Check provenance.** Trace primary sources, original observations, transformations, citations, and common upstream dependencies.
6. **Cross-check.** Compare genuinely independent sources and, where appropriate, independent methods, datasets, calculations, experiments, or expert interpretations.
7. **Test use and understanding.** Apply the knowledge to representative examples, edge cases, novel cases, and realistic workflows. Distinguish recall from comprehension and transfer.
8. **Investigate discrepancies.** Search for explanations, counterevidence, measurement error, confounding, selection effects, version changes, and scope mismatch.
9. **Evaluate scientific quality.** Check operational definitions, study design, sample, controls, uncertainty, statistical assumptions, causal identification, reproducibility, external validity, and alternative explanations as applicable.
10. **Assign a scoped outcome.** Preserve what is supported, uncertain, contradicted, out of date, or not yet investigated.
11. **Update dependents.** Identify affected summaries, lessons, workflows, decisions, datasets, and derived claims; do not silently rewrite historical records.
12. **Set next review.** Record cadence, event triggers, expiry, unresolved questions, and review owner.

## Cross-checking and investigation
Cross-checks should be chosen for the question, not performed as a ritual. Possible methods include:
- source-to-source comparison, prioritizing original sources and independent provenance;
- independent calculation or derivation;
- dimensional, unit, range, and boundary checks;
- replication or reproduction using the same data and method;
- robustness checks with alternative reasonable assumptions;
- triangulation across methods or disciplines;
- prediction against held-out or subsequently observed data;
- adversarial examples and counterexample search;
- historical comparison and temporal consistency;
- expert review with disclosed scope and conflicts;
- practical application and user comprehension testing.

Agreement is not automatically independent corroboration. Multiple sources may copy one origin, share a dataset, or rely on the same assumptions. Disagreement is not automatically proof that all sources are unreliable; locate the precise point of divergence.

## Scientific reasoning safeguards
- Distinguish observation, measurement, data, inference, hypothesis, model, theory, consensus, and value judgment.
- Do not equate absence of evidence with evidence of absence unless the test had adequate power and coverage.
- Correlation, temporal order, and predictive association alone do not establish causation.
- State uncertainty, measurement error, assumptions, confounders, limitations, and scope.
- Separate statistical significance, effect size, practical importance, and causal confidence.
- Do not treat a single study, expert, institution, or majority vote as infallible.
- Do not create false balance where evidence quality is materially asymmetric.
- Preserve minority findings and unresolved disputes proportionately to their evidential merit.
- Do not treat model failure outside its declared domain as proof it fails inside the domain.
- Do not protect a favored explanation by moving goalposts after observing results.
- Record negative results, failed replications, null findings, and inconclusive tests.
- Update confidence in proportion to the evidence; avoid binary true/false treatment for claims whose support is graded or conditional.

## Usability and understanding tests
Test more than whether a user can repeat a definition:
- retrieval: can the relevant knowledge be located and its provenance opened?
- explanation: can the user explain it in their own words without changing its meaning?
- discrimination: can they distinguish it from nearby or commonly confused concepts?
- application: can they solve a representative problem?
- transfer: can they apply it to a new but structurally related case?
- boundary recognition: can they identify where it does not apply?
- uncertainty calibration: can they state what is known, unknown, and assumed?
- error detection: can they identify a flawed argument, calculation, or source?
- update behavior: can they incorporate a correction without retaining the obsolete claim?
- communication: can they convey the result with appropriate qualification?

A failed usability test may indicate unclear presentation, poor retrieval, inadequate instruction, missing prerequisite knowledge, or a flawed underlying concept. Do not automatically infer that the factual claim itself is false.

## Outcomes
- supported_current_within_scope
- supported_but_scope_limited
- strengthened_by_new_evidence
- confidence_revised_up
- confidence_revised_down
- contradicted_or_disconfirmed
- superseded_or_outdated
- unresolved_disagreement
- insufficient_evidence
- reproducibility_concern
- model_or_method_limited
- definition_or_scope_ambiguous
- usability_or_retrieval_failure
- application_error_detected
- further_investigation_required
- no_material_change_with_rationale

## Knowledge change management
Use immutable versions for claims, evidence records, model descriptions, methods, and review outcomes. A correction creates a successor version and explicit links to affected dependents. Keep original publication date, observation date, retrieval date, validity period, and review date distinct. Never silently replace a historically accurate statement with a newer statement without preserving temporal context.

## Governance
Apply domain-appropriate review expertise, conflicts-of-interest disclosure, reproducible records, privacy and lawful access controls, and proportionate review depth. High-impact scientific, safety, legal, or medical applications require domain-qualified review. Automated systems can surface anomalies and execute deterministic checks, but must not fabricate sources or present unverified conclusions as established facts.

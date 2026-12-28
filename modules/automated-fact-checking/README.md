# Automated Fact-Checking and Initial Likelihood Assessment

**Status:** Draft module, version 1.0.0

## Purpose
Turn a clearly stated, atomic, time-bounded factual claim into an auditable research plan, collect balanced evidence, evaluate source and evidence quality, and report a calibrated conclusion. The initial likelihood portion is provisional and must not be mistaken for a fact-check verdict.

## Pipeline stages
1. Capture exact wording, claimant/source, date, context, and original communication.
2. Normalize and atomize: identify subject, predicate, object, quantifier, modality, geography, time interval, units, and implied comparisons. Split compound claims without changing meaning.
3. Classify checkability: factual, causal, predictive, normative/opinion, ambiguous, unverifiable with available sources, or mixed.
4. Define reference class and baseline: identify population, time period, and operational definitions. Record a base rate only when a defensible source or dataset exists.
5. Initial likelihood estimate: record a prior probability or interval only when the reference class and baseline support it. Otherwise return UNQUANTIFIED_PRIOR; do not invent a percentage.
6. Generate balanced research queries: primary evidence, independent corroboration, counterevidence, corrections, methodological criticism, and relevant context. Set query budget and date range.
7. Collect evidence with URL/ID, publisher/author, publication and retrieval times, primary/secondary status, source lineage, methodology, claim scope, and support/contradiction/context classification.
8. Assess directness, competence, transparency, methods, independence, recency, representativeness, uncertainty, and alternative explanations. Repeated syndication is one lineage, not independent corroboration.
9. Update likelihood only with defensible likelihood ratios or a validated model. Never assign arbitrary numerical weights to source reputation or search-result counts.
10. Report supported, contradicted, mixed, insufficient evidence, or not checkable. Preserve disagreements and limitations.
11. Reopen when sources are corrected, new evidence appears, definitions change, or the claim's time scope expires.

## Initial likelihood: required semantics
The initial estimate is a prior, not a finding about whether the claim is true. It is recorded separately from the evidence-updated assessment.

A defensible prior requires an operationally defined claim and reference class; a suitable base-rate source; matching population, time, geography, and measurement definitions; known sampling limitations; and an uncertainty interval or an explanation for omitting one.

If these requirements are absent, output UNQUANTIFIED_PRIOR—not 50%, not intuitive model confidence, and not a fabricated probability.

### Bayesian update
prior_odds = prior_probability / (1 - prior_probability)
posterior_odds = prior_odds * product(independent_likelihood_ratios)
posterior_probability = posterior_odds / (1 + posterior_odds)

Use likelihood ratios greater than 1 for evidence more likely when the claim is true, and between 0 and 1 for evidence more likely when it is false. Values must be justified by a study, validated model, or explicit expert elicitation with provenance. Do not multiply dependent evidence as if independent. If dependence cannot be modeled, conservatively treat correlated sources as one evidence group.

If a defensible numeric update is unavailable, retain the prior as a prior and report a qualitative evidence assessment without fabricating a posterior.

## Verdict vocabulary
- SUPPORTED: strong, relevant evidence supports the precisely scoped claim; material counterevidence has been addressed.
- CONTRADICTED: strong, relevant evidence contradicts the precisely scoped claim; material supporting evidence has been addressed.
- MIXED: credible evidence materially supports and contradicts aspects or interpretations.
- INSUFFICIENT_EVIDENCE: evidence is too limited, indirect, stale, or low quality to resolve the claim.
- NOT_CHECKABLE: claim is normative, too vague, not falsifiable, or lacks an operational definition.
- OUT_OF_SCOPE: research is not authorized or appropriate.

These are evidence assessments, not declarations of absolute truth. Numeric probability is optional and only allowed when calibrated.

## Mandatory guardrails
- Absence of evidence is not automatically evidence of absence.
- No search results do not establish that a claim is false.
- Source reputation, identity, or authentication does not independently establish claim truth.
- A primary source can be incomplete, self-interested, mistaken, or misinterpreted.
- Several articles repeating one wire report or press release are not independent corroboration.
- Evidence must match the claim's time, geography, population, denominator, and definitions.
- Correlation, temporal sequence, or geographic proximity alone does not establish causation.
- Predictions must be evaluated against their stated forecast horizon and conditions.
- Correcting one subclaim does not automatically settle a compound claim.
- Uncertainty and unresolved contradiction must remain visible.
- High-impact claims require human review before consequential reliance.
- No autonomous penalties, culpability labels, or adverse eligibility, employment, credit, health, or legal decisions.

## Use and non-use
Use for factual claims that can be operationalized and checked against public or authorized sources. Do not convert opinions, satire, rhetorical language, speculative motives, or ambiguous wording into supposedly objective true/false judgments. A likelihood estimate is not a substitute for source review, calibrated statistical analysis, or domain expertise.

## Output record
Preserve exact claim; atomic subclaims; claim type; scope; prior and basis (or unquantified status); search plan; positive and negative evidence; source lineages; independence/dependence notes; limitations; update method; verdict; human-review status; and reassessment triggers.

The reference implementation is connector-agnostic. It does not itself crawl the web or assert truth; a host must provide approved search, source capture, persistence, and review adapters.

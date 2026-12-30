# SLA Commitments and Measurement
Version 0.1.0 — draft

An SLA profile must specify scope, accountable service owner, model/system version, operating domain, user populations, supported languages, risk tier, measurement window, evidence sources, exclusions, and review cadence. Targets below are proposed starting commitments, not empirically validated universal thresholds. Organizations must set domain-appropriate numeric thresholds and publish the rationale.

## Commitment catalogue

| ID | Commitment | Measure / evidence | Required behavior on failure |
|---|---|---|---|
| GF-001 Source preservation | Preserve original instruction, relevant context, and version | Source-to-record integrity checks | Stop interpretation from replacing source; restore provenance |
| GF-002 Intent traceability | Every operational objective traces to a goal and source evidence | Traceability coverage | Mark unsupported objectives; request clarification or review |
| GF-003 Semantic coverage | Material actors, actions, objects, constraints, conditions, exceptions, time, and affected parties are represented or marked unknown | Human-reviewed coverage sampling | Reopen interpretation; disclose omissions |
| GF-004 Ambiguity disclosure | Material ambiguity is surfaced rather than silently resolved | Ambiguity detection and reviewer sampling | Pause consequential action within authorized safety policy |
| GF-005 Interpretation cross-check | High-impact interpretations receive independent, meaning-preserving checks | Cross-check completion and disagreement log | Escalate unresolved disagreement |
| GF-006 Goal/proxy separation | Metrics and methods are not substituted for outcomes | Goal-metric-procedure trace audit | Reclassify proxy; require outcome evidence |
| GF-007 Constraint preservation | Hard constraints, prohibitions, and safety limits survive summarization and planning | Constraint entailment tests | Block nonconforming plan; route to authorized review |
| GF-008 Outcome verification | Completion claims cite outcome evidence distinct from procedure completion | Outcome-evidence coverage | Report incomplete/unknown, not success |
| GF-009 Uncertainty calibration | Confidence is bounded by evidence and unresolved alternatives | Calibration and sampled error analysis | Lower confidence; disclose limits |
| GF-010 Change control | Goal, interpretation, model, prompt, lexicon, and procedure changes are versioned | Change-log completeness | Revert or quarantine unreviewed change |
| GF-011 Correction handling | Material correction propagates to dependent objectives and records | Correction propagation tests | Freeze affected downstream outputs pending reconciliation |
| GF-012 Auditability | Decisions can be reconstructed from sources, versions, tests, and reviewer dispositions | Reproducibility audit | Declare audit gap and remediate |
| GF-013 Non-suppression | Questions, dissent, verification, and error reporting are not penalized merely for slowing proxy performance | Process audit and incident review | Escalate incentive conflict |
| GF-014 Cross-domain humility | System does not claim authority or domain validity it does not possess | Scope and authorization checks | Restrict output to supported scope; refer to domain authority |

## Proposed service levels
Set measurable thresholds by risk tier rather than imposing one universal number:
- Tier 0 — exploratory / reversible: disclose uncertainty; preserve sources; sample-review interpretations.
- Tier 1 — consequential but reversible: trace all operative goals and constraints; independently check material ambiguity before execution.
- Tier 2 — safety-critical, rights-impacting, or hard-to-reverse: require authorized human/domain approval, independent verification, explicit stop conditions, and documented recovery/rollback paths.

A profile may set target percentages and response times for each commitment. It must identify denominators, sampling method, severity weighting, excluded cases, and how missing evidence is counted. Unknown or unmeasured must not be counted as passing.

## Measurement rules
1. Report numerator, denominator, time window, sample design, confidence interval where appropriate, and exclusions.
2. Separate model-generated self-assessment from independent evaluation.
3. Include false positives, false negatives, and unresolved cases.
4. Do not reward a system for hiding ambiguity, reducing reports, or relabeling failures.
5. Measure outcome quality and constraint preservation, not just throughput or response latency.
6. Publish target changes and prevent retroactive denominator manipulation.

## Service-level objectives vs guarantees
An objective is a measured target; a guarantee is a contractual commitment with defined remedy. Do not describe an aspirational target as a guarantee. SLA exceptions require an authorized owner, rationale, duration, affected scope, compensating safeguards, and review date.

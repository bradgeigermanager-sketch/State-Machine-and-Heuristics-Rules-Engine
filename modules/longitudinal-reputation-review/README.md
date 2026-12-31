# Longitudinal Reputation Review and Sentiment Monitoring

## Purpose
Specify a repeatable, auditable process for reviewing reputation factors, stakeholder sentiment, evidence quality, and related risks over time. Support scheduled cyclic reviews, periodic reviews, event-triggered incidental reviews, and coincidental observations that independently warrant reassessment.

This module complements integrated risk management and reputation propagation/verifiability. It does not create a universal reputation score or authorize indiscriminate monitoring.

## Concepts that must remain separate
- **Reputation factor:** scoped attribute or performance dimension being assessed (e.g. reliability in a defined role, product safety under a specified operating envelope, governance transparency).
- **Reputation assessment:** evidence-based, time-bounded evaluation of a factor.
- **Sentiment observation:** expressed opinion or attitude from a defined stakeholder/audience, channel, sample, and period.
- **Sentiment estimate:** method-based summary of observations, with sampling and uncertainty limitations.
- **Verifiability profile:** quality and accessibility of evidence, source lineage, independence, reproducibility, and correction history.
- **Risk state:** possible effect on objectives under uncertainty, with impacts, controls, owner, and residual risk.

A change in sentiment does not by itself establish a change in conduct or performance. A change in evidence quality can require reassessment even if sentiment is stable. Reputation can change without public sentiment changing, and vice versa.

## Review initiation modes
1. **Cyclic review:** recurring review loop that checks due items, control health, overdue reassessments, and changes since the previous cycle.
2. **Periodic review:** review at a declared interval for a defined factor, entity, or portfolio. Cadence is risk- and volatility-based, not one-size-fits-all.
3. **Incidental review:** initiated by a relevant event, report, incident, correction, new evidence, control failure, or stakeholder concern.
4. **Coincidental observation:** a relevant fact or signal encountered during another legitimate activity. It may create a review candidate but must not justify unrelated surveillance or scope expansion.
5. **Scheduled deep review:** a more comprehensive evaluation at a longer interval or governance milestone.
6. **Expiry/validity review:** triggered when a prior assessment reaches its stated validity limit.

Record the trigger, reason, scope, authorizing basis, and whether it was expected or unplanned. Multiple triggers may converge on one review; deduplicate without losing trigger provenance.

## Scope and factor selection
A review can concern one factor, several related factors, one entity, a defined cohort, a relationship, a product/system, or an overall portfolio. Define:
- subject and identity confidence;
- factor taxonomy and operational definition;
- domain, role, operating context, and time interval;
- stakeholders and intended use;
- evidence sources and lawful access basis;
- comparison baseline and relevant peer group, if justified;
- exclusions, unknowns, and review limits.

Do not compare unlike entities or populations without a defensible normalization method. Avoid expanding from a specific issue to a general character judgment.

## Review lifecycle
1. Determine whether the trigger is in scope, relevant, and authorized.
2. Select the minimum sufficient review scope and factor set.
3. Retrieve prior assessments, source lineages, corrections, disputes, and open risks.
4. Gather new evidence and sentiment observations under documented collection rules.
5. Separate first-hand evidence, independent corroboration, copied reports, opinions, and inferences.
6. Check identity, source integrity, representativeness, freshness, context, and counterevidence.
7. Compare with prior periods and a declared baseline; account for changes in collection method and audience composition.
8. Evaluate factor-specific reputation, sentiment distribution, verifiability, and risk separately.
9. Decide whether to maintain, qualify, revise, suspend, expire, or withdraw an assessment.
10. Assign proportionate preventive, corrective, communicative, or avoidant actions.
11. Propagate corrections to dependent summaries and notify authorized stakeholders as appropriate.
12. Record limitations, dissent, residual risk, next review date, and event triggers.

## Sentiment analysis rules
- Define whose sentiment is being measured; do not treat "the public" as a single homogeneous audience.
- Report distribution, intensity, topic, uncertainty, and change—not just an average.
- Preserve neutral, mixed, ambivalent, silent, and unknown responses; silence is not approval or disapproval.
- Separate spontaneous feedback, solicited surveys, complaints, ratings, media coverage, and organized campaigns.
- Identify bot-like, coordinated, duplicated, incentivized, or otherwise non-independent activity without assuming automation or coordination proves falsity.
- Account for sampling bias, platform demographics, language, geography where appropriate, time windows, and channel changes.
- Do not infer private beliefs or sensitive traits from indirect signals.
- Avoid individual-level sentiment profiling unless strictly necessary, lawful, proportionate, and specifically authorized; prefer aggregate analysis.
- Do not manipulate sentiment, manufacture consensus, suppress criticism, or optimize for engagement at the expense of accuracy.

## Temporal comparison
Maintain immutable snapshots and method versions. Compare:
- current period vs prior period;
- current period vs a stable, declared baseline;
- short-term movement vs longer-term trend;
- factor-specific change vs overall sentiment movement;
- evidence changes vs observation-volume changes;
- within-group changes vs changes in group composition.

Use seasonality, lag, structural breaks, collection changes, and uncertainty ranges where relevant. A single spike is a signal to investigate, not automatically a trend. A flat aggregate can conceal diverging subgroup experiences.

## Review outcomes
- no_material_change
- evidence_strengthened
- evidence_weakened
- sentiment_shift_detected
- factor_assessment_revised
- contested_or_divergent
- insufficient_evidence
- identity_or_scope_ambiguous
- stale_or_expired
- correction_required
- risk_escalated
- no_action_with_rationale

Sentiment shift and reputation-factor revision are independent outcomes and may both, either, or neither occur.

## Action principles
Prefer proportionate action directed at causes and preventable harm:
- avoid or pause unnecessary exposure;
- prevent recurrence through design, governance, training, maintenance, or process change;
- investigate and independently verify material claims;
- correct inaccurate records and downstream copies;
- communicate material facts, uncertainty, and remediation accurately;
- protect affected parties and legitimate reporting;
- monitor residual risk and verify remediation.

Do not retaliate against critics, suppress lawful reporting, dox, harass, manipulate reviews, create fake support, or use surveillance disproportionate to a legitimate purpose. Sometimes the correct action is to avoid amplifying an unverified claim while quietly preserving it for authorized review.

## Governance and safeguards
Use purpose limitation, data minimization, access controls, retention limits, privacy-preserving aggregation, role-based review, conflict-of-interest declarations, appeal/correction routes, and documented authorization. High-impact assessments require independent review. Do not publish a person-level reputation label from sentiment analytics.

See review-policy.md, metrics.md, review-record.schema.json, and test-vectors.json.

# Review Policy and Scheduling Rules

## Cadence selection
Choose cadence based on volatility, potential impact, exposure, evidence decay, control criticality, and cost of stale information. Record why the cadence is sufficient. Higher cadence is not inherently better if it produces noise, surveillance, or false alarms.

Illustrative cadence bands (not mandatory defaults):
- high-consequence / rapidly changing operational factors: continuous control monitoring plus frequent human review;
- material but moderately changing factors: monthly or quarterly review;
- stable, low-impact factors: semiannual or annual review;
- event-driven factors: immediate triage on defined triggers, followed by a scoped review.

The responsible owner must set actual intervals and thresholds for the domain.

## Trigger classes
**Time-based:** due date, expiry, recurring cycle, governance milestone.

**Event-based:** incident, near miss, material complaint, investigation outcome, audit finding, product/system failure, policy change, source compromise, legal change, remediation, correction, or new independent evidence.

**Signal-based:** statistically or operationally meaningful sentiment shift, unusual amplification, divergence between evidence and public narrative, increasing contradiction, or change in source independence.

**Incidental/coincidental:** relevant observation encountered in a separate legitimate workflow. Capture only the minimum necessary details, record context, and route through authorization. Do not create a general-purpose mandate to monitor people or unrelated communications.

## Triage
1. Is the observation relevant to a defined factor, entity, or risk?
2. Is the subject identity sufficiently resolved?
3. Is there a lawful and proportionate basis to retain or review it?
4. Is it new, independent, and material, or a duplicate/copy of known information?
5. Could immediate action be needed to prevent severe harm?
6. What is the narrowest review that can resolve the question?

If not relevant or authorized, do not expand collection. If uncertain, record a limited review candidate or abstain. If severe imminent harm is credible, use the applicable safety/incident escalation process rather than waiting for the next cycle.

## Review depth
- Level 0 — automated due-date and integrity checks; no substantive inference.
- Level 1 — scoped signal triage and duplicate/lineage check.
- Level 2 — factor-specific evidence and sentiment review.
- Level 3 — multi-factor or cross-domain assessment with independent reviewer.
- Level 4 — formal governance, safety, legal, or external expert review where warranted.

Automation may identify candidates and summarize traceable evidence; consequential conclusions require accountable human decision-making appropriate to the domain.

## Reassessment and change control
Keep every assessment immutable and versioned. New review creates a successor assessment with links to prior versions, new evidence, method version, and change rationale. Never overwrite the old assessment. Explicitly state whether the result reflects changed underlying conditions, changed evidence, changed method, changed audience/sample, or changed interpretation.

## Alerts and thresholds
Thresholds must be factor-specific, documented, and calibrated. Use confidence/uncertainty bounds and minimum sample/coverage rules. Require persistence or independent confirmation for low-severity alerts where appropriate. High-severity credible signals may warrant immediate triage without waiting for persistence.

Avoid alerting on raw mention counts alone. Suppress duplicate alerts while retaining a complete event log. Review thresholds for disparate impact and feedback loops.

## Closure
Close only when the review question is answered or explicitly unresolved, actions have owners, corrections are propagated, residual risk is recorded, and the next review/expiry is set. "No change" requires rationale and is not equivalent to "verified safe."

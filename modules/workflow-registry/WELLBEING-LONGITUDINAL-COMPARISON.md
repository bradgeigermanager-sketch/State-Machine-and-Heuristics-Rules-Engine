# Longitudinal wellbeing assessment and comparison

## Purpose and scope

This layer compares distinct, immutable assessment snapshots. It is descriptive record comparison only—not diagnosis, clinical interpretation, risk scoring, causal analysis, or treatment guidance.

Files:
- \`python/wellbeing_longitudinal.py\` — deterministic comparison and history-reference validation.
- \`tests/test_wellbeing_longitudinal.py\` — anti-inference and integrity tests.

## Snapshot and history rules

An assessment is a snapshot. A later assessment receives a new assessment ID; prior records are not overwritten. A history is an ordered sequence of unique assessment references, each marked immutable. This validator checks declarations and ordering; it does not provide immutable storage, cryptographic integrity, access control, or proof that referenced snapshots remain retrievable.

## Comparison semantics

- Episode present in both: report fields that differ and compare severity only when declared scales match.
- Episode first appearing in the later record: \`NEWLY_RECORDED\`; this does not establish new onset.
- Episode absent from the later record: \`NOT_PRESENT_IN_CURRENT_RECORD\`; this does not establish resolution or absence.
- Severity with different scales: \`NOT_COMPARABLE\`.
- Numeric 0–10 values on the same scale: report arithmetic direction only, not clinical significance.
- Evidence IDs newly appearing or not repeated are reported as record differences, not proof that evidence was newly created, lost, invalidated, or disproven.

## Staleness and reassessment

This comparison module deliberately does not impose a universal freshness duration. What counts as stale depends on domain, measurement method, volatility, intended decision, and applicable policy. A caller should apply a documented, versioned freshness policy and emit a review prompt—not silently discard older information. Reassessment triggers can include new reports, worsening, recurrence, changed context, contradictory findings, method changes, or user request.

## Causation and attribution

Temporal order, co-occurrence, a changed measurement, or a response after intervention does not establish causation. Comparisons preserve chronology and sources so a qualified reviewer can assess competing explanations. The module does not rank causes or label a symptom as psychological, physical, environmental, or intentional.

## Validation boundary

The code checks record differences and history-reference structure. It does not verify clinical validity, authenticate sources, prove immutability, calculate severity, determine resolution, or replace a qualified review. All use requires appropriate clinical, privacy, accessibility, security, and local governance.


## Change detection and reassessment classification

The longitudinal module also classifies record changes without claiming that the underlying condition changed:
- Information collected after an assessment about an event timestamped before it is classified as newly obtained information about an earlier event.
- Explicit correction, addendum, and retraction labels are preserved as source-declared relationships and routed to human review; the engine does not decide which account is true.
- Conflicting SUPPORTS and CONTRADICTS dispositions for the same episode/proposition are flagged for human review, not reconciled automatically.
- Measurements with different units, methods, instruments, or stated conditions are not treated as a like-for-like trend.
- Changed contributor records are contextual changes, not causal findings.
- Reuse of an evidence ID with changed content is an immutability/versioning concern; corrections should be new evidence records with explicit relation metadata.

No universal reassessment interval is imposed. Freshness policy must be separately versioned for its purpose and data type. A change flag is a review prompt, not a clinical disposition.

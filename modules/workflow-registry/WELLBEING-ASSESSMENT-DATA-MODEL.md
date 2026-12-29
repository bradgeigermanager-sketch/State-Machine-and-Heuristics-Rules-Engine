# Shared wellbeing assessment record model

## Purpose and status

The shared record contract lets the eleven illustrative wellbeing decision trees exchange consistently structured assessment information. Version 1.0.0 is a draft reference model and structural validator. It is not a clinical record system, diagnostic instrument, risk score, treatment planner, or production data-governance solution.

Files:
- `schemas/wellbeing-assessment.schema.json` — JSON Schema contract.
- `examples/wellbeing-assessment.example.json` — synthetic, non-personal example.
- `python/wellbeing_assessment_model.py` — standard-library structural validator.
- `tests/test_wellbeing_assessment_model.py` — validation and anti-collapse tests.

## Record architecture

The top-level assessment has a pseudonymous subject reference, creation time, symptom episodes, evidence items, intervention records, reassessment state, and optional contributor records.

### 1. Symptom episode

Each episode is independently identified and retains:
- the person's description, preferably in their own terms;
- an explicit assessment state;
- onset state, time, precision, and source where known;
- duration and pattern, when established;
- change from baseline;
- optional reported severity with a declared scale;
- functional effects;
- links to relevant contributor and evidence records.

A numeric severity value is optional. A 0–10 value is only meaningful with its declared scale and context; it must not replace narrative or functional impact. Do not compare unlike scales as though they were equivalent.

### 2. Evidence item

Evidence records are separate from the symptom episode and carry:
- evidence type: self-report, direct observation, instrument measurement, professional finding, third-party report, record extract, or derived summary;
- the proposition or observation the item concerns;
- source provenance and independence grouping;
- event time and collection time as distinct concepts;
- disposition: SUPPORTS, CONTRADICTS, INCONCLUSIVE, NOT_APPLICABLE, NOT_PERFORMED, UNAVAILABLE, MISSING, or UNKNOWN;
- limitations and measurement context where applicable.

A measurement requires a unit and method. Instrument, conditions, calibration, and limitations should be recorded when relevant. A derived summary must retain links to its underlying sources and must not be counted as independent corroboration.

### 3. Contributors

Possible contributors are separate records classified by domain: physical, psychological, environmental, social, medication/substance, situational, or other. Each has its own assessment state and evidence links. A contributor record represents a hypothesis or context to assess, not an established cause. Temporal sequence and co-occurrence alone do not establish causation.

### 4. Intervention and response

An intervention record distinguishes whether it was offered, accepted, declined, performed, not assessed, unavailable, or unknown. Response is independently represented as improved, no material change, worsened, mixed, unknown, not assessed, or unavailable.

No intervention recorded does not establish refusal, noncompliance, or lack of need. A response after an intervention does not by itself prove causation or treatment effectiveness. Record concurrent changes, time window, adverse effects, and source where relevant.

### 5. Reassessment

Reassessment has an explicit state and can carry triggers, due time, owner role, and rationale. Relevant triggers may include new symptoms, worsening, recurrence, changed exposure/context, conflicting evidence, stale measurements, or a person's request for reassessment. These are workflow prompts, not medical thresholds.

## State semantics

The model intentionally distinguishes:
- UNKNOWN: the answer is not currently known;
- NOT_ASSESSED: no assessment was performed;
- UNAVAILABLE: a required source or assessment could not be accessed;
- NOT_APPLICABLE: the field does not apply within its declared scope;
- CONFLICTING: material evidence differs;
- INCONCLUSIVE: assessment occurred but did not resolve the question.

Blank, omitted, zero, false, and empty arrays must not be repurposed to mean all of these states. Absence of a record is not evidence of absence.

## Privacy and data minimization

Use pseudonymous references and store only information necessary for the declared purpose. Do not place names, addresses, account identifiers, or unnecessary narrative detail in example records or logs. Production use requires a separate privacy, access-control, retention, consent/authority, audit, security, and jurisdictional governance design.

## Validation boundary

The Python validator checks structural requirements, timestamp timezone awareness, identifier uniqueness, selected enum values, measurement context, and cross-references. It does not:
- validate clinical accuracy or appropriateness;
- determine whether evidence is true, reliable, independent, or sufficient;
- calculate severity, diagnosis, risk, or causation;
- determine whether an intervention should be offered;
- authorize disclosure, treatment, or disposition;
- replace full JSON Schema validation or qualified review.

A structurally valid record is not a clinically valid assessment. Operational use requires qualified clinical, accessibility, privacy, security, and local-policy review.

# Wellbeing information freshness and reassessment policy engine

## Purpose

This layer separates an information item's age from whether a workflow should prompt reassessment. It evaluates only an explicitly supplied, versioned policy. It does not define universal clinical freshness periods or decide whether an assessment remains clinically valid.

## Files

- `python/wellbeing_reassessment.py` — policy validation, item freshness evaluation, and reassessment trigger evaluation.
- `schemas/wellbeing-reassessment-policy.schema.json` — JSON Schema for policy records.
- `examples/wellbeing-reassessment-policy.example.json` — synthetic policy example; its durations are illustrative test values, not recommendations.
- `tests/test_wellbeing_reassessment.py` — deterministic tests.

## Freshness states

- `WITHIN_POLICY_WINDOW`: age is within the explicitly configured period. This does not prove accuracy or applicability.
- `STALE_UNDER_POLICY`: configured period exceeded. Original information remains preserved; review is prompted.
- `AGE_UNKNOWN`: no valid timezone-aware verification time. Apply the policy's explicit unknown-age action.
- `NO_FRESHNESS_RULE`: policy does not define a period for the information type; human review is required.
- `FUTURE_VERIFICATION_TIMESTAMP`: verification time is later than evaluation time; review is required.
- `POLICY_INVALID` / `INVALID_EVALUATION_TIME`: evaluation cannot proceed safely.

Freshness is measured from `last_verified_at`, not merely record creation. Policy authors must choose the event relevant to each information type and document why. An age limit is a review threshold, not a claim that information becomes false at a particular instant.

## Reassessment trigger classes

The evaluator accepts caller-supplied change events and matches them only against exact trigger identifiers in the policy:
- mandatory triggers produce `MANDATORY_REASSESSMENT`;
- optional triggers produce `OPTIONAL_REVIEW`;
- configured context keys that change produce mandatory reassessment;
- missing configured context on either side produces `HUMAN_REVIEW`;
- stale, unknown-age, or unclassified information produces the review action defined by the freshness result.

Priority is deterministic: mandatory reassessment, then human review, then optional review, then no policy trigger identified. This is a workflow classification, not a clinical urgency ranking.

## Governance and limitations

- Each policy requires a stable reference, version, scope, and effective period maintained by the deploying workflow.
- Example durations are synthetic and must not be copied as clinical recommendations.
- Different data types and purposes require separate freshness rules; no universal interval is assumed.
- A changed context invalidates an earlier assumption only when the policy explicitly names that context key.
- A missing or unknown value is never treated as unchanged or negative.
- A correction or retraction does not automatically establish which record is true.
- The evaluator does not delete, overwrite, suppress, or silently downgrade earlier information.
- No trigger means only that no configured trigger was identified; it does not certify the assessment.
- The module does not diagnose, score risk, determine urgency, recommend treatment, or make clinical decisions. Operational use requires qualified domain, privacy, accessibility, security, and legal review as applicable.

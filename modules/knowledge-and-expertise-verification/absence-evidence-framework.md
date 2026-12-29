# Absence of Evidence, Missing Measurements, and Non-Applicability

**Status:** Draft module, version 1.0.0

## Governing principle

Absence of a record, measurement, test, observation, event, or detected signal is not itself proof that a proposition is true or false. A missing datum is not a negative result. A test not performed because it did not apply is not a failed test and cannot support an adverse inference about the subject.

A claim may be supported or refuted only by evidence that is valid for that precise proposition, scope, method, and time window. A negative result is bounded by method sensitivity, detection limits, coverage, assumptions, and known error rates.

## Distinct observation states

| State | Meaning | Default inference |
|---|---|---|
| OBSERVED_POSITIVE | Valid positive observation | May support the scoped claim |
| NEGATIVE_RESULT | Test performed and returned a negative result | May refute only the tested proposition if validity gates pass |
| NOT_DETECTED | Method applied but target not detected | Non-detection, not proof of absence |
| NOT_PERFORMED | No test was carried out | UNKNOWN |
| NOT_APPLICABLE | Test was determined not to apply | NOT_APPLICABLE, not pass/fail |
| NOT_REQUIRED | No governing rule required the test | NOT_APPLICABLE, not non-compliance |
| NOT_AVAILABLE | Measurement or source unavailable | UNKNOWN |
| NOT_RECORDED | Record is absent; occurrence may be unknown | UNKNOWN |
| UNKNOWN | Underlying state cannot be determined | UNKNOWN |
| CONFLICTED | Material evidence disagrees | CONFLICTED |

These are not interchangeable. In particular, NOT_APPLICABLE is a determination about the applicability of a procedure, not a measurement of the target condition.

## Required distinctions

1. **No test vs negative test:** a test not performed produces no test result.
2. **Not applicable vs waived:** non-applicability means the rule does not govern the case; a waiver is an affirmative exception decision with its own authority and conditions.
3. **Not required vs omitted:** no requirement exists in the first case; in the second, a requirement may exist but the record or action is missing.
4. **Not detected vs absent:** non-detection depends on detection limits, coverage, timing, sampling, and false-negative risk.
5. **No record vs no event:** missing documentation does not establish that an event did not occur unless a separately validated complete-record system and governing rule justify that inference.
6. **No measurement vs zero:** a missing numeric value is not zero, null-as-zero, a default, or an imputed measurement.
7. **No evidence vs evidence of absence:** an absence inference requires a justified search/measurement model, adequate coverage, known sensitivity, defined time and scope, and a rule that licenses the inference.

## Decision gates

Before a negative finding is permitted, verify:
- the test or observation was applicable to this subject and proposition;
- the method was valid and fit for purpose;
- the method's sensitivity, detection limit, sampling coverage, and error characteristics were adequate;
- the evidence matches the claim's scope and relevant time;
- provenance and chain of custody are adequate;
- the criterion and decision threshold were defined before interpreting the result;
- contrary evidence and limitations were considered.

If any material gate is missing, return UNKNOWN rather than REFUTED. If applicable evidence materially conflicts, return CONFLICTED. A valid negative test can refute only what it actually tested, not broader competence, intent, general condition, or unrelated requirements.

## Non-applicability protocol

A NOT_APPLICABLE determination should record:
- the procedure or requirement considered;
- the exact subject, activity, and scope;
- the rule or factual basis for non-applicability;
- the decision-maker and authority;
- the effective time or version of the rule;
- the rationale and any review trigger.

If applicability is disputed or the rule basis is missing, return UNKNOWN or CONFLICTED. Do not silently convert an unperformed test into NOT_APPLICABLE after the fact.

## Missingness and data handling

Represent missingness explicitly with a reason code. Do not coerce null, blank, absent, zero, false, empty collection, or an omitted field into one another. Imputation must be labeled, methodologically justified, and kept distinct from observed data. Preserve missingness provenance and do not erase the original gap when later evidence becomes available.

## Formal and implementation architecture

- OWL/RDF defines vocabulary and explicit relationships; it does not use the absence of a triple as a negative fact.
- SHACL validates record structure and required metadata; validation failure is not automatically a substantive finding about the subject.
- Python applies explicit closed-world decision rules where needed.
- The reference engine is `python/absence_evidence.py`; tests are `python/test_absence_evidence.py`.
- Machine-readable rule and shape artifacts are `absence-evidence-rules.ttl` and `absence-evidence-shapes.ttl`; scenarios are in `absence-evidence-test-vectors.json`.

## Non-entailments

- `NotRecorded(x) ⇏ NotOccurred(x)`
- `NotPerformed(test) ⇏ NegativeResult(test)`
- `NotApplicable(test) ⇏ Failed(test)`
- `NotRequired(test) ⇏ NonCompliant(subject)`
- `NotDetected(target) ⇏ Absent(target)`
- `MissingMeasurement(m) ⇏ m = 0`
- `NoCredentialRecord(subject) ⇏ NoCompetence(subject)`
- `NoAssessment(subject) ⇏ Incompetent(subject)`

The reverse inference is also constrained: the absence of a negative test does not prove a positive condition. Unknown remains unknown.

## Examples

- A medical, engineering, or compliance test not ordered because its triggering condition was absent is not a failed test. The triggering condition and applicability decision must still be evidenced independently.
- A field omitted because the system did not collect it is not a zero value.
- A system log with no event entry does not prove no event occurred unless log completeness, coverage, clock integrity, and retention are independently established.
- A credential check not required for a task cannot be used to infer lack of competence.
- A failed measurement instrument cannot generate a negative result; it generates unavailable/invalid evidence.

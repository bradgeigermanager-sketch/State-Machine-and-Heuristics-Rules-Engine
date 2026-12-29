# Guardrails: Missing, Unavailable, and Unknown Are Not Normative Findings

**Status:** Draft, version 1.0.0

## Governing separation

Epistemic status (what is known, unknown, unavailable, or unrecorded) and normative status (lawful/unlawful, permitted/prohibited, compliant/non-compliant, good/bad, right/wrong, responsible/irresponsible) are separate dimensions.

A missing record, unavailable source, unperformed test, or UNKNOWN result does not by itself establish that a person, action, system, decision, or condition is illegal, unlawful, improper, bad, wrong, negligent, dishonest, non-compliant, culpable, or otherwise blameworthy.

The converse is equally important: missingness does not establish legality, propriety, compliance, innocence, correctness, or absence of a problem. It leaves the relevant proposition undetermined unless independent evidence resolves it.

## Non-entailment guardrails

- NOT_RECORDED ⇏ ILLEGAL / UNLAWFUL / WRONG / BAD / NON_COMPLIANT.
- NOT_AVAILABLE ⇏ ILLEGAL / UNLAWFUL / WRONG / BAD / NON_COMPLIANT.
- UNKNOWN ⇏ ILLEGAL / UNLAWFUL / WRONG / BAD / NON_COMPLIANT.
- NOT_PERFORMED ⇏ FAILED / INCOMPETENT / NON_COMPLIANT.
- NOT_APPLICABLE ⇏ FAILED / WAIVED / NON_COMPLIANT.
- NOT_DETECTED ⇏ ABSENT, and NOT_DETECTED ⇏ PRESENT.
- Missing evidence ⇏ guilt, intent, negligence, dishonesty, or culpability.
- Missing evidence ⇏ exoneration, legality, innocence, or compliance.

These are inference constraints, not declarations about the underlying facts.

## Keep the dimensions separate

Every evaluation should identify, where relevant:
1. **Epistemic status:** SUPPORTED, REFUTED, UNKNOWN, CONFLICTED, NOT_APPLICABLE.
2. **Normative proposition:** the exact rule, duty, prohibition, permission, standard, or value being assessed.
3. **Applicability:** whether that rule governs this actor, action, place, time, and context.
4. **Evidence:** independent evidence supporting each factual element.
5. **Attribution:** whether the actor and action are reliably identified.
6. **Mental state / culpability:** intent, knowledge, recklessness, negligence, or other mental elements only when the applicable standard requires them and evidence supports them.
7. **Conclusion authority:** the decision-maker's jurisdiction, competence, procedure, and standard of proof.

Do not compress these dimensions into one label such as "bad" or "illegal."

## Independent basis requirement

A normative conclusion must be grounded in an independently identified rule or standard and evidence for its required elements. The mere absence of a record is not that independent basis.

For example:
- If a permit is absent from a search result, do not infer the activity was unlawful. Verify the relevant registry's completeness, jurisdiction, date, permit requirements, exemptions, and other evidence.
- If a required report is missing, assess separately whether a duty to create, retain, or produce it applied; whether the deadline passed; whether an exception existed; and whether reliable evidence establishes the omission. Do not infer that the underlying activity itself was illegal.
- If a test was not performed because it did not apply, do not characterize the subject as failing it. If applicability is disputed, resolve that question independently.
- If a source is inaccessible, do not characterize its contents as incriminating, exculpatory, compliant, or non-compliant.

## Recordkeeping duties are separate propositions

An actual recordkeeping violation may exist, but it requires its own proof:
- a valid, applicable duty to create, retain, submit, or disclose the record;
- the responsible actor and relevant time period;
- the duty's trigger, scope, and deadline;
- no applicable exemption, waiver, extension, or other defense;
- reliable evidence that the required act did not occur;
- the appropriate procedural safeguards and standard of proof.

Even then, the supported conclusion is limited to the specific recordkeeping duty. It does not automatically establish that the underlying conduct was unlawful, harmful, dishonest, or culpable.

## Language guardrails

Prefer precise descriptions:
- "No record was located in the sources searched."
- "The source was unavailable at the time of review."
- "The test was not performed; applicability was not established."
- "The evidence is insufficient to determine whether the requirement applied."
- "The available evidence does not establish the alleged violation."

Avoid unsupported labels:
- "No record, therefore illegal."
- "Unknown, therefore suspicious."
- "Not available, therefore concealed."
- "Not tested, therefore failed."
- "No evidence, therefore innocent" (equally overstates the result).

Words such as illegal, unlawful, wrongful, negligent, fraudulent, dishonest, bad, or culpable require their own defined criteria. They must not be emitted as automatic translations of missingness states.

## Operational controls

1. Keep epistemic and normative fields separate in schemas and APIs.
2. Block rule engines from mapping missingness codes directly to adverse normative labels.
3. Require a rule identifier, applicability determination, element-by-element evidence, and authority before a normative finding.
4. Preserve UNKNOWN and CONFLICTED; never coerce them to false, fail, or violation.
5. Record the search scope and completeness before drawing conclusions from a missing record.
6. Require human review for serious legal, disciplinary, or rights-affecting conclusions.
7. Permit a separate, evidence-based recordkeeping assessment without contaminating the underlying-conduct assessment.
8. Log the exact inference and its evidentiary basis so that reviewers can reproduce it.

## Implementation

- Evaluator: `python/missingness_normative_guardrails.py`
- Regression tests: `python/test_missingness_normative_guardrails.py`
- OWL/RDF vocabulary and explicit non-entailments: `missingness-normative-guardrails-rules.ttl`
- SHACL record constraints: `missingness-normative-guardrails-shapes.ttl`
- Machine-readable scenarios: `missingness-normative-guardrails-test-vectors.json`

OWL's open-world semantics are appropriate for not treating absent triples as negative facts. Operational decisions still require explicit, scoped, auditable evaluators; SHACL validation failure is not a finding that the subject is bad or unlawful.

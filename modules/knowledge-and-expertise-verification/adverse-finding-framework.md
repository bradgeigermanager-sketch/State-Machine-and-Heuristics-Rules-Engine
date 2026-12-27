# Adverse-finding and decision-validity framework

## Purpose and strict boundary

This module tests whether a narrowly defined alleged failure to meet an established expectation is supported by evidence. It is a procedural and evidentiary gate, not a general-purpose blame engine. A supported breach does not establish intent, negligence, culpability, sanction, legal liability, or a person's overall competence or character. Those are separate questions requiring their own standards and evidence.

The evaluator deliberately refuses to turn an implied or presumed expectation into an adverse finding. An implied expectation may support prospective clarification and planning, but an adverse assessment requires an explicit, established, applicable, communicated standard with a defined scope and criterion.

## Required gates

1. **Expectation validity:** identifiable subject and expectation; authoritative basis; explicit establishment; applicability; defined scope and criterion; communicated notice.
2. **Temporal applicability:** the alleged event occurred within the effective interval, after considering transition phases, extensions, pauses, and closures. An unresolved phase yields UNKNOWN.
3. **Fair opportunity:** reasonable opportunity, access to necessary resources, adequate instruction or training, and consideration of relevant accommodations or constraints.
4. **Evidence quality:** evidence must be reliable, provenance-backed, temporally relevant, and within the criterion's scope. Missing evidence is UNKNOWN; incompatible material evidence is CONFLICTED.
5. **Assessment process:** valid method, impartial assessor, consideration of the subject's response, and review of material exceptions or defenses.
6. **Causation where required:** if the governing criterion requires a causal link, that link must be independently supported. It must not be presumed from sequence or correlation.

## Finding states

- `BREACH_SUPPORTED`: every gate is satisfied and applicable evidence supports failure to meet the defined criterion.
- `NO_BREACH_SUPPORTED`: every gate is satisfied and applicable evidence refutes the alleged failure.
- `NOT_ASSESSABLE`: a foundational expectation, notice, temporal applicability, opportunity, or process gate is not satisfied.
- `UNKNOWN`: evidence or a necessary temporal/causal determination is insufficient.
- `CONFLICTED`: material evidence or required causal evidence remains in conflict.

These states are not moral or disciplinary conclusions. In particular, `BREACH_SUPPORTED` is not synonymous with blameworthy, intentional, negligent, or sanctionable conduct.

## Separation of decisions

Keep at least four distinct records:
- **Expectation determination:** what standard applied, to whom, when, and on what basis.
- **Breach determination:** whether reliable evidence supports that the defined criterion was not met.
- **Responsibility/culpability determination:** whether a separate applicable standard establishes fault, intent, negligence, or another responsibility concept, considering its own elements and defenses.
- **Response or consequence determination:** whether any response is authorized, proportionate, consistent, and procedurally valid.

No stage inherits a conclusion automatically from the previous stage. A system must not infer culpability or authorize a consequence from a breach result alone.

## Operational safeguards

- Preserve evidence provenance, timestamps, limitations, and the subject's response.
- Do not treat silence, missing records, lack of credentials, or absence of prior documentation as proof of breach.
- Do not treat a failed assessment as proof of general incompetence; it supports only the criterion and scope actually tested.
- Do not apply standards retroactively or during an unresolved onboarding, training, access, or re-entry phase.
- Record conflicts and uncertainty; do not average incompatible evidence into false certainty.
- Require human review for consequential uses and jurisdiction-/domain-specific policy configuration.
- Keep immutable source events and append corrections or superseding decisions rather than rewriting history.

## Reference implementation

`python/adverse_findings.py` implements a conservative gate evaluator. `python/test_adverse_findings.py` tests implied expectations, notice, opportunity, access, transition-phase uncertainty, process fairness, evidence provenance, scope, time boundaries, conflicts, and causation. It intentionally has no function that assigns culpability or selects a sanction.

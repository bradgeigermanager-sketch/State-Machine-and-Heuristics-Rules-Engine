# Pipeline Logic Assurance and Evidence Integration Framework

**Status:** Draft, version 1.0.0

## Purpose

Provide reusable, executable logical guardrails for deciding:
1. whether a pipeline may be invoked;
2. whether its inputs satisfy prerequisites;
3. whether a result is relevant and sufficiently supported;
4. whether a result may be connected to another record or conclusion;
5. whether a result must be held, limited, challenged, or disregarded for a particular purpose.

This framework governs the Communication Provenance, Incoming Communication Research, Individual Context Research, and Location/Spatial Comparison modules.

It is not a truth engine. A passing test establishes only that specified logical and procedural conditions were met. It does not prove the underlying claim.

## Core distinction: invocation vs inference vs integration

These are separate decisions and must never be collapsed into one "valid" flag.

- **Invocation:** Is there a defined purpose, appropriate authority, permitted data, and adequate input?
- **Inference:** Does the result support the exact proposition being considered, within its time, source, identity, and measurement limits?
- **Integration:** Is it legitimate to connect this result to another entity, claim, event, or decision without changing its meaning?

A pipeline can be permitted to run while its findings remain unsuitable for a proposed inference or integration.

## Formal vocabulary

Let:
- (P): registered purpose is specific and authorized.
- (R): input is relevant and necessary for that purpose.
- (S): source/provenance is sufficiently characterized for the intended use.
- (I): identity or entity resolution is adequate for the intended use.
- (T): temporal scope is adequate and current enough.
- (M): measurement/reference-system compatibility is adequate.
- (C): evidence is consistent with the exact claim.
- (X): no unresolved material contradiction exists.
- (V): privacy, authorization, and safety constraints are satisfied.
- (H): required human review has occurred.
- (D): the proposed downstream inference is validly entailed by the evidence.

Invocation rule:
[
Invoke Rightarrow P \land R \land V \land Prerequisites
]

Limited use rule:
[
Use_{limited} Rightarrow Invoke \land S \land T \land C
]
with explicit limitations attached.

High-impact use rule:
[
Use_{highImpact} Rightarrow Invoke \land S \land I \land T \land C \land X \land H
]
This is a minimum process condition, not permission for automated adverse decisions.

Integration rule:
[
Integrate(E_1,E_2,Q) Rightarrow Relevant(E_1,Q) \land Relevant(E_2,Q) \land Compatible(E_1,E_2) \land D
]

Non-entailment rules:
- Unknown does not entail false, true, absent, or malicious.
- No result does not entail nonexistence.
- Not measured does not entail zero.
- Not recorded does not entail not occurred.
- Association does not entail endorsement, agreement, responsibility, or wrongdoing.
- Authentication does not entail factual accuracy or authorization.
- Repetition of one source does not entail independent corroboration.
- Geographic proximity does not entail contact, coordination, presence, or causation.
- A coordinate does not entail occupancy by a person.
- A bearing is directional and cannot be reversed without recomputation.
- A stale observation does not entail a current condition.
- A failed prerequisite does not prove the underlying proposition false; it blocks the requested use.

## Verdicts

- `ALLOW_LIMITED`: permitted for the stated, bounded use with limitations.
- `CORROBORATE`: evidence may be relevant, but additional independent evidence is needed.
- `HOLD_REVIEW`: missing prerequisites, ambiguity, contradiction, high impact, or required human review.
- `DISREGARD_FOR_PURPOSE`: not relevant, incompatible, out of scope, prohibited, or invalid for this specific inference.
- `REJECT_INVOCATION`: purpose, authority, privacy, or safety gate fails.

"Disregard" is purpose-specific. It means do not use the result for the current proposition; it does not mean erase the source, conceal contradictory information, or declare it universally false. Preserve an audit record and reason.

## When to use each pipeline

### Communication provenance and trust
Use when source identity, origin, message integrity, authority, forwarding, attribution, or claim evidence affects reliance. Do not use sender identity as a substitute for claim verification. Do not treat anonymity as proof of falsity.

### Incoming communication research
Use when a received communication raises a defined, relevant question that can be checked against public or authorized sources. Search claims and counterclaims. Do not expand into a private-person dossier, deanonymization, or unrestricted sender investigation.

### Individual-centered context research
Use only for a specific legitimate purpose and relevant public or explicitly authorized information. Verify identity before joining records. Do not infer character, motive, sensitive traits, culpability, or endorsement from associations or communication proximity.

### Location/spatial comparison
Use for public geographic features, authorized assets/facilities, and authorized datasets with known coordinate reference systems and adequate precision. Do not use for private-person tracking, routine inference, or occupancy claims. Straight-line distance is not route distance or proof of contact.

## Connection and disregard protocol

Every candidate relationship must specify:
- source result IDs;
- subject/object entity IDs;
- exact relation predicate;
- directionality;
- valid-time interval and observation time;
- provenance and independent source group;
- uncertainty/confidence basis;
- intended proposition and purpose;
- compatibility and entailment rule;
- review status.

Never join records solely because names, locations, organizations, timestamps, or keywords are similar. Ambiguous matches remain separate. Preserve contradictory evidence as a first-class relation. A downstream module must inherit limitations and provenance rather than silently upgrading confidence.

## Test catalogue

The executable tests cover:
- missing/unspecific purpose and authority;
- prohibited or out-of-scope data;
- unknown and ambiguous identity;
- stale or missing temporal scope;
- source authentication vs factual accuracy;
- repeated-source false corroboration;
- unresolved contradictions;
- association/endorsement fallacy;
- proximity/contact and proximity/causation fallacies;
- CRS mismatch, uncertainty, bearing directionality;
- missing measurement vs zero;
- no-results vs nonexistence;
- purpose-specific disregard and audit retention;
- high-impact human review;
- downstream integration compatibility and entailment.

## Run

```bash
python -m unittest discover -s modules/pipeline-logic-assurance/python -v
```

## Integration requirement

Each pipeline should call the assurance gate before execution and again before exporting or integrating findings. The current module is a reference implementation; it does not yet automatically wrap all existing pipeline functions. Adapter-level integration is the next implementation phase.

# Decision Model: From Propagated Claim to Scoped Assessment

## Inputs
- Subject entity and identity confidence.
- Claim text, type, domain, scope, and time interval.
- Source identity, access basis, and task-relevant reliability evidence.
- Evidence records, provenance, upstream dependencies, and contradictions.
- Propagation events and transformations.
- Assessment method and version.
- Privacy, safety, legal, and procedural constraints.

## Gates
1. Subject: if identity is ambiguous, do not attach a consequential assessment to a resolved person, device, or group. Preserve alternatives.
2. Scope: if domain, operating context, or time period is absent, classify as underspecified.
3. Lineage: collapse copied reports into shared evidence lineages for corroboration counting.
4. Evidence: separate first-hand observation, documentary evidence, expert interpretation, hearsay, opinion, and inference.
5. Independence: identify shared upstream sources, coordination, conflicts of interest, and common failure modes.
6. Counterevidence: actively search for material contradictions, exculpatory evidence, and correction history.
7. Freshness: check validity interval, review date, and trigger events.
8. Method: require a disclosed, domain-appropriate method and qualified review where consequences warrant it.
9. Privacy/proportionality: limit collection, disclosure, retention, and downstream use to a justified purpose.
10. Output: emit a scoped status with uncertainty, not a universal character or trust label.

## Allowed outcomes
- unreviewed
- supported
- contested
- unsupported
- retracted
- inconclusive
- stale-needs-review
- identity-ambiguous
- out-of-scope

Supported means only that the specified claim is supported under the stated method and evidence at the stated time. It does not imply overall trustworthiness, moral worth, or suitability for every purpose.

## Escalation and abstention
Abstain or route to qualified review when identity, source independence, evidence authenticity, jurisdiction, domain expertise, or material counterevidence cannot be resolved. High centrality or rapid propagation is a reason to inspect amplification, not to increase confidence.

## Correction and dependency handling
Corrections create new immutable events. Identify derived summaries, caches, and assessments that depend on the corrected claim; notify or update them according to lawful access and retention rules. Preserve historical versions with clear supersession status so auditability does not become continued republication of harmful content.

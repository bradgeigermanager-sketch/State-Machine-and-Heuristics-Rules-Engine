# Entity Provenance, Identity Resolution, and Longitudinal Reviewability

**Status:** Draft v1.0.0

## Purpose
A reusable Turtle/RDF, OWL, and SHACL framework for establishing, checking, rechecking, and reviewing claims about people, groups, organizations, physical and digital objects, places, and events. The goal is progressive evidentiary establishment and reviewability—not indiscriminate accumulation of personal data, permanent surveillance, or a single authoritative identity score.

## Foundational separation
Represent these as distinct records:
1. Entity reference: the thing a record purports to describe.
2. Identity assertion: a claim that two references identify the same entity, or that one reference has a particular identity.
3. Attribute/relationship claim: a time-bounded claim about a name, role, affiliation, location, ownership, composition, or other property.
4. Evidence item: material supporting or challenging a claim.
5. Provenance record: who/what created, collected, transformed, or supplied evidence and by what process.
6. Review activity: human or automated examination, including scope and method.
7. Verification assessment: the limited conclusion reached by a review.
8. Revision event: correction, retraction, supersession, appeal, or changed status.

An entity's existence does not establish every attribute associated with it. A matching name, image, address, account, or location is not by itself sufficient to merge identities.

## Entity classes
Person; Group; Organization; PhysicalObject; DigitalObject; Place; PlaceFeature; Event; EntityReference; RelationshipClaim. Groups may change membership, name, purpose, legal status, or boundaries. Objects may be repaired, transferred, split, merged, or destroyed. Places may have changing names, boundaries, jurisdiction, or coordinate reference systems. People may share names, use aliases, or be misidentified. Preserve these distinctions and histories.

## Claim and time model
Every material claim should carry subject entity/reference, predicate and value/object, scope and qualifiers, valid time (when it is said to be true), recorded time (when the system learned/recorded it), source and evidence references, method and responsible reviewer where applicable, confidence/rationale and limitations, current status, and supersession/retraction links.

Use bitemporal thinking: when a fact applied is not necessarily when it became known. Avoid silently rewriting past states.

## Review lifecycle
Suggested lifecycle: UNASSESSED → TRIAGED → EVIDENCE_GATHERING → REVIEWED → VERIFIED_FOR_SCOPE | PARTIALLY_SUPPORTED | DISPUTED | UNRESOLVED | REFUTED. Subsequent events may move an assessment to STALE, REQUIRES_REVIEW, SUPERSEDED, or RETRACTED. These are states of an assessment, not permanent labels on a person or entity.

A verification must name its scope. “Verified for this identifier, date range, and source record” is preferable to “verified person.” Independent review is recorded separately from repeated review by the same source or derivative system.

## Progressive reviewability
Improve stable, non-sensitive entity references and disambiguation; completeness of source/evidence provenance; independent source diversity; explicit time and geographic scope; documented methods and reviewer competence; correction and appeal paths; discoverability of supporting and contradictory evidence; re-verification schedules based on volatility and risk; reproducible review histories and machine-readable validation.

Review coverage must be measured against a defined population and scope. More reviews do not automatically mean better reviews. Track review quality, independence, error rates, unresolved cases, and correction responsiveness.

## Reverification policy
Assign review intervals by claim volatility, consequence of error, source reliability, and change signals. A stable historical catalog entry may need infrequent or event-triggered review; a current office-holder claim may need periodic and event-triggered review; a boundary or jurisdiction claim should be reviewed when authoritative boundaries change; current ownership or membership may need more frequent review with explicit valid-time limits.

Never present an old verification as current merely because no contrary information has been found. Absence of an update is not confirmation.

## Identity resolution safeguards
Use candidate matching, not automatic identity collapse. Consider multiple independent attributes and their reliability, temporal compatibility, source lineage, and contradictory evidence. Record match rationale and alternatives. Keep references separate until a defined threshold and authorized review process are met. Provide reversible merge/split decisions and preserve prior identifiers.

Do not infer identity from sensitive traits, proximity alone, social association, shared surname, or a single image. Apply privacy, data minimization, access control, retention, and lawful-purpose constraints—especially for people, private residences, vulnerable individuals, and sensitive locations.

## SHACL's role
SHACL checks whether records contain required provenance, time bounds, review scope, evidence links, and revision relationships. It does not determine whether a claim is true. OWL defines classes and relationships; RDF/Turtle expresses the graph; application logic and qualified human review assess evidence.

## Suggested metrics
Track entities with sourced identity references; claims with traceable primary/independent evidence; claims reviewed within policy interval; proportion with explicit valid-time and recorded-time; independent reviewer/source-family count; unresolved and contradictory claims; correction/retraction propagation latency; false merge and false split rates; stale verification rate; review reproducibility and appeal outcomes.

Always publish denominators, scope, exclusions, uncertainty, and known selection bias. Do not rank people by generalized trustworthiness or suspicion.

## Integration
Connect to information-source convergence, repository inventory, records search, immutable document versions, knowledge graphs, fact-checking, and correction propagation. Reuse source and snapshot identifiers where possible; do not duplicate source records or silently replace evidence.

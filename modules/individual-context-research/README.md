# Individual-Centered Context and Research Pipeline

**Status:** Draft module, version 1.0.0  
**Branch:** `draft/individual-context-research-pipeline-v1`

## Purpose

Organize bounded, purpose-specific research around an identified individual when there is a legitimate, documented reason to do so. The pipeline connects identity confidence, relevant public characteristics, public roles, associations, circumstances, attributed communications, and claim-level evidence without creating an unrestricted personal dossier.

This module complements:
- Communication Provenance and Trust Logic
- Incoming Communication Research Pipeline

## Scope and default exclusions

Permitted by default:
- Public professional qualifications, expertise, and roles relevant to the stated research purpose.
- Official public affiliations and organizational roles.
- Public statements, publications, interviews, and communications intentionally made public.
- Publicly documented events and circumstances relevant to the research question.
- User-provided or explicitly authorized records, within the authorization's scope.
- Corrections, retractions, disputes, and evidence that challenges an initial interpretation.

Not automatic search targets:
- Health, disability, mental-health, genetic, biometric, sexual-life, religious, political-belief, or other sensitive personal characteristics.
- Private addresses, personal contact details, precise location, family, private accounts, credentials, or personal routines.
- Private communications or confidential sources.
- Attempts to deanonymize pseudonymous or confidential people.
- Speculative psychological, behavioral, or motive profiles.
- Inferences of culpability, character, endorsement, or intent from association or proximity.

A separately justified and lawful high-stakes workflow requires its own explicit authorization, purpose limitation, access controls, and human review; this general-purpose pipeline does not enable it.

## Pipeline stages

1. **Purpose registration** — record the specific question, legitimate purpose, requester/authority, scope, retention period, and permitted source classes. Reject vague requests to "find everything".
2. **Identity resolution** — distinguish confirmed identity, probable match, ambiguous match, self-asserted identity, and unresolved identity. Do not merge records based on name similarity alone.
3. **Attribute classification** — classify each requested item as professional/public role, public organizational affiliation, public statement, relevant public circumstance, user-authorized record, sensitive personal data, or prohibited/private data.
4. **Relevance and necessity gate** — require a direct link between each search dimension and the registered purpose. Minimize data collection.
5. **Query planning** — produce separate, explainable query families for identity disambiguation using public professional context, qualifications/roles, public affiliations, public communications, relevant events/circumstances, and claim verification.
6. **Search execution** — use approved public sources or explicitly authorized repositories, with query budgets, domain/date limits, and access controls.
7. **Entity and relationship resolution** — keep person, organization, event, communication, and claim records distinct. Record relationship type, evidence, dates, and confidence.
8. **Provenance and evidence assessment** — preserve original publisher, URL, dates, retrieval time, exact attribution, source lineage, and claim-level support/opposition.
9. **Temporal analysis** — distinguish current from historical roles and conditions; record valid-time intervals and when the system learned the information. Never silently treat an old fact as current.
10. **Human review and correction** — allow the subject or authorized reviewer to challenge identity matches, relevance, accuracy, context, and outdated information.
11. **Output and retention** — produce a scoped research brief and auditable run record. Apply deletion/retention policy and access restrictions.

## Relationship semantics

Use explicit predicates rather than vague association:
- `holds_public_role`
- `employed_by` (only when reliably sourced and relevant)
- `member_of_public_body`
- `authored`
- `publicly_stated`
- `quoted_by`
- `reported_on`
- `participated_in_public_event`
- `connected_to_organization` (requires a more specific relation before interpretation)

A relationship record must include source evidence, time interval if known, attribution status, and limitations. Association alone never entails endorsement, agreement, shared intent, responsibility, or wrongdoing.

## Communication handling

Only search communications that are public or explicitly supplied/authorized for this purpose. Preserve author, speaker, quoted person, publisher, intermediary, editor, and subject as distinct roles. A quotation or repost is not automatically an endorsement. Do not infer private views from public association or silence.

## Conditions and circumstances

"Conditions" in this module means documented public circumstances relevant to the registered purpose (for example, organizational operating conditions, public event circumstances, or a documented change in public role). It does not authorize health-status inference or collection of sensitive personal conditions.

## Output

Every report includes:
- Purpose and scope.
- Identity resolution status and ambiguity.
- Search dimensions and excluded dimensions.
- Time-bounded, sourced facts separated from claims and inferences.
- Relationship semantics and evidence.
- Supporting and contradictory sources.
- Currency, confidence, gaps, and limitations.
- Corrections and unresolved questions.
- Retrieval and retention metadata.

## Integration contract

A host provides:
- a purpose/authorization registry;
- a subject record and identity-resolution adapter;
- a policy engine and sensitive-data classifier;
- approved search connectors;
- a provenance/evidence store;
- access, audit, correction, and retention services.

The Python reference implementation plans bounded queries and uses a caller-supplied search adapter. It is not a people-search service, surveillance system, or live listener.

## Tests

```bash
python -m unittest discover -s modules/individual-context-research/python -v
```

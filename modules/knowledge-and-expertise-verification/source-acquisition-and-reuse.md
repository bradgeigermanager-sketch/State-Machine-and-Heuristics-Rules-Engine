# Source Acquisition, Preservation, and Reuse

## Governing principle

When a source must be obtained, inspected, or verified for a current task, perform that necessary work in a way that preserves useful, permitted results for foreseeable authorized reuse. Do not make each later workflow independently repeat retrieval, verification, extraction, or cataloguing when a trustworthy reusable artifact can be produced once.

This is a reuse and diligence principle, not a mandate to collect everything. Acquisition must remain purpose-limited, proportionate, lawful, privacy-aware, and sensitive to licensing, confidentiality, privilege, retention, security, and access controls.

## Acquisition lifecycle

1. **Define the need.** Record the question, decision, workflow, claims, and scope for which the source is needed.
2. **Check existing holdings.** Search approved repositories and prior source records before initiating duplicate retrieval. Compare identity, version, integrity, coverage, and access permissions; do not assume a similarly titled file is equivalent.
3. **Retrieve authoritatively.** Prefer the authoritative publisher, custodian, originating system, or verified repository. Record retrieval method, timestamp, location, and any access limitations.
4. **Verify.** Confirm identity, version/date, provenance, integrity, authority, applicability, and relevant content. Verification is claim-specific; a source may be authentic but not authoritative or applicable.
5. **Preserve.** Retain the original file or permitted faithful copy where authorized. Keep the raw source distinct from extracted text, normalized data, summaries, annotations, and derived interpretations.
6. **Capture useful context.** When proportionate and permitted, capture relevant sections, definitions, tables, metadata, exceptions, appendices, citations, dependencies, and related records likely to be useful to the same or adjacent authorized tasks.
7. **Extract and index.** Create searchable text, structured fields, document/page/section locators, entities, dates, concepts, and relationships. Preserve links from every extracted item back to its source location.
8. **Catalogue and link.** Create a reusable source record and connect it to claims, decisions, workflows, topics, entities, and dependent sources. Record version lineage and supersession.
9. **Publish for authorized reuse.** Make the source package discoverable to authorized processes through a stable identifier or registry. Reuse must respect access controls and purpose restrictions.
10. **Maintain.** Track freshness, changes, withdrawal, correction, expiry, retention, and superseding versions. Do not silently overwrite historical evidence.
11. **Record gaps.** Mark incomplete retrieval, unavailable pages, OCR uncertainty, missing attachments, restricted content, failed verification, and unresolved conflicts.

## Reusable source package

A package should contain, as applicable:
- stable source ID and canonical citation;
- original file or authorized preserved copy;
- cryptographic hash and file metadata;
- source URL/repository and retrieval timestamp;
- issuer, author, custodian, publication/effective dates, version;
- authenticity, integrity, authority, and applicability assessments;
- access/license/privacy/retention classification;
- extracted text and structured data, clearly labelled as derivatives;
- page, paragraph, table, clause, or record locators;
- relevant excerpts and context;
- abstract/summary, keywords, entities, dates, topics, and relationships;
- cited/referenced sources and known dependencies;
- related claims and the exact propositions each portion supports;
- extraction method, software/version, OCR confidence or known limitations;
- verification history, reviewer, and unresolved issues;
- supersession, correction, and version lineage;
- reuse permissions, restrictions, and provenance links.

The original and derivative artifacts must remain distinguishable. A summary is not a substitute for the source; OCR is not the original; a normalized record must preserve its mapping to source passages.

## Avoiding redundant work

Before repeating work, a workflow should ask:
- Is an identical source/version already preserved?
- Is its identity and integrity verified to the required standard?
- Does the existing extraction cover the required pages, fields, and context?
- Is the current workflow authorized to reuse it for this purpose?
- Is it still current for the claim being evaluated?
- Are known limitations acceptable for this use?

If yes, reuse the existing artifact and record the dependency. If no, retrieve or verify only the missing component. Reuse prior work without falsely claiming that the current actor personally performed the original verification.

## Capture beyond the immediate question

When a source is already being retrieved or copied, capture additional useful information when the marginal cost is low and the reuse value is reasonably foreseeable. Examples include:
- definitions and terminology needed to interpret the main passage;
- exceptions, qualifications, footnotes, appendices, and effective dates;
- tables, figures, cited authorities, references, and linked documents;
- neighboring passages necessary to preserve context;
- data dictionaries, schemas, units, and methodological notes;
- provenance and version metadata;
- related entities and cross-references.

Do not expand collection without limit. Use a documented relevance threshold, staged extraction, and explicit exclusions. Flag potentially useful but unreviewed material rather than implying it has been verified.

## Duplication and incremental acquisition

Deduplicate by stable source identity and content hash where possible, not filename alone. Distinguish:
- same source, same version, same bytes;
- same source/version with different encodings or faithful renditions;
- revised version;
- derivative or excerpt;
- similar but distinct source;
- uncertain match.

When a new version arrives, preserve both versions, compare changes, identify affected claims and dependent workflows, and mark supersession explicitly. Do not overwrite historical evidence or silently redirect old citations.

## Reuse and reliance are distinct

A workflow may reuse a verified source without relying on every part of it. Record which passages or fields support which claims. Source availability does not establish that a particular decision-maker considered it; shared access does not prove actual reliance. Conversely, a workflow should not repeat source acquisition merely to create the appearance of independent verification when an adequate traceable verification already exists.

## Privacy, security, and rights

Do not copy or redistribute material beyond legal, contractual, licensing, privacy, confidentiality, privilege, security, or retention permissions. Where full copying is prohibited, preserve permitted metadata, a stable locator, authorized excerpt, hash where lawful, and a documented access/review pathway. Apply least-privilege access and avoid placing sensitive content in broadly accessible indexes. Record restrictions and expiration requirements.

## Failure and partial success

A failed retrieval is a recorded attempt, not proof of source nonexistence or misconduct. A partial copy must identify missing pages, attachments, fields, or segments. A failed hash or conflicting version triggers quarantine/review rather than silent substitution. Reuse only the verified portion and explicitly scope conclusions to it.

## Machine-enforceable invariants

- Check approved holdings before duplicate acquisition.
- Reuse requires identity/version match, sufficient verification, coverage, and authorization.
- Original source and derivative artifacts remain separately identifiable.
- Every extracted claim or field retains a source locator.
- Capture additional useful context when proportionate and permitted.
- A summary never silently replaces the source.
- A reused verification retains its original verifier, time, method, and scope.
- Reuse does not imply current decision-maker reliance.
- New versions are additive; historical versions and citations remain resolvable.
- No copying beyond permitted rights or access scope.
- Partial retrieval and extraction limitations remain visible.
- Avoid redundant work, but never skip a required verification step merely because a similarly named source exists.

## Implementation

The reference evaluator is `python/source_acquisition.py`; tests are in `python/test_source_acquisition.py`. The OWL vocabulary and test vectors are `source-acquisition-rules.ttl` and `source-acquisition-test-vectors.json`.

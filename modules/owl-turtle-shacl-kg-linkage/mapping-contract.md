# Mapping Contract and Supporting-Data Links

## Stable identifiers
- Mint persistent IRIs for entities, claims, evidence items, source records, source versions, activities, agents, and assessments.
- Use opaque or governed identifiers; do not embed mutable labels or sensitive personal data in IRIs.
- Maintain redirects or explicit successor links when identifiers are retired.
- Use `owl:sameAs` only when identity is genuinely exact under the application's identity policy. Use `skos:exactMatch`, `skos:closeMatch`, or a provenance-bearing identity assertion for mappings that are not identity.

## Mapping an RDF edge
An ordinary triple such as `subject predicate object` is a graph assertion, not automatically a sourced fact. When provenance, scope, evidence, confidence, temporal validity, or review history is needed, create a first-class Claim resource with:
- subject, predicate, object;
- scope and temporal qualifiers;
- status and assessment history;
- evidence links and source locators.

Optionally publish a materialized direct triple for graph traversal, but preserve its connection to the claim resource and avoid losing provenance during export.

## Supporting-data resource chain
Recommended chain:

`Claim -> EvidenceItem -> SourceRecord -> SourceVersion -> canonical source/document/dataset`

Activities connect the transformations:

`SourceVersion -> RetrievalActivity -> ExtractionActivity -> EvidenceItem -> ReviewActivity -> Assessment`

Use PROV-O relations such as `prov:used`, `prov:wasGeneratedBy`, `prov:wasDerivedFrom`, `prov:wasAttributedTo`, and `prov:wasAssociatedWith`. Add precise domain predicates for support, contradiction, qualification, replication, and derivation.

## Exact source locators
- HTML: canonical URL plus fragment, heading, and quoted text/hash where stable.
- PDF: page number, section, and optional bounding box; distinguish printed page label from zero-based file page index.
- Plain text/Markdown: path, commit/version, heading, and line range.
- CSV: dataset version, sheet/table, row key, and column.
- JSON: document version and JSON Pointer.
- Database: dataset snapshot, table, primary key, and field.
- Code: repository, commit SHA, path, symbol, and line range.
- Measurements: instrument, calibration, time, unit, method, sample, and conditions.

A locator must identify the exact portion used, not merely the containing website or file.

## Versioning and integrity
Represent each retrieved source version as a distinct resource. Record content hash, retrieval time, source publication time if known, media type, canonical URL, and status. Hash algorithms and normalization procedures must be explicit. A changed URL target must not silently mutate the old source version.

## Independence and evidence roles
Record evidence role (supports/contradicts/qualifies/contextualizes/replicates) separately from source independence. Independence is assessed at the lineage/method level; multiple URLs can share one upstream source or dataset. Unknown independence remains unknown.

## Graph publication and validation
Publish ontology, shapes, asserted data, derived data, and validation reports as versioned artifacts. Validation reports must identify the exact data graph, shapes graph, validator, options/entailment regime, timestamp, and result. Keep SHACL warnings separate from violations and from factual review conclusions.

## Mapping a repository
For each repository artifact, map repository + path + immutable commit/version to a SourceRecord/SourceVersion. For each extracted concept, claim, or relationship, preserve a selector back to the relevant passage or structured record. A graph node should expose:
1. stable identifier and label;
2. type and ontology definition;
3. incoming/outgoing relationships;
4. claim/evidence status where applicable;
5. source and exact locator links;
6. version and last-reviewed date;
7. SHACL validation status, with link to report;
8. related datasets, calculations, observations, and derived records.

Do not make validation status imply factual truth or evidence quality.

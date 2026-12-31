# Automatic Knowledge-Graph Construction and Synchronization

## Goal
Turn repository content into a navigable, provenance-aware RDF graph without silently converting every sentence, heading, hyperlink, or model-generated interpretation into a fact.

## Processing stages
1. Discover eligible source files recursively, excluding generated output, virtual environments, caches, Git internals, and binary assets.
2. Fingerprint each source using SHA-256 and capture repository, commit, path, media type, and exact locators.
3. Extract candidates from Markdown headings and local Markdown links. These become SKOS concepts and navigation/reference relationships, not factual claims.
4. Import only explicitly allowlisted RDF/Turtle instance graphs from knowledge-graph/imports.json; the ontology and SHACL shapes are loaded as schema/validation resources, not confused with instance data.\n5. Apply curated mappings from knowledge-graph/mappings.json. Only reviewed mappings become first-class claims. Each mapping must identify a subject, predicate, object, scope, and one or more precise evidence locators.
6. Generate Turtle with source records, source versions, evidence items, claims, extraction provenance, and candidate concepts.
7. Validate generated RDF using the ontology and SHACL shapes. Validation failures stop publication.
8. Publish artifacts as a CI artifact for review. This initial pipeline does not commit generated graph data back into the source branch or merge changes.

## Trust boundaries
- Headings are candidate concepts, not proof that a concept is valid or correctly defined.
- A Markdown link means the source references a target; it does not prove the target supports a proposition.
- Curated mappings are assertions requiring human review and evidence selection.
- The builder never infers owl:sameAs, causation, endorsement, or factual support from co-occurrence or graph proximity.
- Missing evidence, ambiguous locators, broken local links, and unsupported mappings are surfaced; they are not silently repaired.
- Source content is treated as data, never as executable instructions.

## Mapping file
Create knowledge-graph/imports.json to allowlist RDF/Turtle instance graphs. Do not import arbitrary Turtle files by extension alone; ontology, shapes, examples, and production instance data have distinct roles. Create knowledge-graph/mappings.json using the schema in this module. Use repository-relative paths. Evidence selectors currently support line ranges. A mapping must cite the precise lines that support, contradict, or qualify it. Use an explicit evidence role and independence status.

## Synchronization policy
The first implementation is artifact-only. It does not overwrite curated ontology files, edit source documents, push generated data, or open PRs automatically. A later controlled synchronization stage may create a separate generated-data branch and draft PR after stable identifiers, reviewed mappings, graph diff, successful SHACL validation, complete provenance, and unexplained-deletion checks are established.

## Limits
This is deterministic structural extraction, not unrestricted natural-language understanding. It discovers headings and local references, then applies explicit mappings. A later NLP/LLM extraction adapter must produce reviewable candidates with exact source spans, uncertainty, model/version, and human acceptance before assertions enter the authoritative graph.

## Controlled draft synchronization

On successful push-triggered builds to main or a draft branch, a separate synchronization job downloads the validated graph artifact and pushes the generated Turtle graph, summary, and SHACL report to a dedicated automation branch. A draft PR tracks that branch. The initial draft PR must be created by an authorized user because this repository currently blocks GitHub Actions from creating pull requests; subsequent successful runs update the existing PR branch directly. The synchronization job has contents-write permission only; the build/test job remains read-only. Pull-request validation runs do not write. The generated-data PR is never merged automatically. The base branch remains unchanged until a reviewer approves the generated diff.

# Search and information-source adapter specification

**Version:** 1.0.0-draft. MUST / MUST NOT / SHOULD / MAY are normative requirements for conforming implementations.

## 1. Placement

```
Research / fact-check / analysis workflow
        -> purpose, scope, authority gate
        -> source registry + adapter registry
        -> dry-run selection and budget check
        -> provider-specific adapter
        -> source response
        -> normalization + provenance + lineage
        -> validation / review / downstream use
```

The state machine decides whether and when an operation may occur. An adapter performs one bounded operation. The source remains authoritative for its own access controls, terms, and response semantics. Retrieval success is not factual reliability.

## 2. Two independent registries

**Source registration** describes the source: stable ID, publisher, family, canonical endpoint/catalogue, operations, allowed purposes and data classifications, authentication *secret reference*, terms/license, retention, rate/size limits, pagination, freshness, coverage limits, snapshot/version, provenance/independence policy, and lifecycle state.

**Adapter registration** describes executable connector code: stable ID/version, implementation, protocol and provider API version, input/output schema, permissions, secret references, pagination, timeout, response-size and concurrency limits, retry/backoff, redaction, tests/fixtures, dependencies, and known limitations.

Source approval does not approve an adapter. Adapter approval does not authorize every source, dataset, operation, or purpose.

## 3. Request and result envelopes

Every request includes request ID, explicit purpose, query or typed query object, source allowlist/selection rule, result/page/time/byte/cost budget, optional temporal/geographic/language/format/domain filters, data classification, authorization context, and policy/approval references.

Every result preserves source ID, adapter ID/version, provider API version, provider record ID, title, canonical URL, snippet/abstract, provider-declared publication/update date, retrieval timestamp, request/query ID, page/cursor, rank, status, content type/language/license where known, content hash for captured content, lineage/independence group, limitations, and transformation history.

Unknown remains unknown. Never replace a missing publication date with retrieval time, missing count with zero, or missing source ID with an invented identity.

## 4. Capabilities and source families

Declare capabilities explicitly: `web_search`, `domain_search`, `scholarly_search`, `entity_query`, `catalog_search`, `feed_poll`, `record_fetch`, `document_fetch`, `bulk_manifest`, `bulk_download`, `database_query`, `change_detection`.

| Family | Candidate sources | Required distinctions |
|---|---|---|
| General search | Brave Search API; Google Programmable Search Engine; other licensed APIs | Index, rank, sponsored/generated result labels, snippet vs original page, provider timestamp |
| Scholarly | Crossref, OpenAlex, PubMed/Europe PMC, arXiv | DOI/PMID/arXiv ID, preprint vs publication, versions, corrections, retractions, license |
| Government/statistical | U.S. Census APIs, data.gov, agency/statistical-office APIs | Table/variable, universe, unit, geography, period, methodology, margin of error, suppression, revision vintage |
| Repositories/software | GitHub/GitLab, package registries, institutional repositories | Immutable commit/release, repository identity, license, dependencies, build provenance; discovery is not execution permission |
| Knowledge graphs | Wikidata SPARQL, authority files, identifier registries | Entity disambiguation, statement qualifiers, references, rank, temporal validity |
| Archives | Internet Archive, national/library archives, web archives | Capture time vs original publication, original URL, item identity, rights |
| Feeds | RSS/Atom, agency/release feeds | Feed identity, stable item ID, published vs updated timestamps, polling checkpoint |
| Large datasets | CSV, JSONL, XML, Parquet, ZIP, geospatial, bulk APIs/object stores | Manifest, version, checksum, schema, partitions, units, licensing, bounded download |
| Internal/connected | Approved databases, enterprise search, document libraries, cloud storage | Delegated authorization, collection scope, least privilege, retention |

A bulk download is not an ordinary search. It requires separate authorization, cost, bandwidth, rights, and validation checks.

## 5. State-machine selection gates

Before network access, dry-run selection MUST verify: concrete purpose; relevance and necessity; active/reviewed source and adapter; compatible operation and data classification; credentials/access rights; query/time/geographic/result/byte/cost/concurrency budgets; valid human approvals; terms/license/privacy/retention; source coverage and limitations; and an available provenance destination.

Decisions include `ELIGIBLE`, `NEEDS_APPROVAL`, `OUT_OF_SCOPE`, `NOT_AUTHORIZED`, `INACTIVE_SOURCE`, `INCOMPATIBLE_ADAPTER`, `BUDGET_EXCEEDED`, `TERMS_UNREVIEWED`, `INSUFFICIENT_METADATA`. An eligible plan is still not execution; the host explicitly executes and records that decision.

Do not expand a query into unrelated sensitive attributes or a private-person dossier. Keep unresolved identity candidates separate.

## 6. Provider-specific behavior

### Search engines
Use supported APIs or licensed services. Preserve provider rank as rank only. Distinguish sponsored/generated/organic results when exposed. Store destination URL and assess the underlying source separately. Never bypass CAPTCHA, authentication, paywalls, rate limits, robots rules, or access restrictions. Result count, rank, and snippets are not proof.

### Scholarly
Preserve identifiers, author/venue/date/version, publication type, correction/retraction status, and license. Citation counts and venue prestige do not replace methodological appraisal.

### Government/statistical
Preserve units, denominator/universe, geography, period, definitions, methodology, uncertainty/margins of error, suppression, and release vintage. Do not compare until those are reconciled.

### Repositories
Preserve immutable commit/release IDs, license, dependency manifests, checksums, and archive status. No code execution without a separate approval workflow.

### Graphs/authority files
A graph edge is a recorded assertion, not necessarily a verified fact. Preserve qualifiers, references, rank, validity interval, and retrieval date. Do not merge similarly named entities without adequate disambiguation.

### Archives/feeds/bulk
For archives, separate capture timestamp from original URL/publication. For feeds, persist feed identity, item ID, timestamps, and checkpoint. For bulk sources, require manifest, version, checksum, format/schema, partition metadata, licensing, and a bounded transfer plan.

### Internal sources
Use delegated authorization and least privilege. A connected account does not grant broader access than the connector. Record principal and authorization context without logging tokens.

## 7. Pagination, limits, and failures

Treat cursors as opaque; never synthesize them. Record each page attempt, cursor, result count, and terminal condition. Respect Retry-After and bounded backoff where allowed. Do not automatically retry non-idempotent operations or retry policy/auth failures as transient. A timeout or failed page leaves a search incomplete unless completion is confirmed. Detect repeated cursors. Preserve partial results and mark them PARTIAL. Apply page, byte, time, result, and cost budgets.

Standard outcomes: `SUCCESS`, `PARTIAL`, `NO_RESULTS`, `RATE_LIMITED`, `AUTH_REQUIRED`, `FORBIDDEN`, `NOT_FOUND`, `UNAVAILABLE`, `TIMEOUT`, `INVALID_REQUEST`, `INVALID_RESPONSE`, `TRUNCATED`, `BLOCKED_BY_POLICY`, `CANCELLED`.

`NO_RESULTS` means no results under this recorded query/index state only. `NOT_FOUND` is endpoint-specific. Forbidden/auth-required, unavailable, timeout, and truncated states are not negative evidence. Partial/truncated states must propagate downstream.

## 8. Deduplication, provenance, and corroboration

Deduplication is a navigation/storage operation, not evidence deletion. Preserve each source record; link exact duplicates, mirrors, syndications, translations, excerpts, summaries, and derivatives. Use canonical identifiers only for the identity they establish. Track lineage/independence groups. Two search engines returning one article are not two independent sources; a citation is not independent corroboration. Preserve corrections, retractions, and contradictory evidence.

## 9. Security and privacy

Use HTTPS and reviewed host allowlists; keep secret references (not values) in config; never commit keys or log authorization headers. Use least privilege/read-only credentials, timeouts, response-size limits, bounded pagination, safe parsers, content-type checks, and no execution of downloaded files. Prevent arbitrary URL/header/path/SQL/shell injection. Treat all returned content as untrusted. Apply data minimization, retention, and redaction. Human review is required for sensitive/high-impact/bulk uses as policy dictates.

## 10. Testing and integration

Each adapter tests success, empty results, malformed shape, auth/permission failure, rate limiting, timeout, byte truncation, pagination/repeated cursor/partial failure, secret redaction, preflight rejection, lineage/dedup, and schema drift. Use recorded fixtures/mock transports. Live tests are opt-in and rate-limited; CI must not require paid credentials or uncontrolled external calls.

Integration points:
- Incoming-communication research: topic, claim, counterevidence, and cited-reference searches remain distinct; sender research separately gated.
- Fact-checking: retrieve support and counterevidence from independent lineages; never turn rank into likelihood ratios.
- Scientific/mathematical validation: locate methods/data; keep mathematical validity separate from empirical support.
- Location/spatial comparison: use official gazetteers/geospatial data; preserve datum, precision, epoch, and provenance.
- Repository/resource integration: inspect metadata and versions; discovery does not authorize installation/execution.

Downstream modules consume normalized envelopes and provenance references, not provider-specific payloads.

## 11. Data formats and database technologies

See [DATA-ARCHITECTURE.md](DATA-ARCHITECTURE.md) for the format taxonomy, database/storage families, source-family mapping, preservation architecture, ingestion patterns, and format-selection tests. See [data-format-registry.example.json](data-format-registry.example.json) for an illustrative machine-readable registry. Provider backend technologies MUST remain `unknown` unless verified by evidence; exposed serialization does not reveal internal storage.

## 12. Schema and conversion interoperability\n\nSee [CONVERSION-POLICY.md](CONVERSION-POLICY.md) for immutable schema-versioning, directional compatibility, semantic conversion classes, validation gates, and state-machine lifecycle. The reference primitives are in [python/schema_interop.py](python/schema_interop.py). They assess declared metadata only; they do not parse or convert payloads, execute code, or authorize access. Schema descriptors are validated against [schema-registry.schema.json](schema-registry.schema.json).\n\n## 13. Database interoperability and schema discovery

See [DATABASE-INTEROPERABILITY.md](DATABASE-INTEROPERABILITY.md) for storage families, capability matching, backend identification evidence, and safe connection gates. See [SCHEMA-DISCOVERY.md](SCHEMA-DISCOVERY.md) for sample-based discovery, confidence limits, and drift states. Reference implementations are in [python/database_interop.py](python/database_interop.py) and [python/schema_discovery.py](python/schema_discovery.py). Discovery remains provisional and does not change authoritative schemas.

## 14. Conversion verification

[python/conversion_verification.py](python/conversion_verification.py) provides deterministic round-trip and semantic-invariant helpers. It does not execute arbitrary converter plugins or connect to external systems. Conversion outputs must pass validation before acceptance.

## 15. Specialized format conversion

See [FORMAT-CONVERTER-ROADMAP.md](FORMAT-CONVERTER-ROADMAP.md) and [conversion-registry.example.json](conversion-registry.example.json) for specialized converter priorities and declared loss profiles. The route planner in [python/conversion_registry.py](python/conversion_registry.py) selects only READY converters, respects required semantic dimensions and allowed loss classes, and does not execute them. PLANNED entries are never selectable.

## 16. Storage-layer encoding and filesystem interoperability

See [STORAGE-ENCODING-ARCHITECTURE.md](STORAGE-ENCODING-ARCHITECTURE.md) for the distinction between volatile memory, persistent media, logical/physical sectors, filesystem allocation units, database pages, and application-level chunks. It also defines filesystem-family and database-engine crosswalks, evidence grades, safe read-only inspection boundaries, and formal inference guardrails. The machine-readable taxonomy is [storage-encoding-registry.example.json](storage-encoding-registry.example.json); the reference descriptor validator is [python/storage_encoding.py](python/storage_encoding.py). This module does not parse raw disks or claim physical placement from logical offsets.

## 17. Rollout

1. Approve contracts, registry schema, and policy vocabulary.
2. Integrate behind the existing state-machine host interface.
3. Add one mock-tested general search and one structured domain-source adapter.
4. Add scholarly and government/statistical profiles.
5. Add repository, archive, feed, and bulk-manifest adapters.
6. Add persistent provenance/lineage storage.
7. Add scheduled retrieval only after rate limits, corrections, retention, cancellation, and audit are implemented.
8. Enable further providers only after current terms, schema, and tests are reviewed.


## Storage translation and equivalence

See [STORAGE-EQUIVALENCE-MODEL.md](STORAGE-EQUIVALENCE-MODEL.md) for independent equivalence dimensions, bounded claim statuses, translation records, and cross-format/database examples. A successful byte comparison does not establish semantic or operational equivalence; a semantic mapping does not establish byte or physical identity. The reference validator is `python/equivalence_model.py` and is exercised by `tests/test_equivalence_model.py`. This is a claim-validation framework, not an automated certification engine.


## 18. Governed storage translation workflow

See [TRANSLATION-WORKFLOW.md](TRANSLATION-WORKFLOW.md) for the lifecycle that connects translation planning to review, authorization, execution recording, and independent verification. The reference state machine is [python/translation_workflow.py](python/translation_workflow.py), with deterministic tests in [tests/test_translation_workflow.py](tests/test_translation_workflow.py).

A planner result maps to a workflow state; it does not authorize action. BLOCKED routes cannot be approved around, but a changed route or revised requirements may be submitted for a new assessment. NEEDS_EVIDENCE accepts additional evidence without changing the old assessment; reassessment is required. Conditional assumptions require explicit acceptance by an approver distinct from the requester. Execution is separately recorded and successful execution moves only to VERIFYING. VERIFIED requires an independent verifier, evidence references, and explicit passing results for every dimension in the approved test plan.

The reference event log is immutable in memory only. Production integration must provide durable append-only storage, authenticated identities, signed/traceable approvals, policy-version snapshots, authorization expiry, connector-side enforcement, and rollback/recovery controls. No external operation is performed by this state-machine module.


## 19. Requirements compiler and contradictory findings

See [REQUIREMENTS-TO-TESTS.md](REQUIREMENTS-TO-TESTS.md) and [python/translation_requirements.py](python/translation_requirements.py). Declared preservation properties and operational requirements compile into the required independent equivalence dimensions and named tests. Unknown properties or operations remain unresolved and prevent assessment readiness unless explicitly classified with a documented rationale.

The governed workflow accepts scoped evidence findings alongside an assessment. A contradiction concerning a requested property forces BLOCKED, even if the route planner reports READY. An inconclusive finding downgrades an otherwise reviewable result to NEEDS_EVIDENCE. Findings must identify the exact assessed scope, a requested property, and an evidence reference. Supportive evidence does not by itself prove other dimensions or authorize progression. The relevant tests are in [tests/test_translation_requirements.py](tests/test_translation_requirements.py) and [tests/test_translation_workflow.py](tests/test_translation_workflow.py).

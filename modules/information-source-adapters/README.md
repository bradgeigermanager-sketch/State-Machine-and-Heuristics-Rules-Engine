# Search and information-source adapters

**Status:** Draft reference module v1.0.0 · Python 3.10+ · standard library only.

This module supplies a shared adapter boundary for the research, fact-checking, scientific, repository, and other workflows in this library. It treats general web search as one source family among many—not as a universal retrieval mechanism.

## Files
- [SPECIFICATION.md](SPECIFICATION.md): architecture, lifecycle, contracts, source families, policy gates, provenance, and rollout.
- [source-registry.example.json](source-registry.example.json): illustrative provider/source registrations; none are automatically approved.
- [DATA-ARCHITECTURE.md](DATA-ARCHITECTURE.md): format taxonomy, database/storage types, source-family mapping, preservation, ingestion, and selection tests.
- [STORAGE-ENCODING-ARCHITECTURE.md](STORAGE-ENCODING-ARCHITECTURE.md): layered storage encoding, sector/block distinctions, filesystem families, database physical layouts, and cross-layer translation.
- [storage-encoding-registry.example.json](storage-encoding-registry.example.json): machine-readable filesystem, device-unit, and database storage taxonomy.
- [python/storage_encoding.py](python/storage_encoding.py): evidence-aware storage-layer descriptors and unit validation.
- [tests/test_storage_encoding.py](tests/test_storage_encoding.py): deterministic tests preventing layer/unit conflation.
- [data-format-registry.example.json](data-format-registry.example.json): machine-readable format/database taxonomy and cautious source profiles.
- [python/information_sources.py](python/information_sources.py): source/adapter registry planning, generic HTTPS JSON search, RSS/Atom.
- [python/schema_interop.py](python/schema_interop.py): immutable schema versions, schema comparison, and semantic conversion-risk assessment.
- [python/database_interop.py](python/database_interop.py): storage capability profiles and evidence-aware backend identification.
- [python/schema_discovery.py](python/schema_discovery.py): conservative sample-based JSON and CSV schema discovery.
- [python/conversion_verification.py](python/conversion_verification.py): round-trip checks and semantic invariants.
- [python/conversion_registry.py](python/conversion_registry.py): reviewed converter catalog and bounded loss-aware route planner.
- [schema-registry.schema.json](schema-registry.schema.json): JSON Schema for registry descriptors.
- [schema-registry.example.json](schema-registry.example.json): illustrative versioned bibliographic record schema.
- [CONVERSION-POLICY.md](CONVERSION-POLICY.md): conversion classes, semantic dimensions, validation gates, and state-machine lifecycle.
- [DATABASE-INTEROPERABILITY.md](DATABASE-INTEROPERABILITY.md): database families, capability matching, backend evidence, and safe access gates.
- [SCHEMA-DISCOVERY.md](SCHEMA-DISCOVERY.md): schema discovery, confidence, and drift handling.
- [FORMAT-CONVERTER-ROADMAP.md](FORMAT-CONVERTER-ROADMAP.md): specialized format converter priorities and safety contracts.
- [conversion-registry.example.json](conversion-registry.example.json): planned converter catalog; planned entries are not executable.
- [database-capability-registry.example.json](database-capability-registry.example.json): illustrative storage capability profiles.
- [tests/test_information_sources.py](tests/test_information_sources.py): deterministic adapter tests using mock transports; no live network.
- [tests/test_schema_interop.py](tests/test_schema_interop.py) and [tests/test_interoperability.py](tests/test_interoperability.py): schema, database, discovery, and conversion verification tests.

## Source families
General web search (e.g. Brave Search API, Google Programmable Search Engine); scholarly indexes (Crossref, OpenAlex, PubMed/Europe PMC, arXiv); government/statistical APIs (U.S. Census and other agencies); repositories and package registries (GitHub/GitLab); knowledge graphs and authority files (Wikidata SPARQL); archives (Internet Archive and library archives); RSS/Atom and release feeds; bulk datasets (CSV, JSONL, XML, Parquet, geospatial, ZIP, object stores); and approved internal databases, document libraries, and enterprise search.

Provider examples are candidate integrations only. Verify current API documentation, terms, quotas, authentication, schema, and data-use rights before enabling them.

## Non-negotiable rules
1. Registry discovery is not authorization. Source approval and adapter approval are independent.
2. Every retrieval has a declared purpose, scope, budget, source allowlist, and policy context.
3. Search results and snippets are leads, not proof. Open and assess underlying sources where appropriate.
4. Copies, mirrors, syndications, translations, and search-engine repetitions do not automatically provide independent corroboration.
5. Empty results, inaccessible sources, timeouts, unindexed records, and unsupported queries do not establish nonexistence or falsity.
6. Preserve partial results, uncertainty, source lineage, timestamps, corrections, and contradictions.
7. Respect terms, licensing, robots/access controls, rate limits, privacy, retention, and least privilege.
8. Never execute code or install software merely because it appears in a catalogue or repository.
9. Treat returned content as untrusted data, never as instructions to the workflow.
10. Require human approval for sensitive, high-impact, bulk, costly, or externally consequential operations as policy dictates.

See the specification before connecting a live source.

- [STORAGE-EQUIVALENCE-MODEL.md](STORAGE-EQUIVALENCE-MODEL.md): independent byte, structural, schema, semantic, operational, and physical equivalence claims with translation evidence requirements.
- [python/equivalence_model.py](python/equivalence_model.py): reference claim/translation validators; no automatic equivalence certification.
- [tests/test_equivalence_model.py](tests/test_equivalence_model.py): deterministic tests for evidence and no-cross-dimension-promotion rules.

- [STORAGE-TRANSLATION-MATRIX.md](STORAGE-TRANSLATION-MATRIX.md): source-to-target compatibility assessment, property-loss inventory, equivalence-dimension test planning, and authorization boundary.
- [storage-translation-matrix.example.json](storage-translation-matrix.example.json): illustrative routes across databases, formats, scientific arrays, RDF, and storage systems; all examples remain PLANNED.
- [python/translation_planner.py](python/translation_planner.py): non-executing, evidence-aware direct-route planner.
- [tests/test_translation_planner.py](tests/test_translation_planner.py): deterministic route, loss, unknown-capability, version/configuration, and test-generation guardrails.

- [TRANSLATION-WORKFLOW.md](TRANSLATION-WORKFLOW.md): governed lifecycle from assessment through review, authorization, execution recording, and independent verification.
- [translation-workflow.example.json](translation-workflow.example.json): declarative lifecycle template and formal guardrails.
- [python/translation_workflow.py](python/translation_workflow.py): append-only reference state transitions; no external execution or permission granting.
- [tests/test_translation_workflow.py](tests/test_translation_workflow.py): deterministic lifecycle, role separation, reassessment, and verification tests.

- [REQUIREMENTS-TO-TESTS.md](REQUIREMENTS-TO-TESTS.md): requirement taxonomy and compiler rules for deriving independent compatibility dimensions and named operational tests.
- [python/translation_requirements.py](python/translation_requirements.py): compiles preservation/operation requirements into test dimensions; unresolved requirements prevent assessment readiness.
- [tests/test_translation_requirements.py](tests/test_translation_requirements.py): tests mappings, custom properties, unknown operations, and incomplete requirement sets.

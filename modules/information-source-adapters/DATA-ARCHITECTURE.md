# Information formats, database types, and storage architecture

**Version:** 1.0.0-draft

This document is the companion taxonomy for the information-source adapter module. It distinguishes the format a provider exposes from the database or storage system behind it. A provider may expose JSON over HTTP while storing data in PostgreSQL, a document database, a search index, object storage, or a proprietary system. Unless the provider documents its backend, register the backend as `UNKNOWN`; do not infer it from the API format.

## 1. Five distinct layers

1. **Source/publisher:** organization, collection, dataset, repository, feed, or service that publishes or controls the information.
2. **Access interface/protocol:** HTTPS API, REST, GraphQL, SPARQL, OData, SQL, JDBC/ODBC, SFTP, object-store API, RSS/Atom, filesystem, or controlled bulk export.
3. **Exchange/serialization format:** JSON, XML, CSV, HTML, RDF, GeoJSON, Parquet, PDF, etc.
4. **Storage/database technology:** relational, document, graph, key-value, search index, time-series, object storage, warehouse/lakehouse, vector, or unknown/proprietary.
5. **Semantic/domain model:** scholarly work, statistical observation, geospatial feature, person/organization authority record, repository commit, event, document, scientific array, etc.

Do not collapse these into a single `format` field. For example, a SPARQL endpoint is an access interface; RDF/Turtle is a representation; a triple store is a storage technology; an ontology defines semantic meaning.

## 2. Format taxonomy

| Format family | Common formats / examples | Typical processing and cautions |
|---|---|---|
| Plain text and markup | TXT, Markdown, HTML, XHTML, SGML | Preserve encoding, language, markup, extraction method, and original bytes when rights permit. HTML is not equivalent to extracted text. |
| Structured records | JSON, JSON-LD, NDJSON/JSONL, XML, YAML, CBOR, Protocol Buffers, Avro | Preserve schema/version, namespaces, field types, null vs absent, ordering where meaningful, and unknown fields. JSON-LD carries linked-data semantics. |
| Tabular exchange | CSV, TSV, XLSX, ODS, fixed-width text | Preserve delimiter, quoting, encoding, header mapping, units, locale, null conventions, sheet/range, and data dictionary. Spreadsheet formulas and displayed values are distinct. |
| Analytical columnar | Apache Parquet, ORC, Arrow IPC/Feather | Preserve schema, logical/physical types, row groups, partitions, compression, statistics, and snapshot. Arrow is often an interchange/in-memory format, not itself a database. |
| Scientific arrays and multidimensional | NetCDF, HDF5, Zarr, FITS, GRIB, DICOM (medical imaging) | Preserve dimensions, coordinate systems, units, calibration, metadata, chunking, missing-value conventions, and domain standards. Access and use may require additional controls. |
| Geospatial/vector/raster | GeoJSON, Shapefile, GeoPackage, FlatGeobuf, KML, GML, GeoTIFF, Cloud Optimized GeoTIFF, LAS/LAZ | Preserve CRS/EPSG, axis order, datum, precision, geometry validity, time/epoch, units, and feature attributes. Shapefile is a multi-file dataset. |
| Graph and semantic web | RDF/XML, Turtle, N-Triples, N-Quads, TriG, JSON-LD, OWL, SKOS, CSV edge/node lists, GraphML | Preserve subject/predicate/object, named graph, URI identity, literals/datatype/language, provenance, ontology/version, and qualifiers. |
| Documents and page images | PDF, PDF/A, DOCX, ODT, PPTX, EPUB, TIFF, JPEG, PNG | Separate source file from OCR/text extraction; preserve page/slide boundaries, embedded tables/images, rendition, checksum, and rights. |
| Audio/video | WAV, FLAC, MP3, MP4, WebM, MPEG-TS, WebVTT, SRT | Preserve codec/container distinction, timestamps, language, transcript provenance, time offsets, and access/consent limits. |
| Software and package artifacts | source archives, Git objects, wheels, jars, containers, SBOM, lockfiles | Preserve immutable digest, commit/tag, signature, license, dependency graph, build provenance; never execute merely on retrieval. |
| Archives and bundles | ZIP, TAR, GZIP, 7z, BagIt, WARC, ISO images | Preserve manifest, member paths, checksums, archive metadata, decompression limits, and path traversal protections. |

A file extension is only a hint. Validate content type and signatures safely; never trust the filename alone. Some formats are containers or bundles containing several inner formats.

## 3. Database and storage technology taxonomy

| Technology family | Examples | Best suited to | Adapter and preservation concerns |
|---|---|---|---|
| Relational SQL | PostgreSQL, MySQL, MariaDB, SQLite, SQL Server, Oracle | Normalized records, transactions, constraints, joins | Schema, keys, constraints, isolation, migrations, views, stored procedures, timezone and collation. |
| Document databases | MongoDB, CouchDB, Firestore | Nested semi-structured records | Schema evolution, document IDs, indexes, consistency, export semantics. |
| Key-value stores | Redis, DynamoDB key-value patterns, RocksDB | Fast lookup, state, cache, session/checkpoint data | Key namespace, TTL, serialization, durability, eviction, consistency; caches are not canonical archives. |
| Wide-column stores | Cassandra, ScyllaDB, HBase, Bigtable | High-volume partitioned records and event-like data | Partition key, clustering order, consistency, compaction, tombstones, retention. |
| Graph databases | Neo4j, JanusGraph, Amazon Neptune | Traversal across entities and relationships | Node/edge identity, direction, labels, properties, constraints, graph snapshot, provenance. |
| RDF triple/quad stores | GraphDB, Apache Jena/Fuseki, Virtuoso, RDF4J | Ontologies, linked data, semantic queries | Named graphs, RDF dataset, entailment regime, ontology version, inference provenance. |
| Search/index engines | Elasticsearch, OpenSearch, Solr, Meilisearch | Full-text retrieval, filtering, ranking, faceting | Index is often derived and rebuildable; preserve source docs, analyzer/mapping version, scoring config, index time, and refresh lag. |
| Time-series databases | InfluxDB, TimescaleDB, VictoriaMetrics, Prometheus | Timestamped measurements and monitoring | Event time vs ingest time, precision, units, tags/labels, retention, downsampling, late-arriving data. |
| Object storage / data lakes | S3-compatible stores, Azure Blob, Google Cloud Storage, filesystem/object stores | Large immutable files, media, snapshots, bulk datasets | Object key, version ID, checksum, content type, retention/immutability, manifest, access policy. |
| Warehouses | BigQuery, Snowflake, Redshift, Synapse | Governed analytical queries and large-scale aggregates | Table/view identity, SQL dialect, partitioning, cost, snapshots, query lineage, materialization. |
| Lakehouse/table formats | Apache Iceberg, Delta Lake, Apache Hudi | Large analytical datasets with schema evolution and snapshots | Table metadata, manifest lists, snapshot IDs, transaction log, schema/partition evolution. |
| Vector databases/indexes | pgvector, Milvus, Qdrant, Weaviate, Pinecone | Similarity retrieval over embeddings | Embedding model/version, dimensions, distance metric, chunking, source span, index build; similarity is not factual verification. |
| Ledger/event log | Kafka, Redpanda, append-only logs, event stores | Ordered events, replay, state reconstruction | Topic/partition/offset, ordering scope, schema registry, retention, replay semantics, idempotency. |
| Proprietary/unknown | Undocumented vendor backend | Any | Register only observed interface and known constraints; backend remains unknown until verified. |

Categories can overlap: PostgreSQL is relational and can host JSONB, PostGIS, full-text, and vector extensions. A lakehouse may use object storage plus a table format and query engine. Record multiple capabilities rather than forcing one label.

## 4. Source family × exposed formats × likely storage patterns

These are common patterns, not claims about each provider's private infrastructure. Record only verified backend facts.

| Source family | Common exposed interfaces and formats | Possible storage patterns / notes |
|---|---|---|
| Search engines | REST/JSON, HTML result pages, sometimes RSS | Proprietary distributed search/index systems; usually treat backend as unknown. Results point to external sources. |
| Scholarly metadata | REST/JSON, XML, JATS, Crossref deposit XML, RIS, BibTeX, CSV exports | Relational/document stores and search indexes are common implementation choices; provider backend often unknown. Preserve DOI/PMID/arXiv IDs and versions. |
| Government/statistical | REST/JSON, CSV, XML, SDMX, XLSX, GeoJSON, shapefiles, bulk ZIP | Relational systems, warehouses, object storage, geospatial databases, and static files. Preserve table/vintage/methodology. |
| Repositories/package registries | Git smart HTTP/SSH, REST/GraphQL JSON, Git bundles, tar/zip, OCI manifests, SPDX/CycloneDX SBOM | Git object stores, relational metadata, object storage, package/blob stores, search indexes. Immutable hashes are key. |
| Knowledge graphs/authority | SPARQL, RDF serializations, JSON-LD, entity JSON | RDF triple/quad stores or graph databases; some use relational backends. Preserve named graphs and inference policy. |
| Archives | CDX, WARC, metadata JSON/XML, PDF/HTML/media, BagIt | Object storage, file systems, relational/catalog databases, search indexes. Capture metadata differs from original content. |
| Feeds | RSS/Atom XML, JSON Feed, webhooks | Often backed by a publishing CMS or relational store; backend is usually not observable. Persist item IDs and checkpoints. |
| Large data portals | CSV/TSV, Parquet, ORC, JSONL, NetCDF, HDF5, GeoTIFF, ZIP | Object storage/data lakes, warehouses, relational catalogs, lakehouse tables. Manifest and snapshot identity are essential. |
| Internal document systems | PDF, Office formats, HTML, JSON APIs, email formats | Object storage plus relational metadata, document DB, search index, or vendor platform. Authorization must follow the connected principal. |

## 5. Database adapters are not file parsers

Use separate adapter capabilities:
- **Protocol adapters:** HTTP, GraphQL, SPARQL, OData, SQL, JDBC/ODBC, SFTP, object storage.
- **Format parsers:** JSON, XML, CSV, Parquet, PDF/OCR, NetCDF, GeoPackage, RDF, WARC, etc.
- **Database adapters:** SQL dialects, document query APIs, graph query languages, search query DSLs, time-series APIs.
- **Storage adapters:** object listing/get/version, filesystem, archive readers, immutable blob stores.
- **Transformers:** extraction, normalization, schema mapping, chunking, OCR, geocoding, unit conversion.

Do not build one giant adapter that both authenticates to every service and parses every file type. Compose small, independently versioned capabilities. A SQL connection does not imply permission to export a whole database; a parser does not grant rights to process a file.

## 6. Canonical preservation and normalized records

Maintain two complementary layers:

**A. Evidence-preserving source layer**
- Original retrieved bytes or a permitted immutable source reference.
- SHA-256 or stronger content digest, media type, byte length, source/version identifier.
- Retrieval time, provider-declared publication/update time, license/rights, access class.
- Parser/extractor name and version, extraction status, and transformation lineage.
- Source-specific metadata, retained without destructive normalization.

**B. Queryable normalized layer**
- Stable source/document/record identifiers.
- Common metadata envelope and typed domain fields.
- Search indexes, graph projections, relational tables, or analytical tables as appropriate.
- Links to original evidence, extracted text, chunks, entities, and derived records.
- Rebuildable indexes and projections, never silently treated as the original.

Never normalize away distinctions such as absent vs null, zero vs unknown, local time vs UTC, event time vs ingestion time, original vs corrected version, source assertion vs inferred relationship.

## 7. Storage selection and routing rules

Choose a storage target based on workload, not fashion:
- Transactions, referential integrity, and multi-table joins → relational SQL.
- Flexible nested records with document-level access → document database.
- High-throughput partitioned events → event log or wide-column/time-series store.
- Relationship traversal → graph or RDF store, with explicit provenance.
- Full-text retrieval → search index as a derived projection, retaining source records separately.
- Large immutable files and datasets → object storage/data lake with manifests and checksums.
- Analytical scans and aggregates → columnar files plus warehouse/lakehouse.
- Similarity candidate retrieval → vector index, always linked to source spans and embedding model.
- Workflow state/checkpoints → transactional state store or durable event log, not an expiring cache alone.

A hybrid architecture is normal. Avoid unnecessary duplication, but do not force incompatible workloads into one database. Establish one authoritative owner for each record class and document which copies are caches, projections, replicas, or derived products.

## 8. Machine-readable registry fields

Each source profile SHOULD declare:
- `access_interfaces[]`: protocol, endpoint pattern, auth scheme reference, query capability.
- `exchange_formats[]`: media type, serialization, schema/version, compression, encoding.
- `storage_profile`: `technology`, `product`, `confidence`, `evidence_ref`, `observed_at`; use `unknown` when not verified.
- `data_model`: relational/document/graph/event/tabular/array/geospatial/document/etc.
- `dataset_profile`: schema URI/version, identifiers, partitions, units, CRS, time semantics.
- `volume_profile`: typical/max record and object size, update frequency, estimated bytes, pagination/bulk mode.
- `change_profile`: immutable/versioned/mutable, snapshots, changelog, deletion/correction semantics.
- `retention_and_rights`: license, access class, retention, redistribution, personal/sensitive data handling.
- `ingestion_profile`: incremental/full snapshot, watermark/cursor, idempotency key, checksum, retry policy.
- `query_profile`: filter/sort/join/traversal/aggregation support, consistency and freshness.
- `lineage_profile`: publisher, upstream dependencies, mirror/syndication groups, transformation lineage.

No provider backend, data size, schema, license, or update cadence may be guessed. Store evidence and confidence for claims about source characteristics.

## 9. Format and database selection tests

Before selecting an adapter or destination, run these tests:
1. Is the format known from a trusted content type/signature, not just filename?
2. Is the schema documented and versioned? If not, can safe inference be recorded as provisional?
3. Are null, missing, empty, zero, units, encoding, timezone, and locale semantics preserved?
4. Is the dataset single-file, multi-file, partitioned, chunked, nested, or streamed?
5. Is random access required, or is sequential streaming sufficient?
6. Are checksums, snapshots, immutable IDs, or change feeds available?
7. Does the storage technology support the required transactions, consistency, joins, graph traversals, or analytical scans?
8. Are volume, cardinality, latency, concurrency, and cost within budget?
9. Are access, licensing, retention, and privacy permissions valid for both source and destination?
10. Can the result be traced back to exact source bytes/version and parser version?
11. Can derived indexes be rebuilt without losing the original?
12. Are transformations reversible or explicitly recorded as lossy?

If any required property is unknown, return a typed uncertainty/approval state rather than silently choosing a default.

## 10. Incremental ingestion patterns

Support distinct patterns:
- Full snapshot with manifest and checksum.
- Cursor/page-based incremental API.
- Time watermark with overlap window and deduplication.
- Change-data capture or event stream.
- Feed polling with stable item IDs and checkpoint.
- Object-store manifest/delta files.
- Repository commit/release polling.
- Archive capture polling.

Each run records start/end watermark, overlap, cursor, pages, inserted/updated/deleted/unchanged counts, failed partitions, and completion status. Deletion must be distinguished from absence, access loss, tombstone, and source outage. Reconcile only when the source's deletion semantics are understood.

## 11. Security and operational controls

Use read-only credentials by default; separate metadata discovery from content retrieval and bulk export. Enforce row/tenant scope, object prefix scope, query cost, bytes, file count, archive expansion ratio, parser CPU/memory, and retention budgets. Prevent decompression bombs, archive path traversal, XML external entity attacks, unsafe deserialization, SQL injection, and malicious document/parser payloads. Do not execute macros, scripts, notebooks, binaries, or repository code as part of ingestion.

## 12. Initial implementation order

1. JSON/XML/CSV/HTML and RSS/Atom, with robust schema and provenance metadata.
2. SQL read-only adapter abstraction and object-storage manifest adapter.
3. Parquet/Arrow, ZIP/TAR/WARC and large-file streaming.
4. Scholarly formats (JATS, RIS, BibTeX) and government formats (SDMX, GeoJSON).
5. RDF/Turtle/JSON-LD and SPARQL.
6. Geospatial and scientific arrays (GeoPackage, GeoTIFF, NetCDF, HDF5, Zarr).
7. Document extraction/OCR and media transcript pipelines.
8. Search, graph, time-series, warehouse/lakehouse, and vector database connectors as separate modules.

This is a capability roadmap, not a requirement to install every database or parser. Select based on real source coverage and workload evidence.

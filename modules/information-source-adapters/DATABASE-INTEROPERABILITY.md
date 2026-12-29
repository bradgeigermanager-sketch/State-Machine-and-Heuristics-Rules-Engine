# Database and storage interoperability

**Status:** Draft. Profiles describe capabilities and trade-offs, not claims about a particular deployment.

## Distinguish the layers
A source endpoint is not necessarily a database. A response format does not reveal its backend. Record source, access protocol, serialization, logical model, storage family, concrete technology, deployment, and supporting evidence separately.

## Storage families and candidate technologies

| Family | Examples | Strengths | Cautions |
|---|---|---|---|
| Relational SQL | PostgreSQL, MySQL, MariaDB, SQLite, SQL Server, Oracle | Transactions, constraints, joins | Vendor SQL and migrations differ |
| Document | MongoDB, CouchDB, Firestore | Nested flexible records | Cross-document constraints vary |
| Key-value | Redis, DynamoDB patterns, RocksDB | Fast keyed access | Query flexibility and durability differ |
| Wide-column | Cassandra, ScyllaDB, HBase, Bigtable | Distributed high-volume access | Partition-key/query-first design |
| Property graph | Neo4j, JanusGraph, Neptune | Relationship traversal | Query/model differences |
| RDF triple/quad | Jena/Fuseki, GraphDB, Virtuoso, RDF4J | RDF, named graphs, SPARQL | Reasoning profiles differ |
| Search index | Elasticsearch, OpenSearch, Solr, Meilisearch | Full text and relevance | Not authoritative transactional storage |
| Time series | InfluxDB, TimescaleDB, Prometheus | Time-indexed observations | Retention/downsampling semantics |
| Object storage | S3-compatible, Azure Blob, Google Cloud Storage | Durable original artifacts | Not a relational query engine |
| Warehouse | BigQuery, Snowflake, Redshift, Synapse | Analytical queries | Cost and freshness need governance |
| Lakehouse tables | Iceberg, Delta Lake, Hudi | Versioned analytical tables | Table format is not an engine |
| Vector | pgvector, Milvus, Qdrant, Weaviate, Pinecone | Similarity retrieval | Similarity is not factual proof |
| Event log | Kafka, Redpanda | Replayable change streams | Retention/delivery semantics vary |
| Embedded/file | SQLite, DuckDB, LMDB | Portable local processing | Concurrency and file boundaries matter |

A product may span several families. Classify deployed capabilities, not just a product label.

## Capability matching
Declare workload requirements for transactions, constraints, joins, document queries, key lookup, partitioned scan, graph traversal, SPARQL, full text, time range, object get/put, versioning, analytical scan, vector similarity, event replay, change feed, snapshot export. Also specify read/write intent, consistency, latency, scale, query shape, retention, access, cost, portability, and recovery. A recommendation does not authorize a connection.

## Backend identification
Default backend identity is UNKNOWN. Identify a concrete technology only from direct high-confidence evidence: official declaration, authenticated server handshake, or verified connection metadata. Endpoint paths, JSON shape, SQL guesses, extensions, headers, and resemblance are insufficient alone. Conflicting direct evidence produces CONFLICTING_EVIDENCE.

## Safe connection gates
1. Require registered source, approved adapter, purpose, principal, and exact scope.
2. Default to read-only credentials and bounded time, rows, bytes, and cost.
3. Separate metadata inspection, record retrieval, and writes.
4. Use parameterized queries and provider-specific safe query builders.
5. Prohibit DDL, DML, stored procedures, extensions, triggers, and admin commands without separate explicit approval.
6. Preserve query identity, redacted parameters, snapshot context, count, truncation, and errors.
7. Treat empty results as query/snapshot-specific, not proof of nonexistence.
8. Enforce tenant boundaries, minimization, privacy, retention, and audit.

The reference preflight helper is not a SQL parser or authorization grant. Enforce read-only access at the database principal and connector boundary.

## Hybrid canonical architecture
- Original artifacts and checksums in object/content-addressed storage.
- Canonical metadata, identifiers, schema versions, retrieval records, and provenance in relational tables.
- Graph/RDF store for explicit relationships and semantic assertions when justified.
- Search indexes as rebuildable retrieval projections.
- Vector indexes as derived aids linked to source artifacts and embedding model/version.
- Event log for replay/audit when justified.
- Warehouse/lakehouse for analytics with source snapshot and table version.

Derived indexes need a rebuild/recovery strategy. No one database needs to own every representation.

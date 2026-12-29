# Storage translation and equivalence model

**Status:** Draft contract v1.0.0. This defines claims and evidence requirements; it does not automatically compare arbitrary storage systems.

## 1. Why equivalence is multidimensional

A conversion can preserve meaning while changing bytes, schema, structure, metadata, and operational behavior. A file copy can preserve bytes while losing ACLs, alternate streams, resource forks, sparse allocation, timestamps, or snapshot history. A database export can preserve selected rows while omitting indexes, constraints, triggers, transaction history, permissions, and engine-specific behavior.

Therefore, never use the unqualified statement "equivalent" without identifying the dimension, scope, method, and evidence.

## 2. Independent equivalence dimensions

| Dimension | Question | Evidence examples | Does not establish |
|---|---|---|---|
| Physical | Is the same physical object/region and identity being compared within a defined scope? | Device identity, acquisition scope, stable identifiers where supported | Byte identity, semantic identity |
| Byte | Are the compared byte sequences identical? | Cryptographic digest over the same declared byte scope; length and algorithm | Same metadata, meaning, physical placement |
| Structural | Do parsed structures and relationships match under a declared model? | Parser-versioned tree/record/graph comparison | Same serialization bytes or meaning |
| Schema | Do types, nullability, constraints, keys, units, defaults, and relationships match? | Versioned schema comparison and migration validation | Same actual records or meaning |
| Semantic | Does the information mean the same thing under declared vocabularies, units, identity, time, and context? | Domain-aware comparison, mapping review, invariants, independent validation | Byte, physical, or operational identity |
| Operational | Do specified operations produce equivalent observable outcomes? | Conformance tests for explicitly listed operations and preconditions | Unlisted operations, performance, failure behavior |

These dimensions are independent. A claim in one dimension must never automatically promote another dimension.

### Physical equivalence is especially constrained

A logical file or database export normally cannot establish physical equivalence. Device remapping, RAID, virtualization, copy-on-write, SSD flash translation layers, thin provisioning, cloud abstractions, and encryption make physical placement opaque or unstable. Only claim physical equivalence when the same physical scope and identity are independently established, and state exactly what "same" means. In most migrations the correct status is NOT_ESTABLISHED.

### Byte equivalence

A digest match supports byte identity only when:
- the algorithm is declared;
- both digests cover the same complete byte scope;
- acquisition/read errors are ruled out or recorded;
- the compared objects are immutable for the comparison interval, or snapshots are used;
- the digest implementation and evidence are retained.

A digest match does not prove authenticity, correctness, safety, or semantic equivalence. A digest mismatch does not by itself explain which transformation caused the difference.

### Structural and schema equivalence

Compare parsed structures with explicit parser versions and options. Schema comparisons must include more than field names: types, precision, nullability, defaults, constraints, keys, units, collations, time zones, ordering guarantees, graph names, language tags, and identity rules where relevant.

### Semantic equivalence

Semantic comparisons require domain-specific rules. Examples:
- timestamps: instant versus local wall time, timezone, calendar, precision;
- numbers: decimal precision, scale, rounding, units, significant figures;
- missingness: absent field, explicit null, empty string, zero, unknown, not applicable;
- identity: stable identifier versus display label or natural key;
- geography: coordinate reference system, axis order, datum, geometry validity;
- graphs: named graph, blank-node scope, datatype and language tags;
- time series: sample interval, aggregation, gaps, interpolation, retention;
- vectors: embedding model/version, dimensions, normalization, distance metric, chunk provenance.

Similarity is not equivalence. Approximate matches must be labeled with tolerance, metric, threshold, and false-positive/false-negative limitations.

### Operational equivalence

Test only a declared operation set and preconditions, such as create, read, update, delete, query, ordering, transaction/rollback, concurrent access, backup/restore, and error handling. A successful smoke test is not proof of full operational equivalence. Performance equivalence is a separate measured claim with workload, environment, and statistical method.

## 3. Claim statuses

- PROVEN: required evidence is attached and the claim is bounded to its stated scope.
- CONDITIONAL: claim depends on explicit assumptions or environmental conditions.
- NOT_ESTABLISHED: evidence is insufficient or the dimension was not tested.
- CONTRADICTED: available evidence conflicts with the claim.

Unknown is not false. Absence of a test is not a failed test. A successful test in one dimension does not prove another.

## 4. Translation record contract

Every translation records:
- source and target layer;
- method identifier and exact version;
- source and target technology/version/configuration;
- input/output identifiers and content digests where applicable;
- scope, timestamps, and snapshot/transaction boundary;
- assumptions and preconditions;
- preserved and omitted properties;
- reversibility: bijective, conditional, lossy, or unknown;
- parser/converter versions and options;
- evidence references, test results, and unresolved limitations.

A translation is not bijective if any declared property is omitted, collapsed, normalized, or made ambiguous. If null/empty/absent distinctions collapse, report that loss. If the conversion cannot be reversed without external context, it is not bijective.

## 5. Cross-format and database examples

| Conversion | Likely claim boundaries |
|---|---|
| JSON ↔ JSONL | Can preserve record semantics with explicit top-level shape, duplicate-key, number, ordering, and null policies; byte identity is not expected |
| CSV ↔ Parquet | Requires explicit types, null/empty conventions, decimal precision, timestamp/timezone, column order, and schema; otherwise semantic/schema equivalence is not established |
| XLSX → CSV | Usually lossy: formulas, formatting, multiple sheets, merged cells, comments, validation, and workbook metadata may be omitted |
| RDF N-Quads ↔ relational tables | Requires explicit mapping for named graphs, blank nodes, literals, language tags, datatypes, and identity |
| HDF5/NetCDF → tabular | Often lossy unless dimensions, coordinates, units, fill values, attributes, chunking, and missingness are represented |
| PostgreSQL → SQLite | Logical rows may be mappable, but types, sequences, extensions, concurrency, isolation, constraints, procedures, and operational semantics need separate checks |
| Database backup → restore | Verify engine/version compatibility, transaction consistency, object inventory, constraints, row counts, checksums, and restore behavior |
| Filesystem copy → object store | Bytes may match while ACLs, locking, rename, hard links, sparse files, xattrs, and timestamp semantics differ |

These are examples, not blanket claims about every converter or deployment.

## 6. Formal guardrails

1. No equivalence claim without a dimension and explicit scope.
2. No PROVEN claim without evidence references.
3. CONDITIONAL requires named assumptions.
4. Physical PROVEN requires independently established same physical identity and scope.
5. Byte PROVEN requires a digest match over the same declared byte scope.
6. Operational PROVEN requires explicit tested operations.
7. No promotion between dimensions.
8. No bijective translation with declared omissions.
9. Lossy conversions must list omitted/collapsed properties.
10. Conflicting evidence blocks a PROVEN claim until resolved.
11. Tolerance-based matching must state metric, threshold, units, and limitations.
12. Tests not run remain NOT_ESTABLISHED, not failed or passed.

## 7. Implementation boundary

The reference module validates claim shape and basic evidence requirements. It does not compute digests, inspect databases, parse formats, test devices, or certify equivalence. Those functions must be implemented by specialized adapters with independent tests and explicit authorization.

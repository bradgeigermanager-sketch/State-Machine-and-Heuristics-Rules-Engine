# Storage translation matrix and test planner

**Status:** Draft contract v1.0.0. This module assesses declared routes; it does not execute conversions, copy data, connect to storage systems, or certify equivalence.

## 1. Purpose and boundary

The matrix is a structured starting point for asking whether a particular source-to-target translation can meet a declared purpose and scope. It is not a universal compatibility chart. A technology pair (for example, NTFS and ext4) does not establish which features are enabled, which versions are in use, or which data properties matter.

The reference planner in `python/translation_planner.py` evaluates one explicitly declared direct route. It returns a plan status, known preservation, known loss, unresolved properties, prerequisites, and a test plan. It never invokes a converter or adapter.

## 2. Required request context

Every assessment requires:
- exact source and target technology identifiers;
- source and target versions, where known;
- configuration references (for example, feature inventories or deployment manifests);
- a concrete purpose;
- a bounded scope (dataset, snapshot, objects, schemas, operations, or time range);
- required preservation properties;
- required equivalence dimensions;
- named operational tests when operational equivalence is requested.

An absent value remains unknown. Do not silently substitute a product default or infer deployment configuration from a technology name.

## 3. Route declarations

Each route states:
- implementation status: IMPLEMENTED, PLANNED, or UNSUPPORTED;
- properties declared preserved, lost, or unknown;
- assumptions, prerequisites, and evidence references;
- equivalence dimensions tested;
- exact operations tested for operational claims.

These three property sets are mutually exclusive. An unlisted property is unresolved—not preserved. A PLANNED route is not executable and cannot be treated as ready. Profiles are version/configuration sensitive and require review against authoritative product documentation and the actual deployment.

## 4. Planner outcomes

| Status | Meaning | Decision implication |
|---|---|---|
| READY | Declared implemented route covers all requested properties and dimensions with evidence and configuration context | Eligible for a separate authorization/review stage; not permission to execute |
| CONDITIONAL | A route exists but named assumptions or incomplete configuration context remain | Resolve assumptions or explicitly allow conditional assessment |
| NEEDS_EVIDENCE | A required property, version, evidence reference, equivalence dimension, or operation is unresolved/untested | Gather evidence and rerun; do not infer success |
| BLOCKED | No route exists, route is unsupported, or a required property is declared lost | Choose another route, redesign mapping, or revise requirements through explicit approval |

A planner status is not a factual conclusion about data already converted. It is a preflight assessment of the declared route metadata.

## 5. Test generator

The planner creates a dimension-specific test plan without promoting claims:
- **Physical:** establish same physical identity and scope independently; logical copies ordinarily cannot pass this test.
- **Byte:** compare cryptographic digests over identical, declared byte scopes.
- **Structural:** compare parsed structures using identified parser versions/options.
- **Schema:** compare types, constraints, keys, units, nullability, defaults, collation, and relationships.
- **Semantic:** test domain mappings, units, identity, temporal meaning, missingness, coordinate systems, and other domain invariants.
- **Operational:** test only explicitly named operations and preconditions (for example, backup/restore, transaction rollback, concurrent update, locking, or atomic rename).

If the request selects only schema, the plan contains only schema tests. Passing one dimension never establishes another. Operational tests are generated for named operations only; a general label such as "works" is not a test specification.

## 6. Important loss and uncertainty categories

Examples of properties that must be separately inventoried when relevant:
- Filesystems: ACLs, ownership, hard links, symbolic links/reparse points, alternate streams, resource forks, extended attributes, sparse extents, compression, encryption, snapshots, case sensitivity, timestamps, locking, atomic rename, quotas.
- Databases: constraints, indexes, triggers, procedures, sequences/identity, extensions, collations, isolation, concurrency, transaction history, permissions, generated columns, partitioning, replication, backup/restore semantics.
- Formats: duplicate keys, number precision, field order, absent/null/empty distinctions, units, coordinate reference systems, graph identity, language tags, dimensions, attributes, fill values, chunking, and references.

The list is not exhaustive. A property relevant to the purpose must be declared explicitly. Unknown is not equivalent to lost, but unknown is also not preserved.

## 7. Formal guardrails

1. No route is selected by technology names alone.
2. No READY result without an implemented route, declared preservation for every required property, evidence references, version/configuration context, and required dimension/operation coverage.
3. Any required property declared lost blocks the route.
4. Unknown or unlisted required properties require evidence.
5. PLANNED and UNSUPPORTED routes are never READY.
6. Missing version evidence requires further evidence.
7. Missing configuration context prevents an unconditional READY result.
8. Operational equivalence is limited to named tested operations and their preconditions.
9. Equivalence dimensions remain independent.
10. A plan never executes conversion, writes storage, changes permissions, or grants authorization.
11. A READY plan is not approval to perform a migration; authorization and execution controls remain separate state-machine transitions.
12. A failed or unrun test must not be represented as a passed test.

## 8. Current illustrative matrix

See [storage-translation-matrix.example.json](storage-translation-matrix.example.json). It includes database, serialization, scientific array, RDF, and filesystem/object-storage examples. Every example route is PLANNED. These examples deliberately identify likely unknowns rather than imply compatibility guarantees.

## 9. Tests

`tests/test_translation_planner.py` covers missing routes, loss blocking, unknown and unlisted properties, planned-route exclusion, missing versions/configuration, named operational tests, dimension isolation, duplicate routes, purpose/scope requirements, and non-execution. The tests use local declarations only; no storage system or converter is invoked.

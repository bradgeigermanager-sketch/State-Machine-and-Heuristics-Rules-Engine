# Schema registry and format-conversion policy

**Status:** Draft v1.0.0. This defines governance and assessment contracts, not a universal file converter.

## Schema registry

A schema is an immutable identity/version pair. Changes create a new version; never overwrite an existing descriptor. Record schema ID, version, media type, authoritative schema URI, fingerprint, fields, types, requiredness, nullability, semantic roles, units, compatibility policy, lifecycle status, evidence, owner, and approval.

A field's technical type is not its full meaning. A number may represent a count, rate, coordinate, currency, or measurement with a unit.

## Compatibility

Compatibility is directional. Unknown-field behavior must be declared as UNKNOWN, IGNORE, PRESERVE, or REJECT; do not assume older readers ignore fields they do not recognize. When this behavior is UNKNOWN, the comparison is conservative.
- **Backward:** new schema can read data written under the old schema.
- **Forward:** old schema can read data written under the new schema.
- **Full:** both directions.
- **Incompatible or unknown:** migration or review is required.

Adding an optional field can be backward-compatible; forward compatibility additionally requires the old reader to ignore or preserve unknown fields. Removing a field is backward-compatible only when the new reader tolerates unknown fields, and forward-compatible only when old readers did not require it. Type, unit, nullability, and semantic-role changes require review. These are conservative rules; actual behavior depends on the serialization and consumer contract.

## Conversion classes

| Class | Meaning | Default treatment |
|---|---|---|
| LOSSLESS | All declared required semantics have explicit preservation paths and no unverified assumptions. | May proceed after ordinary adapter, rights, and purpose gates. |
| CONDITIONALLY_LOSSLESS | Preservation depends on assumptions, mappings, or validation. | Require validation evidence and approval where policy requires. |
| LOSSY | Required semantics are discarded, collapsed, rounded, or irreversibly changed. | Block when those semantics matter; otherwise require explicit acceptance and record losses. |
| UNSUPPORTED | No reviewed converter or declared preservation path. | Do not execute. |

A successful parse/export is not proof of a lossless conversion. Classification applies to the intended semantic contract, not merely byte-level validity.

## Semantic dimensions

Use extensible identifiers for identity/version, field types, null/missing/empty/zero distinctions, ordering/duplicates, units/precision, timezone/granularity, coordinate reference system/axis order, geometry topology, language/datatype tags, graph direction/qualifiers/named graphs, provenance/citations, document page/slide boundaries, formula vs displayed value, binary encoding, constraints, partition/snapshot metadata, uncertainty/suppression metadata, and access/rights metadata.

Each converter declares what it preserves, may preserve, or destroys. Unknown dimensions remain unknown.

## Typical conversion risks

| Transformation | Typical classification | Risk |
|---|---|---|
| JSON object to canonical JSON | Conditional | Number handling, duplicate keys, order expectations, null/missing distinctions. |
| CSV to relational table | Conditional | Encoding, delimiter, quoting, nulls, types, locale, schema. |
| Parquet to CSV | Often lossy | Nested types, logical metadata, decimal precision, partition/row-group metadata. |
| RDF dataset to a single graph serialization | Potentially lossy | Named graph context and dataset structure may be lost. |
| GeoPackage to plain CSV | Lossy for spatial use | Geometry, CRS, spatial index, and feature semantics. |
| PDF to extracted text | Lossy | Layout, images, tables, page coordinates, OCR uncertainty. |
| XLSX to CSV | Often lossy | Multiple sheets, formulas, styles, data validation, displayed-vs-formula values. |
| NetCDF to CSV | Usually lossy | Dimensions, coordinates, attributes, units, and chunking. |

These are defaults, not immutable judgments. Specialized target representations may preserve more if the converter proves it.

## Conversion plan contract

Record exact input identity/version/checksum/media type/schema; target format/schema/destination; converter ID/version/configuration fingerprint; required semantic dimensions; preservation/loss/assumption declarations; resource budget; rights/privacy/security/approval; validation plan; rollback/rebuild strategy; and output lineage.

Never mutate or replace the source. Store output as a new derived artifact linked to its exact input and transformation.

## Validation gates

Before execution:
1. Identify format using trusted media type and safe signature inspection; extension alone is insufficient.
2. Resolve exact schema/version or mark inferred schema provisional.
3. Validate source and preserve validation errors.
4. Specify semantic requirements for the downstream task.
5. Resolve converter implementation/version and reviewed capability profile.
6. Assess loss, assumptions, and unsupported semantics.
7. Check permissions, license, privacy, destination policy, and resource limits.
8. Obtain approval for lossy or conditionally lossless operations where required.

After execution:
1. Validate target structure and schema.
2. Compare record counts, identifiers, duplicates, null/missing values, and aggregates.
3. Verify units, precision, temporal semantics, CRS, and domain invariants.
4. Verify output checksum and provenance.
5. Record actual losses, warnings, rejected records, and validation evidence.
6. Mark accepted, partial, rejected, or needs-review. Never silently accept an unvalidated output.

## State-machine lifecycle

DISCOVERED -> SCHEMA_IDENTIFIED -> SCHEMA_VALIDATED -> CONVERSION_PLANNED -> POLICY_CHECKED -> APPROVED -> EXECUTING -> OUTPUT_VALIDATED -> ACCEPTED

Holding/terminal states include SCHEMA_UNKNOWN, SCHEMA_DRIFT, NEEDS_MIGRATION, NEEDS_APPROVAL, BLOCKED, PARTIAL, REJECTED, CANCELLED, and FAILED. Every transition requires evidence. Conversion success alone cannot produce ACCEPTED; output validation is mandatory.

## Implementation boundary

The reference module performs deterministic schema comparison and semantic-risk assessment only. It does not fetch remote schemas, parse payloads, execute conversions, access databases, or grant permission. Provider and format adapters remain separate; the workflow host invokes approved converter implementations.

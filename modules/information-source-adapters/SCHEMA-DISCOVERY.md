# Schema discovery and drift detection

**Status:** Draft. Discovery output is provisional until reviewed against source documentation, explicit schema artifacts, or validated records.

## Process
1. Identify format using trusted media type and safe signature inspection; extension is only a hint.
2. Preserve original bytes, checksum, source identity, retrieval time, and parser version.
3. Select a reviewed parser. Unsupported formats return an explicit unsupported status.
4. Sample under byte, row, nesting, and time limits; record sampling strategy and coverage.
5. Infer candidate paths, observed types, presence, nulls, empty values, examples, and confidence.
6. Compare inferred structure with the registered schema version.
7. Report drift separately from malformed input, partial response, or new source version.
8. Require approval before changing an authoritative schema or applying migration.

## Semantics and limits
- Missing field, explicit null, empty string, empty array, zero, and false are distinct.
- A sample cannot prove requiredness across the full source.
- A sample cannot reliably infer business meaning, units, currency, CRS, timezone, privacy class, license, or identifier scope.
- Type unions and mixed records must be reported rather than silently coerced.
- Nested arrays, XML namespaces, spreadsheet formulas, RDF entailments, geospatial systems, and binary formats need specialized logic.
- Small or biased samples reduce confidence.

## Drift states
NO_DRIFT, ADDITIVE_OPTIONAL_FIELD, NEW_REQUIRED_FIELD, FIELD_REMOVED, TYPE_CHANGED, NULLABILITY_CHANGED, UNIT_OR_SEMANTIC_CHANGED, NESTED_SHAPE_CHANGED, UNKNOWN_DRIFT, MALFORMED_SOURCE.

Drift does not automatically authorize migration. It may reflect provider release, query projection, partial response, malformed record, or sampling artifact.

The reference supports conservative JSON and explicitly delimited CSV inspection only. It does not parse XML, XLSX, Parquet, RDF, PDF, geospatial, scientific, or binary data. Every successful result is INFERRED_NEEDS_REVIEW.

# Specialized format converter catalog and rollout

**Status:** Draft. The registry is a planning and policy layer. A listed format does not mean a parser/converter is implemented or approved.

## Converter states
- READY: implementation exists, is tested, has a reviewed capability profile and a concrete implementation reference, and can be considered by route planning.
- PLANNED: desired integration; never selected for execution.
- NEEDS_REVIEW: implementation or semantics require review.
- DISABLED: deliberately unavailable.

Route planning considers only READY converters, required semantic dimensions, allowed conversion classes, and a bounded number of hops. It never executes converters or grants access.

## Format families and implementation priorities

| Family | Formats | Priority | Core preservation concerns |
|---|---|---|---|
| Structured text | JSON, JSONL/NDJSON, XML | High | Duplicate keys, number precision, null/missing, namespaces, ordering |
| Tabular | CSV, TSV, XLSX, ODS | High | Headers, types, empty/null, formulas, sheets, merged cells, locale |
| Columnar | Parquet, ORC, Arrow | High | Logical types, decimals, nested data, metadata, partition/snapshot |
| Geospatial | GeoJSON, GeoPackage, Shapefile, GeoTIFF, COG | High | CRS, axis order, geometry dimensions/topology, feature IDs, precision |
| Semantic graph | RDF/XML, Turtle, N-Triples, N-Quads, TriG, JSON-LD | High | Named graphs, blank nodes, language/datatype tags, qualifiers |
| Scientific arrays | NetCDF, HDF5, Zarr, FITS, GRIB | Medium-high | Dimensions, coordinates, units, attributes, missing-value conventions |
| Documents | PDF/PDF-A, DOCX, ODT, PPTX, EPUB | Medium-high | Page/slide boundaries, layout, tables, images, formulas, extraction confidence |
| Archives | ZIP, TAR, GZIP, BagIt, WARC | High | Member paths, checksums, metadata, nesting, decompression limits |

## Implementation sequence

1. Structured JSON/JSONL and CSV/TSV with strict preconditions and round-trip fixtures.
2. XLSX/ODS with explicit formula-vs-cached-value and multi-sheet preservation.
3. Parquet/Arrow with logical type, decimal, nested-field, and metadata checks.
4. GeoJSON/GeoPackage with CRS and geometry invariants.
5. RDF serializations with dataset-aware named-graph round trips.
6. NetCDF/Zarr/HDF5 with dimension, coordinate, unit, and fill-value validation.
7. PDF/document extraction as explicitly lossy evidence extraction, retaining source pages and coordinates.
8. Archive readers with path traversal, symlink, decompression bomb, nested archive, and checksum safeguards.

## Required adapter contract

Every concrete converter registers:
- source and target media types, parser/converter versions, and implementation reference;
- exact supported feature subset and unsupported features;
- required semantic dimensions, preserved/maybe-preserved/destroyed dimensions;
- preconditions, resource bounds, determinism, reversibility, and license constraints;
- test fixtures and golden outputs;
- round-trip tests plus domain-specific invariants;
- security review for parser risks and untrusted inputs.

No extension-only format detection. Preserve original bytes and checksum. Conversion writes a new derived artifact and never replaces the source.

## Special cautions

- XML parsing must disable external entities and DTD processing or use a hardened parser.
- Spreadsheet formulas must not be executed; distinguish formula text from cached display values.
- PDF text extraction/OCR is not a lossless conversion and must preserve page identity, coordinates, and confidence.
- Geospatial transformations must declare CRS, axis order, datum, coordinate epoch where applicable, and precision.
- RDF graph-only serialization may drop named graph context; use dataset-capable formats when named graphs matter.
- Scientific array conversions must preserve dimension names/order, coordinate variables, units, fill values, and attributes.
- Archive inspection must not extract files by default. Reject path traversal and enforce decompressed-size, member-count, nesting, and time limits.

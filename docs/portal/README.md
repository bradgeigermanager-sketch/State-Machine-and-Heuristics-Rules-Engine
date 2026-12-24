# Workflow & Template Library Portal

The portal is a static, read-only browser for reusable workflow resources. It supports text search, collection filtering, source previews, JSON Schema summaries, and navigation among resources that explicitly reference one another.

## Collections

- Workflow templates — `workflow-generator/templates/`
- Workflow examples — `workflow-generator/examples/`
- Procedure specifications — `workflow-generator/specifications/`
- JSON schemas — `workflow-generator/schemas/`
- Ontology and element models — `workflow-generator/ontology/`

## Catalogue and resource relationships

`scripts/build_portal_catalog.py` creates a deterministic catalogue pinned to the exact commit used for the build. Each resource records its category, repository path, extension, byte size, and commit-pinned source and GitHub links.

For JSON files with schema-like structure, the builder adds a compact summary: title, description, declared type, top-level property names and types, required/optional status, and direct property-level `$ref` values. The browser displays this as a readable schema outline; it is an inspection aid, not a replacement for full JSON Schema validation.

The builder also detects two kinds of explicit repository references:
1. repository-relative paths written in catalogued text files;
2. JSON Schema `$ref` values that resolve to another catalogued file.

A relationship is emitted only if the target exists in the generated catalogue. Each edge records source path, target path, relationship type, and the detection basis. The portal shows incoming and outgoing links. This is a conservative navigation graph, not inferred semantic equivalence, dependency execution order, or proof that two elements are compatible. Fragment-only references are intentionally not represented as separate file edges.

The browser loads the local catalogue rather than scanning the GitHub Contents API at runtime. Source previews are fetched from commit-pinned raw URLs and inserted as text, never interpreted or executed. If a browser blocks a preview, direct source links remain available.

## Validation and publication

- `.github/workflows/portal-preview.yml` tests and builds a preview artifact on the development branch. It does **not** deploy to the public Pages environment.
- `.github/workflows/pages.yml` builds the catalogue and deploys the site from `main`.
- The public site is published only from `main`, after reviewed changes are integrated and GitHub Pages is configured to use GitHub Actions.

The preview artifact is available from the successful GitHub Actions run for 14 days. It is a downloadable build artifact, not a public preview URL.

## Scope and safety

The portal is a read-only documentation and resource browser. It does not instantiate, validate, approve, authorize, schedule, or execute workflows. Schema summaries are not validation results. A displayed template, schema, relationship, or procedure is not permission to run it.

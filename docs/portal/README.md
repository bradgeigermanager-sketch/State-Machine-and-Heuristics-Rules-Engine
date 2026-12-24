# Workflow & Template Library Portal

The portal is a static, read-only browser for reusable workflow resources.

## Collections
- Workflow templates — `workflow-generator/templates/`
- Workflow examples — `workflow-generator/examples/`
- Procedure specifications — `workflow-generator/specifications/`
- JSON schemas — `workflow-generator/schemas/`
- Ontology and element models — `workflow-generator/ontology/`

## Catalogue and previews

`scripts/build_portal_catalog.py` walks the configured collections and creates a deterministic JSON catalogue. Each entry includes its category, path, extension, byte size, and source links pinned to the exact commit used for the build. The browser loads this local catalogue rather than calling the GitHub Contents API at runtime. This avoids API rate limits and prevents the catalogue from silently drifting to a different branch revision.

The portal fetches source text from the commit-pinned raw URL and inserts it as text; it does not interpret or execute repository content. If a browser blocks the preview, the direct source link remains available.

## Validation and publication

- `.github/workflows/portal-preview.yml` builds and validates a preview artifact on the development branch. It does **not** deploy to the public Pages environment.
- `.github/workflows/pages.yml` builds the same catalogue and deploys the site from `main`.
- The public site is published only from `main`, after reviewed changes are integrated and GitHub Pages is configured to use GitHub Actions.

The preview artifact is available from the successful GitHub Actions run for 14 days. It is a build artifact, not a public preview URL.

## Scope and safety

The portal is a read-only documentation and resource browser. It does not instantiate, validate, approve, authorize, schedule, or execute workflows. Those capabilities remain separate framework responsibilities. A displayed template is not permission to run it.

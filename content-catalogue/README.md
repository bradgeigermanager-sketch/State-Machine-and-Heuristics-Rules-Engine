# Content Audit and Catalogue — v1

This directory is an additive, reviewable inventory of the repository's existing material. It does not move, rename, rewrite, delete, or supersede any source file.

## Scope

- `main-file-inventory.csv`: all 239 tracked blobs present on `main` at the time this catalogue was generated.
- `draft-pr-content-inventory.csv`: changed-file paths from draft PR #2 (49 paths) and draft PR #3 (4 paths). These are deliberately kept separate from the main-branch inventory because they are not part of the same baseline.
- `classification-and-review-method.md`: taxonomy, review workflow, maturity labels, and known limitations.

## Important interpretation

The collection labels in the CSV are preliminary filename/path-based triage, not verified descriptions of file contents. Every row is marked "Not yet content-reviewed". File hashes and sizes identify the exact main-branch blobs inventoried. Re-run the inventory after material repository changes.

## Preservation rules

1. Preserve source files and their history.
2. Never infer that a numbered or similarly named file is a duplicate or superseded without comparing contents and context.
3. Keep proposals, specifications, examples, implementations, tests, and research distinct.
4. Record relationships as evidence-backed links (revision-of, implements, tests, elaborates, depends-on, example-of, domain-adaptation-of).
5. Do not promote a proposal to canonical specification merely because it is newer or longer.
6. Keep draft PR material explicitly separate until reviewed and accepted.

## Content reviews

- [Review 01 — Repository identity and core architecture](content-review-01-architecture-and-core-concepts.md): identifies the distinct architecture families, entrypoint problems, shared-kernel candidates, and unresolved design tensions.
- [Review 02 — Numbered overview series](content-review-02-numbered-overview-series.md): groups the 42 numbered files by actual content, maps their conceptual dependencies, and identifies validation and governance questions.
- [Review 03 — Executable implementations](content-review-03-executable-implementations.md): compares PR #1 and PR #2, records CI evidence, identifies integration boundaries, and flags the case RESUME replay issue.
- [Component relationship registry](component-relationship-registry.json): machine-readable preliminary component, source, test, relationship, and open-finding records.

## Next steps

1. Read and extract metadata from each source file.
2. Review the numbered `overview_*.md` series in coherent batches.
3. Compare overlapping architecture/specification documents.
4. Identify reusable domain-independent components and domain-specific applications.
5. Create an evidence-backed relationship register and subject indexes.
6. Validate implementation claims against code and tests before assigning maturity.

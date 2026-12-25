# Repository Raw-Source Retrieval and Cataloging Procedure

**Procedure ID:** RSRCP-001  
**Version:** 1.0.0  
**Status:** Draft for review  
**Companion tool:** tools/repository-raw-source-catalog.html  
**Schema:** schemas/repository-raw-source-catalog.schema.json

## Purpose
Create a reproducible inventory and provenance record for every tracked file in a Git repository, then retrieve current and historical file contents without changing source material.

## Definitions
- **Tracked file / blob:** A file object present in the selected Git tree.
- **Raw content:** Unrendered file bytes/text at one exact ref or commit. A raw URL is not evidence of originality.
- **Current version:** The file state at the selected commit.
- **Historical version candidate:** A file state associated with a commit that changed that path.
- **Document family:** Files with evidence of shared lineage or purpose.
- **Canonical version:** A governance designation requiring explicit evidence and human approval; never inferred from filename, timestamp, or apparent completeness alone.

## Required record fields
For each file, preserve path, object type, mode, Git blob SHA, size when available, browse URL, raw URL, contents API URL, path-history URL, retrieval status, retrieval timestamp, content hash verification result, historical commit references, family ID, relationship status, and evidence notes.

## Procedure
1. **Resolve repository.** Record owner, repository, visibility, requested ref, resolved commit SHA, default branch, and discovery timestamp. Stop dependent operations if repository/ref cannot be resolved.
2. **Enumerate complete tree.** Request the recursive Git tree at the resolved commit. Count only entries with type=blob. Preserve path, mode, SHA, and size. If GitHub reports truncated=true, record a partial inventory and use a recursive directory-by-directory fallback; never report full coverage until reconciled.
3. **Construct URLs.** For each exact returned path, construct GitHub browse, raw-content, contents API, commit-history, and code-search URLs. Encode ref and path safely; preserve slash separators in paths.
4. **Retrieve current raw content.** Inventory every blob, but retrieve content in bounded batches or on demand. Skip binaries and files above the configured size limit unless a separate binary-safe process is approved. Preserve exact text and line endings; do not normalize. Where Web Crypto is available, compute the Git blob SHA-1 over the byte sequence 'blob ' + byte-count + NUL + content bytes and compare it to the tree SHA. Record failures explicitly.
5. **Enumerate historical versions.** For each selected path, paginate the GitHub commits endpoint filtered by that path. Record commit SHA, committer date, first-line message, commit URL, and raw URL pinned to that SHA. A history lookup capped by API pagination or rate limits is partial, not complete.
6. **Group related files.** Assign stable family IDs only with evidence. Use candidate labels such as candidate_same_document, candidate_revision, candidate_duplicate, alternate_format, translation, or derived_artifact. Record evidence and confidence. Keep uncertain files separate.
7. **Assess provenance.** Compare content, blob hashes, commit chronology, parent relationships, file history, references, and user-supplied context. Similar names or dates are discovery clues, not proof. Mark a canonical version only after explicit review and rationale.
8. **Validate.** Check repository/ref resolution, tree completeness, unique paths, blob SHA presence, URL construction, retrieval status, history pagination, recorded errors, and unsupported canonical claims.
9. **Export and preserve.** Export JSON as structured source of truth and CSV as review-friendly inventory. Save outputs to a draft branch or designated audit location; never overwrite original files. Include run timestamp, selected ref, resolved commit SHA, tool/schema versions, and completeness status.
10. **Review and reconcile.** Compare inventory counts against GitHub tree counts and previous runs. Report added, removed, renamed, modified, and unchanged paths. Do not treat a rename as confirmed unless Git history/evidence supports it.

## Stop / failure rules
- 401/403: access denied or rate limited; preserve status and retry only when appropriate.
- 404: resource/ref/path not found; do not silently substitute another branch.
- 429 or secondary rate limit: stop requests, record retry guidance, preserve partial results.
- Network/CORS failure: mark blocked; offer direct GitHub/raw links for manual authorized retrieval.
- Truncated tree/history: mark partial and continue only with a documented fallback.
- Binary or oversized file: retain inventory and URLs; mark content retrieval skipped.
- SHA mismatch: retain both values, mark mismatch, and investigate encoding/ref assumptions; never overwrite evidence.

## HTML tool-library contract
The companion HTML is a read-only tool library. Each section with a data-tool attribute has a machine-readable TOOL comment specifying INPUT, OUTPUT, validation, stop rules, and next step. Its JavaScript engine wires the tools without embedding repository-specific paths. The JSON catalog is the durable record; browser storage is only a working cache.

## Security and preservation
Do not paste access tokens into the page, export secrets, or expose private repository contents in public Pages. The current browser implementation supports public unauthenticated GitHub retrieval. Private repositories require an authenticated connector or separate secured workflow. This retrieval tool does not write to GitHub.

## Completion criteria
An audit may be called complete only when the selected ref resolves, the recursive tree is not truncated or a documented fallback reconciles it, all blob paths are inventoried, every record has a blob SHA and source URLs, and all failures/omissions are explicitly accounted for. Raw content retrieval and historical-history coverage are separate metrics and must not be conflated with inventory completeness.

## Controlled batch operation

The HTML tool includes sequential batch controls for current raw files and per-path commit histories. Set a conservative batch size (default 5), run one batch, review errors and rate-limit responses, then repeat until no eligible items remain. Do not run large batches blindly. Current raw text is stored in the exported JSON catalog; each file's blob SHA can be checked against the Git tree when browser cryptography is available.

History enumeration records commit-specific raw URLs for each version candidate. It does not automatically download every historical file body: historical repositories can contain many thousands of versions, so download a specific historical raw body only when it is needed, or define a separate bounded archival job with storage and rate-limit controls. This keeps "all paths inventoried", "all histories enumerated", and "all version bodies downloaded" as three distinct completion measures.

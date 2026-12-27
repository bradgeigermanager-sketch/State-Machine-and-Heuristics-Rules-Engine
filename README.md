# State Machine, Heuristics and Rules Engine

This repository is a working library of state-machine and rules-engine concepts, decision and policy models, workflow/process/procedure frameworks, reusable templates, navigation implementations, examples, datasets, and related research notes.

It contains material at different stages of maturity. The presence of a document in this repository does not by itself mean that its ideas are implemented, tested, approved, or mutually consistent. Use each source document's own context and revision history when evaluating it.

## Browse the repository

The generated Repository Portal turns the source tree into a searchable reading experience with curated entry points, content categories, individual rendered pages, and source links pinned to the build commit.

- **Repository Portal:** available from the repository's GitHub Pages site after a successful deployment.
- **Browse source files:** use the [repository file tree](https://github.com/bradgeigermanager-sketch/State-Machine-and-Heuristics-Rules-Engine).
- **Portal metadata:** [`.repository-portal.yml`](.repository-portal.yml).
- **Portal generator:** [`scripts/build_repository_portal.py`](scripts/build_repository_portal.py).
- **Portal build workflow:** [`.github/workflows/static.yml`](.github/workflows/static.yml).

## Suggested starting points

1. [Architecture](architecture.md) — the repository's architecture document and layered model.
2. [Consolidated system specification](system_specification.md) — a detailed specification with a canonical example and policy hierarchy.
3. [Workflow/process/procedure tracker generation, version 2](overview_network_workflow_process_procedure_tracker_generation_2.md) — a domain-agnostic model built around items, processes, stages, gates, branches and evidence.
4. [Reusable template library](overview_network_templates_library.md) — design templates for consistency, topology, knowledge, failure, observability and related concerns.
5. [System taxonomy](overview_network_system_taxonomy.md) — identity, addressing, topology and knowledge concepts.
6. [Multidimensional navigation implementation](nd_nav.py) and its [explanation](nd_nav_explanation.md).

## Repository content families

- Architecture and system specifications.
- Workflow, process, procedure and tracker-generation models.
- Policy, permission, evidence, accountability and governance models.
- Network, topology, identity, routing and knowledge models.
- Reusable design templates and taxonomies.
- Python navigation implementations and examples.
- CSV datasets and structured tables.
- Additional concept overviews and research notes.

## Portal generation and publication

The portal is generated from the checked-out source commit. It does not rewrite source documents and does not execute repository code. Markdown is sanitized before rendering; code and data files are displayed as escaped text. A manifest records included files, hashes, classifications, exclusions and warnings.

Pull requests build a preview only. The Pages deployment job is restricted to pushes or manual runs on `main`. A successful preview is not equivalent to publication approval or a successful production deployment.

## Working principles

- Preserve original source files and their revision history.
- Distinguish proposals, conceptual models, specifications, implementations and tested behavior.
- Treat classifications as navigation aids, not endorsements.
- Keep evidence, assumptions, uncertainty and unresolved contradictions visible.
- Prefer explicit source links and version-pinned references over untraceable summaries.

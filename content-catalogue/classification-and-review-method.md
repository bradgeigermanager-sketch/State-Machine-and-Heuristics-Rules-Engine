# Classification and Review Method

## 1. Purpose

Create a navigable, evidence-backed catalogue of the repository without disturbing its source materials. The catalogue is an organizational layer, not a replacement architecture.

## 2. Working collections

| Collection | Includes | Key review question |
|---|---|---|
| Core architecture and contracts | Architecture, specifications, shared types, interfaces | What is authoritative, and at what scope? |
| State machines and lifecycle | States, transitions, events, guards, lifecycle models | What behavior is modeled and what is executable? |
| Rules, policy and decision systems | Rules, constraints, policy hierarchy, scoring, selection, permissions | What is a rule versus a heuristic, policy, or decision procedure? |
| Heuristics, evidence and uncertainty | Classifiers, estimates, source credibility, evidence and confidence | How are uncertain inputs represented and challenged? |
| Workflow and process generation | Stages, gates, branches, templates, trackers, procedures | How are requirements transformed into a validated process? |
| Knowledge graphs, networks and topology | Nodes, edges, identity, ancestry, routing, spatial relations | Which graph concepts are generic versus domain-specific? |
| LLM tools and interfaces | HTML toolkits, query constructors, multi-LLM interfaces | Which tools are modular, composable, and machine-readable? |
| Domain applications | Legal, moderation, media, accounting, games, institutional processes | Which reusable mechanisms are embedded in a particular domain? |
| Structured datasets | CSV and other data files | What schema, provenance, licensing, and validation apply? |
| Software and validation | Python, HTML, tests, CI, validators | Does the implementation match a specification? |
| Research and conceptual material | Exploratory and scientific documents | What is hypothesis, analogy, evidence, or established result? |
| Governance and operations | Security, audit, provenance, observability, migration | What safeguards and operational guarantees are required? |

A source may have one primary collection and multiple secondary tags. Avoid forcing a single category where the document genuinely spans multiple subsystems.

## 3. Maturity labels

Use separate maturity and authority fields.

### Maturity
- **Exploratory** — idea, question, sketch, or research note.
- **Proposed** — a suggested design not yet accepted.
- **Specified** — requirements or behavior are described sufficiently for implementation.
- **Implemented** — code or configuration exists.
- **Tested** — relevant tests demonstrate stated behavior.
- **Operational** — used in a functioning workflow or deployment, with evidence.
- **Deprecated** — explicitly replaced or no longer recommended.
- **Unverified** — evidence is insufficient to assign a stronger label.

### Authority
- **Canonical** — explicitly designated as authoritative for a defined scope.
- **Supporting** — explains, elaborates, or provides evidence for a canonical source.
- **Experimental** — candidate design or implementation.
- **Historical** — retained for provenance and comparison.
- **Unassigned** — authority has not yet been determined.

Do not equate recency, length, version-like filenames, or implementation presence with canonical authority.

## 4. Relationship vocabulary

Use explicit, directional relationships with source evidence:
- `supersedes` / `superseded-by`
- `revises` / `revised-by`
- `implements` / `implemented-by`
- `tests` / `tested-by`
- `elaborates` / `elaborated-by`
- `depends-on` / `dependency-of`
- `example-of`
- `domain-adaptation-of`
- `duplicates` (only after substantive comparison)
- `conflicts-with` (include the exact conflicting claims or requirements)

Every relationship should cite a file path and, where practical, heading or line range.

## 5. Review record fields

For each file, progressively add:
- stable catalogue ID;
- path, blob hash, size, format;
- title and concise content summary;
- primary collection and secondary tags;
- domain(s);
- maturity and authority;
- version/date evidence (including uncertainty);
- inputs, outputs, entities, data contracts;
- dependencies and related files;
- implementation/test evidence;
- duplicate/revision/conflict candidates;
- security, privacy, safety, and provenance considerations;
- reviewer, review date, confidence, and unresolved questions.

## 6. Review sequence

1. Establish repository-wide baseline and preserve hashes.
2. Review root architecture, README, changelog, system specification, and implementation outline together.
3. Review numbered overview documents in numerical order; extract title, purpose, key concepts, and references before deciding relationships.
4. Review named overview documents by subject clusters (state machine/moderation; workflow/process; decision/policy; topology/knowledge; provenance/identity; LLM tools; domain applications; research).
5. Review datasets against their schemas, references, and consuming documents.
6. Review source code and tests against the specifications they claim to implement.
7. Resolve conflicts and version relationships explicitly; preserve unresolved disagreements as open issues.
8. Generate indexes and portal pages from the registry rather than maintaining disconnected hand-written lists.

## 7. Current limitations

The v1 main inventory classifications are generated from filenames and paths only. They are intentionally provisional. The draft PR inventory records changed paths only; it does not merge their content into the main baseline. Content-level review, duplicate detection, version reconciliation, and implementation validation remain outstanding.

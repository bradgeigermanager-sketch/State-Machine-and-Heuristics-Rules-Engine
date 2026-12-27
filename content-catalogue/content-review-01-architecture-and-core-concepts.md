# Content Review 01 — Repository Identity and Core Architecture

**Baseline reviewed:** `main` at commit `de5c5fba3c02eec8c2b41890390f743d9d88c0ed` (2026-12-27).
**Scope:** Root entrypoints and selected architecture, taxonomy, workflow, policy, moderation, identity, and topology documents.
**Status:** Content-level preliminary review. Findings are analytical proposals, not accepted architectural changes.

## 1. Executive finding

The repository is a multi-workstream design corpus, not yet a single coherent engine. Several documents describe useful abstractions, but they operate at different levels and in different domains. The repository should be organized as a family of related specifications and domain modules, with a small shared kernel, rather than forcing every document into one monolithic architecture.

## 2. Entry-point and identity problems

### 2.1 Root README is not a usable entry point

- `README.md` is only a heading naming the repository.
- Lowercase `readme.md` describes a specific film-title research tool library, including Kanopy/Hoopla/library/ILL/rent/buy checks and browser presets.
- That lowercase document is not a repository-wide overview and may be confused with the root entry point on case-insensitive systems and by GitHub readers.
- The film-title toolkit should be documented as a domain application/toolkit, not as the identity of the entire repository.

**Recommendation:** Keep both original files intact for now. Later create a proper repository overview and explicitly disambiguate the title-research toolkit documentation. Do not rename/delete either file until references and case-sensitivity implications have been checked.

### 2.2 Architecture document claims broader authority than its demonstrated scope

`architecture.md` calls itself the single source of truth and defines a six-layer Fact-Checked Decision Engine. Its engine inventory includes fact-checking, uncertainty, temporal validity, source credibility, legal/risk analysis, probability, liability, adversarial review, audit, precedent, and scenario engines.

That is a coherent proposed architecture for an evidence-grounded decision application. It does not, by itself, describe all the other material in this repository (workflow generation, moderation, identity/addressing, graph topology, or the film-title toolkit).

**Recommendation:** Narrow its declared authority to the fact-checking/evidence decision subsystem, or explicitly document its relationship to a broader repository-level architecture. Do not let one subsystem document silently govern unrelated workstreams.

## 3. Distinct architectural bodies found

### A. Evidence-grounded fact-checking and decision analysis

Primary source: `architecture.md`.

Core concepts:
- atomic, checkable propositions;
- source preservation and provenance;
- evidence for, against, and missing;
- uncertainty and confidence;
- temporal validity and expiry;
- independent review and adversarial challenge;
- immutable corrections and audit history;
- human review for high-stakes decisions.

This is a substantive evidence and decision pipeline. Its verdict taxonomy and source-rating rules need separate validation before they are treated as general-purpose truth machinery.

### B. Policy, permission, evidence and accountability workflow engine

Primary source: `system_specification.md` (v4.9.R).

Core concepts:
- workflows, people, roles, organizations, policies and permissions;
- policy hierarchy and conflict resolution;
- gates, evidence, expected value, accountability and incentives;
- canonical worked example `wf_042` (leak repair).

This is more specific and operational than a generic state-machine specification. It describes a governed workflow/policy application and should be treated as its own domain specification or reference implementation.

**Open specification issue:** It states a policy hierarchy (Law > Contract > Host > Employer > Team > Location > Project) while also stating that limits use the most-specific stricter rule. These may be compatible if they apply to different policy dimensions, but the resolver must define the precedence rule per policy type, tie-breaking, conflict handling, exceptions, and provenance. A single universal “highest wins” rule would be underspecified.

### C. Domain-agnostic process and tracker generation

Primary source: `overview_network_workflow_process_procedure_tracker_generation_2.md`.

Core concepts:
- Item, Stage, Gate, Branch, Evidence;
- seven-step process-generation method;
- ownership, time limits, evidence requirements and derived statuses;
- tracker and board views.

This is a process-modeling and workflow-generation method. It is complementary to, but not identical with, a finite-state machine. A stage sequence may be compiled into a state machine, but gates, branches, evidence, ownership, and deadlines need explicit semantics.

### D. State machine and rule-driven moderation

Primary sources:
- `overview_network_auto-moderator_state_machine_rules_engine.md`
- `overview_network_moderator_structure.md`

The auto-moderator document makes a useful and important separation:
- rules engine evaluates events and produces a decision;
- state machine tracks user, content/case, and conversation lifecycle;
- action executor performs side effects;
- journal/observability records what happened.

The moderator-structure document generalizes this around Entity, Event, Cluster, Policy, and Case. This is a domain architecture that can inform a generic event/rule/case subsystem.

### E. Network, identity, topology and knowledge

Primary sources:
- `overview_network_system_taxonomy.md`
- `overview_network_identity_addressing.md`
- `overview_network_topology_knowledge.md`
- `overview_network_decision_policy.md`

These documents describe four conceptual layers:
1. Identity and addressing.
2. Topology and knowledge.
3. Decision and policy.
4. Execution and forwarding.

The identity document correctly distinguishes Name, Locator, and Identifier. The topology document separates discovery, knowledge scope, freshness, and trust. The decision/policy document distinguishes cost, policy filter, selection, multi-path, and constraints.

These are useful design patterns, but their claim that every system has “exactly” four layers should be treated as a taxonomy for routing/resolution/forwarding systems, not a universal law for all software architectures.

### F. LLM/HTML toolkits and media-research application

Primary sources:
- `overview_network_html_tool_kit_llm_system.md`
- lowercase `readme.md`

These describe a browser-based, modular tool chain with machine-readable DOM comments, JSON state, presets, validation, stop conditions, lookup links, and export. This material has reusable patterns for LLM-operable tools, but the actual title-research workflow is a domain application.

**Recommendation:** Separate reusable toolkit conventions from the media-title workflow, and ensure location-specific presets are examples/configuration rather than global engine defaults.

## 4. Proposed repository architecture

The following is a proposed organization of concepts, not a proposal to move files immediately.

### Shared kernel (candidate reusable components)

1. **Identity and references** — stable IDs, names, aliases, scopes, external references.
2. **Event envelope** — event ID, type, actor/subject, timestamp, source, payload, correlation/causation.
3. **State model** — state definitions, transitions, entry/exit conditions, timers, terminal/reopen semantics.
4. **Rule evaluation** — predicates, context, priorities, applicability, conflict and composition semantics.
5. **Policy evaluation** — permissions, hard constraints, exceptions, precedence, scope and effective dates.
6. **Evidence and provenance** — source records, claims, support/contradiction, confidence, validity, lineage.
7. **Decision record** — inputs, applicable rules/policies, result, explanation, uncertainty, review status.
8. **Action execution** — explicit commands, idempotency, authorization, retries, compensation and side-effect boundaries.
9. **Journal and audit** — append-only event/decision history, corrections, trace IDs.
10. **Persistence and adapters** — storage contracts, schema versions, import/export, database adapters.
11. **Validation and conformance** — schema validation, semantic validation, deterministic test vectors, property/invariant checks.
12. **Human review and governance** — approvals, appeals, escalation, override authority and review evidence.

### Domain modules (separate specifications and profiles)

- Evidence/fact-checking.
- Policy-governed workflow and permissions.
- Moderation and trust/safety.
- Network routing and topology.
- Identity, ancestry and provenance graphs.
- LLM tool orchestration and HTML interfaces.
- Media/title research and library acquisition.

### Application assembly

An application selects the shared kernel capabilities it needs, adds a domain profile, and declares its process/state model, policies, rules, adapters, and user interface. Not every application must instantiate every module.

## 5. Key distinctions to preserve

| Concept | Responsibility | Must not be conflated with |
|---|---|---|
| State machine | Valid state changes over time | Rule evaluator or action executor |
| Rule engine | Evaluates conditions and recommends/produces decisions | Persistent lifecycle state |
| Policy engine | Determines permissions and constraints | Heuristic scoring |
| Workflow model | Organizes stages, gates, ownership and evidence | Only a list of states |
| Decision engine | Selects or classifies outcomes under constraints | Execution of side effects |
| Evidence system | Tracks support, contradiction, provenance and uncertainty | Boolean truth flag |
| Action executor | Carries out authorized effects | Decision logic |
| Event journal | Records what occurred and why | Current state projection |
| Knowledge graph | Represents entities and relationships | State-transition graph (though both may share graph primitives) |

## 6. Tensions and questions for later resolution

1. **Authority collision:** Which files are canonical for the whole repository, and which are canonical only within a subsystem?
2. **Layer count:** The four-layer network taxonomy and six-layer fact-check architecture are different views. They should not be reconciled by choosing one count globally.
3. **Policy precedence:** The v4.9.R hierarchy and most-specific-stricter limit rule need a formal, typed resolver.
4. **Workflow versus state:** Define how a process template compiles into state definitions, transitions, guards, timers, and evidence obligations.
5. **Rule ordering:** Specify whether rule evaluation is first-match, all-match, priority bands, deny-overrides, permit-overrides, or a compositional result. Different domains may need different strategies.
6. **Decision versus command:** Decisions should be recorded separately from commands and their execution results.
7. **Truth and confidence:** Evidence verdicts, confidence estimates, source reliability, and legal/policy applicability are distinct dimensions.
8. **Identity and graph semantics:** Clarify whether ancestry/provenance graphs represent entity identity, version lineage, spatial relationships, or multiple edge types.
9. **Toolkit scope:** Separate generic LLM-operable HTML patterns from the specific media title-research application.
10. **Implementation authority:** Verify specifications against code, tests, and CI before assigning Implemented/Tested/Operational status.

## 7. Recommended next review sequence

1. Review the 43 numbered `overview_*.md` documents and group them by actual subject, not filename order alone.
2. Review all named network/overview documents in clusters: identity/provenance, graph/topology, workflow/process, decision/policy, execution/failure, and LLM toolkits.
3. Compare the older conceptual corpus with PR #2's executable Universal State-Machine Foundation (USMS) specification and runtime.
4. Compare the current architecture and v4.9.R policy engine with PR #1's executable core; identify overlap and missing contracts.
5. Review code, schemas, conformance vectors and tests before marking any behavior implemented or tested.
6. Produce a relationship registry with explicit evidence and unresolved-conflict records.

## 8. Review status

- Root entrypoints: reviewed.
- Selected core architecture documents: reviewed.
- Subject-level classifications: preliminary.
- Numbered overview series: not yet reviewed in depth.
- Code-to-specification conformance: not yet assessed.
- Duplicate/supersession claims: none made.
- Source files: unchanged.

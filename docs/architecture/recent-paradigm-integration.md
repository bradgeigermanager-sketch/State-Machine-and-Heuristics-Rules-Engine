# Recent Paradigm Integration Architecture

**Status:** Proposed architecture, prepared 2026-12-23  
**Scope:** Integrates the distributed-systems templates, lifecycle/consistency model, autonomy and ethics policies, grounding and precedent-learning additions, and multi-history material.  
**Compatibility rule:** This document is additive. It does not silently replace earlier examples, renumber existing rules, or claim that proposed interfaces are implemented.

## 1. Architectural conclusion

The repository has grown beyond a single state machine and a single heuristic engine. It now describes several cooperating but distinct problem domains:

1. **Lifecycle** — the state of an individual object, case, workflow, or relationship over time.
2. **Coordination and consistency** — how multiple actors with partial knowledge exchange updates and resolve concurrent operations.
3. **Decision and policy** — how candidates are evaluated, constrained, ranked, rejected, or selected.
4. **Execution** — how an approved decision is carried out, retried, compensated, or stopped.
5. **Governance** — who may decide, approve, override, delegate, or prohibit an action.
6. **Evidence and learning** — how observations are grounded, challenged, retained, and possibly promoted into reusable precedent.
7. **Temporal branching** — how alternative histories or scenarios are represented without conflating them with ordinary lifecycle state.

These are **orthogonal dimensions**, not seven sequential states and not a mandatory seven-stage pipeline. A domain profile composes only the capabilities it needs.

## 2. Proposed layered architecture

| Plane | Responsibility | Core output |
|---|---|---|
| Intake & normalization | Normalize events, identities, time, units, namespaces, and source metadata | Canonical event |
| Evidence & knowledge | Store observations, provenance, freshness, uncertainty, and actor-specific views | Grounded knowledge snapshot |
| Policy & constraints | Apply prohibitions, permissions, hard constraints, and scoped authority | Feasible candidate set |
| Decision & optimization | Score, compare, rank, choose, or abstain | Decision proposal |
| Lifecycle & consistency | Validate transition, concurrency, version, and reconciliation rules | Transition proposal |
| Governance | Apply autonomy level, approval, override, escalation, and accountability metadata | Authorized execution envelope |
| Execution | Perform actions with idempotency, retry, compensation, and deadlines | Execution result |
| Audit & learning | Record immutable trace, outcome, appeal, correction, and learning eligibility | Audit record / learning candidate |

The order is a logical dependency, not a requirement that every operation execute every plane. For example, a pre-authorized low-risk action may use a cached policy decision; a safety-critical action may require fresh grounding and human approval.

## 3. Separation of concerns

### 3.1 Rules, heuristics, policies, and constraints are different

- **Rule:** A declarative condition and consequence, with scope and version.
- **Heuristic:** A fallible shortcut or estimate used to generate a signal, candidate, or ranking.
- **Policy:** An authoritative normative rule that permits, requires, limits, or forbids conduct.
- **Constraint:** A condition that a candidate must satisfy to be feasible.
- **Objective / cost function:** A preference used to compare feasible candidates.
- **Decision procedure:** The declared method for resolving candidates, ties, uncertainty, and abstention.

A heuristic must never silently become a prohibition. A score must never override a hard policy constraint. A policy conflict must not be resolved merely by whichever heuristic happens to have the largest numeric score.

### 3.2 State is multidimensional

Do not force lifecycle, trust, evidence freshness, appeal, execution, and autonomy into one enum. Store them as separate state dimensions with explicit cross-dimension invariants.

Example:
- object lifecycle: `ACTIVE`
- evidence status: `STALE`
- trust status: `REVOKED`
- case status: `IN_REVIEW`
- execution status: `NOT_STARTED`
- autonomy authorization: `L2`

This avoids a combinatorial enum such as `ACTIVE_STALE_REVOKED_IN_REVIEW_NOT_STARTED_L2`.

### 3.3 State transitions are proposals until committed

A transition must be validated against:
- current state and version;
- event identity and ordering;
- guard conditions;
- actor authority;
- applicable policy and constraints;
- concurrency / consistency policy;
- required approvals;
- idempotency and replay status.

Only then may the transition be committed. The system should distinguish proposed, accepted, committed, rejected, and compensated outcomes.

## 4. Distributed coordination and consistency

Promote the repository's topology/knowledge, fork/replace, version-vector, tombstone, and multi-path concepts into reusable coordination capabilities.

Required concepts:
- stable object identity distinct from mutable name and locator;
- namespace-scoped identity and authorization;
- actor-specific knowledge snapshots with version and freshness metadata;
- explicit offline / partition behavior;
- causal or version metadata for concurrent updates;
- conflict policy per operation pair (edit/edit, delete/edit, replace/edit, move/move, etc.);
- tombstone retention and safe garbage-collection conditions;
- deterministic tie-breaking only where the domain permits it;
- explicit preservation of losing or incomparable candidates when data loss would be unacceptable.

**Important:** A timestamp is not a universal concurrency solution. Clock skew, causality, and simultaneous operations require an explicit model. Version vectors, sequence numbers, Lamport clocks, or domain-specific revisions may be appropriate; select and document the model rather than mixing them implicitly.

## 5. Decision architecture

Use a two-stage decision process:

1. **Feasibility:** remove candidates that violate hard prohibitions, permissions, safety invariants, or required constraints.
2. **Preference:** compare remaining candidates using the declared objective.

Support:
- scalar scores;
- lexicographic tuples;
- partial orders and incomparable candidates;
- multi-objective / Pareto frontiers;
- deterministic tie-breakers;
- primary + backup and multi-path outputs;
- stochastic selection only when explicitly intended and seeded / auditable;
- hysteresis and switching costs for noisy environments;
- explicit `NO_FEASIBLE_OPTION`, `INSUFFICIENT_EVIDENCE`, and `HUMAN_REVIEW_REQUIRED` results.

A decision record must preserve the candidate set, rejected candidates and reasons, policy versions, input snapshot, score components, tie-breaker, and selected result. Do not collapse a vector of distinct considerations into an opaque scalar unless the weighting is justified and disclosed.

## 6. Governance and autonomy

Retain the L0–L5 autonomy concept as an **action-specific authorization setting**, not a global property of an agent or system.

For every action, record:
- autonomy level and policy version;
- authorized actor / delegator and scope;
- approval requirements;
- human notification requirements;
- override / cancellation window;
- reversibility and compensation path;
- escalation triggers;
- audit and review requirements.

L5 must not be treated as a generally desirable maturity target. Irreversible or rights-affecting actions require explicit domain authorization, legal review where applicable, safeguards, and an independently verified basis. A human override window does not by itself establish meaningful human control.

Accountability fields are governance metadata, not a declaration of legal liability. Applicable law, contracts, and facts determine legal responsibility.

## 7. Ethics and conflict handling

The ethics material should become a structured deliberation capability, not a universal hard-coded priority list.

When principles conflict:
1. identify affected parties and their interests / rights;
2. distinguish legal duties, policy requirements, ethical considerations, and preferences;
3. identify immediate and downstream harms, including distributional effects;
4. check consent, capacity, advance instructions, and legitimate authority;
5. identify least-intrusive and reversible alternatives;
6. state uncertainty and what evidence could change the assessment;
7. escalate when no authorized resolution exists;
8. record reasons, dissent, safeguards, and review conditions.

Life safety may justify emergency action in some circumstances, but the repository's illustrative hierarchy must not be presented as universally valid or as overriding every legal right, advance directive, or jurisdiction-specific rule. Emergency exceptions require explicit scope and review.

## 8. Evidence-grounded learning

The grounding and precedent-learning additions should form a gated, auditable subsystem.

- Separate raw observation from extracted facts, inference, hypothesis, and precedent.
- Preserve source, author, acquisition time, event time, jurisdiction, version, and transformation lineage.
- Use grounding outcomes `PASS`, `FAIL`, and `NOT_APPLICABLE` / `UNKNOWN`; a skipped check must not be silently counted as a pass.
- Make thresholds configurable by field and domain; avoid universal freshness windows or numeric tolerances.
- Test temporal direction, clock skew, units, identity ambiguity, circular sourcing, causation versus correlation, and contradictory evidence.
- Keep failed or incomplete candidates as unproven observations with rejection reasons; do not promote them into authoritative precedent.
- Require independent review and an outcome label before learning from consequential cases.
- Prevent precedent feedback loops: a model-generated conclusion cannot validate itself as observed evidence.

The current 7-type and later expanded grounding lists should be reconciled into a versioned registry with explicit definitions, applicability, evidence requirements, and tests. Do not assume that the count or names in one overview are the final canonical set.

## 9. Multiple histories and branching scenarios

The Brane-Stack / Multiple-Histories document is a specialized temporal-branching model. Its useful reusable abstractions are:
- a root history;
- branch points and parent-child history relationships;
- branch-local event sequences;
- branch age / elapsed-time measures;
- cross-branch references and comparison;
- provenance for why a branch exists.

Represent this as a domain-specific `HistoryGraph` or `ScenarioGraph`, not as a universal claim about physical cosmology and not as an ordinary object lifecycle. Keep coordinate time, proper time, elapsed time, and branch age distinct. Any scientific claims about brane cosmology remain separate from the fictional or hypothetical model assumptions.

## 10. Cross-cutting invariants

1. No action without an identified actor, target, scope, and authorization.
2. No transition without a valid source state, event, guard, and version check.
3. No hard policy prohibition may be overridden by a heuristic score.
4. Unknown, missing, stale, or contradictory evidence must remain visible.
5. No irreversible action without an explicit authorization path.
6. No concurrent update may silently erase an unobserved change.
7. No retry may duplicate a non-idempotent effect.
8. No learned precedent without provenance, grounding, challenge, and review.
9. No state change without an append-only audit event.
10. No silent change to canonical identifiers, policy meanings, or legacy materials.

## 11. Migration strategy

- Preserve all existing source documents and examples.
- Add a canonical capability registry that maps each existing file to the concepts it defines.
- Mark each concept as `canonical`, `domain_profile`, `example`, `experimental`, or `superseded`; never infer acceptance from file recency alone.
- Introduce typed contracts before replacing implementation code.
- Add adapters around legacy engines; do not break their public interfaces in the first migration.
- Run old and new decision paths in shadow mode and compare results.
- Promote only after parity tests, adversarial tests, and explicit review.
- Deprecate only with a migration note and verified replacement.

## 12. Acceptance criteria

This architecture is ready to guide implementation when:
- each capability has one canonical definition and stable identifier;
- domain profiles can select capabilities without inheriting irrelevant states;
- conflicting rules and policies produce explicit conflict results;
- distributed concurrency tests demonstrate no silent lost updates;
- decision records are reproducible from recorded inputs and versions;
- autonomy gates are enforced at execution time, not merely documented;
- grounding skips cannot inflate confidence;
- learning promotion is evidence-gated and reversible through versioned supersession;
- observability can answer what happened, why, and under which versions.

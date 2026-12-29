# Universal workflow and registry foundation

**Status:** Draft reference implementation v1.0.0. This module is a reusable foundation, not a production authorization service.

## Purpose

Provide common workflow infrastructure for all repository domains. Domain modules supply their own vocabulary, states, transition rules, requirements, tests, and adapters; they reuse this module for versioned definitions, workflow instances, evidence, authorization records, append-only events, and transition-gate evaluation.

## Contents

- `UNIVERSAL-WORKFLOW-MODEL.md` — architecture, lifecycle, semantics, and integration contract.
- `workflow-definition.example.json` — domain-neutral declarative definition.\n- `domain-packs/border-inspections/` — first multi-domain pack, mapping the border/travel reference into separate traveler, cargo, and agriculture workflows with explicit legal-source and effective-date safeguards.\n- `adapters/border_inspections_adapter.py` — draft domain definitions over the shared lifecycle.
- `python/workflow_registry.py` — SQLite-backed reference registry and deterministic transition evaluator.
- `tests/test_workflow_registry.py` — persistence, evidence, gate, authorization, and integrity tests.

## Design rules

1. Definitions, instances, policies, evidence, authorizations, and events have separate identities and lifecycles.
2. Every event records the definition and policy version in force.
3. Events and evidence are append-only in the reference database; corrections are new records that supersede or qualify earlier records.
4. Missing, unavailable, not performed, not applicable, inconclusive, contradictory, and supporting evidence remain distinct.
5. Evidence only applies to its declared workflow, requirement, and exact scope.
6. Contradictory evidence blocks a transition; unresolved evidence cannot be silently treated as support.
7. Authorization is separate from assessment and execution. Authorization is scoped and expires.
8. Role separation is declared by each transition policy and evaluated against actor identities.
9. A successful gate evaluation is not itself execution or proof that the resulting state is factually true.
10. Hash chaining detects some accidental or unauthorized changes; it is not tamper-proof storage and does not replace access control, protected backups, signatures, or trusted timestamps.

## Quick start

Set `PYTHONPATH=modules/workflow-registry/python`, then:

```python
from workflow_registry import (
    WorkflowRegistry, WorkflowDefinition, TransitionRule,
    EvidenceRequirement,
)

definition = WorkflowDefinition(
    definition_id="example.review",
    version="1.0.0",
    initial_state="DRAFT",
    states=("DRAFT", "REVIEWED", "BLOCKED"),
    transitions=(
        TransitionRule(
            from_state="DRAFT",
            to_state="REVIEWED",
            required_roles=("reviewer",),
            evidence_requirements=(EvidenceRequirement("scope-check"),),
        ),
    ),
)
registry = WorkflowRegistry("workflow-registry.sqlite3")
registry.register_definition(definition)
registry.create_instance(
    "instance-001", definition.definition_id, definition.version,
    scope="dataset snapshot 2026-01", actor_ref="user:requester",
    occurred_at="2026-01-01T12:00:00Z",
)
registry.add_evidence(
    evidence_id="evidence-001", workflow_id="instance-001",
    requirement_id="scope-check", scope="dataset snapshot 2026-01",
    disposition="SUPPORTS", source_ref="source:inspection",
    actor_ref="user:reviewer", observed_at="2026-01-01T12:01:00Z",
    captured_at="2026-01-01T12:02:00Z",
)
result = registry.transition(
    workflow_id="instance-001", to_state="REVIEWED",
    actor_ref="user:reviewer", actor_roles=("reviewer",),
    occurred_at="2026-01-01T12:03:00Z",
)
assert result.outcome == "ALLOW"
```

The reference implementation uses Python's standard-library SQLite support. It does not authenticate identities, sign approvals, provide distributed consensus, protect the database file from its administrator, or execute domain actions.

## Decision trees

- `DECISION-TREE-FRAMEWORK.md` defines the universal decision-node contract, answer vocabulary, evaluation sequence, validation requirements, and the initial border/travel workflow catalog.
- `domain-packs/border-arrival-decision-tree.example.json` is an illustrative arrival-process tree. It is not an operational or legal eligibility algorithm.
- Decision trees preserve `UNKNOWN`, `CONFLICTING`, `NOT_ASSESSED`, `UNAVAILABLE`, and `INCONCLUSIVE` as distinct outcomes. They cannot silently map these to `NO`.
- Domain packs must version their legal/policy references, scope, authorized roles, safeguards, and effective periods independently. A shared tree engine does not make legal standards interchangeable.

## Decision-tree compiler

- `DECISION-TREE-COMPILER.md` documents validation, branch test generation, traversal semantics, and limitations.
- `python/decision_tree_compiler.py` validates decision-tree definitions, compiles branch-coverage test cases, and traverses using caller-supplied answers only.
- `tests/test_decision_tree_compiler.py` tests unknown-vs-no preservation, complete branches, unsafe unresolved routes, reachability, cycles, and explicit answer requirements.
- `domain-packs/border-primary-secondary-inspection.example.json` is the first more detailed inspection workflow tree. It separates context, legal authority, scope/duration, referral basis, additional-step authority, safeguards, and human disposition.
- The compiler does not infer legal answers, execute actions, or authorize decisions. The examples are illustrative and require current jurisdiction-specific legal review before operational use.


## Multi-path workflow foundation (experimental)

- `MULTI-PATH-WORKFLOW.md` defines the first executable primitives for branch joins, bounded-loop declarations, subprocess contracts, and asynchronous event correlation.
- `python/multi_path_workflow.py` provides deterministic validators and a join evaluator; it is separate from the v1 DAG compiler.
- `tests/test_multi_path_workflow.py` verifies join thresholds, missing and conflicting branch handling, loop bounds, subprocess authority isolation, and event correlation/expiry.
- This is not yet an orchestration runtime: it does not launch parallel branches, persist instances, execute loops, invoke subprocesses, authenticate events, or enforce permissions.


## Wellbeing and symptom-assessment decision trees

- `domain-packs/WELLBEING-DECISION-TREES.md` describes the five-tree pack and its safeguards.
- The examples cover acute safety, pain, stress/distress, sickness/systemic symptoms, and discomfort/environmental context.
- These are illustrative, non-diagnostic decision aids for human assessment. They do not prescribe treatment or make automated clinical decisions; qualified clinical review is required before operational use.
- `tests/test_wellbeing_decision_trees.py` validates each tree and checks uncertainty-preservation safeguards.


### Cross-cutting wellbeing assessment trees

- `domain-packs/WELLBEING-CROSS-CUTTING-TREES.md` catalogs six additional trees covering contributing context, severity versus visibility, cumulative symptom burden, delayed onset/change, evidence types, and intervention response.
- These complement the initial five symptom/safety trees. They are not a mandatory sequence and must not delay emergency assistance.
- They explicitly avoid causal inference, credibility judgments, and treating lack of visible signs as lack of symptoms.
- `tests/test_wellbeing_crosscutting_trees.py` checks compiler validity, uncertainty routing, non-diagnostic governance, and key anti-inference safeguards.


## Shared wellbeing assessment data model

- `WELLBEING-ASSESSMENT-DATA-MODEL.md` documents the common record contract used to connect the eleven illustrative wellbeing trees.
- `schemas/wellbeing-assessment.schema.json` defines the versioned JSON Schema; `examples/wellbeing-assessment.example.json` is synthetic only.
- `python/wellbeing_assessment_model.py` validates structural requirements, explicit state vocabulary, timestamps, identifiers, measurement context, and references. It does not interpret clinical meaning.
- `tests/test_wellbeing_assessment_model.py` covers valid examples, unresolved states, invalid severity, missing measurement context, dangling evidence, timezone requirements, and duplicate identifiers.
- Reports, observations, measurements, professional findings, interventions, and possible contributors remain separate records. Structural validity is not clinical validity.


## Longitudinal wellbeing assessment and comparison

- `WELLBEING-LONGITUDINAL-COMPARISON.md` defines comparison semantics for separate, immutable assessment snapshots.
- `schemas/wellbeing-assessment-history.schema.json` defines ordered history references; `examples/wellbeing-assessment-history.example.json` is synthetic.
- `python/wellbeing_longitudinal.py` reports descriptive record differences and validates unique, ordered, immutable snapshot declarations.
- Missing from a later record is not interpreted as resolved; newly recorded is not interpreted as new onset. Severity is compared only on compatible scales.
- The comparison does not infer causation, clinical significance, urgency, diagnosis, or treatment. It does not itself provide immutable storage or verify content hashes.
- `tests/test_wellbeing_longitudinal.py` checks these constraints.


### Wellbeing change detection and reassessment classification

- `python/wellbeing_longitudinal.py` now distinguishes newly obtained information about an earlier event, explicit source-declared corrections/addenda/retractions, newly recorded episodes, non-repeated episodes, conflicting evidence dispositions, and measurement comparability changes.
- Evidence records that correct or retract earlier evidence must use a new evidence ID and may declare `record_relation` plus `supersedes_evidence_refs`; this metadata records a source-declared relationship, not a truth determination.
- Conflicting `SUPPORTS` and `CONTRADICTS` dispositions for the same episode and proposition require human review. The engine does not resolve the conflict.
- Measurements are only treated as context-comparable when unit, method, instrument, and stated conditions match. Changed context is not treated as a trend.
- Change classifications are review prompts only. They do not establish onset, resolution, causation, clinical significance, urgency, diagnosis, or treatment.


## Wellbeing information freshness and reassessment policy

- `WELLBEING-REASSESSMENT-POLICY.md` defines explicit freshness semantics and reassessment trigger handling.
- `schemas/wellbeing-reassessment-policy.schema.json` defines a versioned policy contract; `examples/wellbeing-reassessment-policy.example.json` contains synthetic durations only, not clinical recommendations.
- `python/wellbeing_reassessment.py` validates policies, evaluates item freshness, and matches change events/context changes to configured mandatory or optional triggers.
- Missing verification times, unknown information types, missing context, and invalid timestamps remain explicit review states. Stale information is preserved rather than deleted or treated as false.
- No policy trigger does not certify an assessment. The evaluator makes no diagnosis, urgency, risk score, treatment recommendation, or clinical disposition.
- `tests/test_wellbeing_reassessment.py` covers freshness boundaries, unknowns, trigger priority, and context invalidation.


## Wellbeing reassessment workflow integration

- `WELLBEING-REASSESSMENT-WORKFLOW-INTEGRATION.md` documents the bridge from policy evaluations to the universal registry's append-only event stream.
- `python/wellbeing_reassessment_workflow.py` records trigger, owner acknowledgment, outcome, and explicit deadline escalation events, and derives task status from event history.
- `tests/test_wellbeing_reassessment_workflow.py` tests owner acknowledgment, outcome prerequisites, due-time handling, explicit escalation, duplicate prevention, and event-chain integrity.
- Reassessment events do not change the underlying workflow state. Deadlines do not trigger automatic notifications or escalation; an actor must explicitly record escalation. The adapter does not authenticate actor identities.


## Review assignment, workload, and accountability

- `REVIEW-ACCOUNTABILITY-FRAMEWORK.md` documents the domain-neutral review lifecycle.
- `python/review_accountability.py` records multi-reviewer assignments, backup activation by reassignment, acknowledgment, unavailability, deadline extensions, review outcomes, disputes, and independent verification in the append-only event stream.
- `tests/test_review_accountability.py` covers backup activation, role separation, review thresholds, independent verification, disputes, extensions, and hash-chain integrity.
- A backup cannot participate until explicitly reassigned. Role labels and approver references are caller-supplied assertions, not authenticated identity or authority. Notifications, staffing schedules, and automatic escalation are outside this adapter.
- Review events do not change the underlying workflow state; independent verification is a recorded outcome, not proof of competence or truth.


## Review quality and calibration

- `REVIEW-QUALITY-AND-CALIBRATION.md` defines evidence-linked review observations, disagreement handling, reviewer competence evidence, calibration safeguards, and descriptive reporting.
- `python/review_quality.py` provides a structured observation taxonomy, an append-only `ReviewQualityLedger`, rubric/domain-scoped descriptive summaries, separate competence-evidence validation, and reviewer-finding comparison that does not infer credibility or fault from disagreement.
- `tests/test_review_quality.py` covers scope, denominators, self-assessment, duplicate records, non-applicable criteria, competence evidence, and disagreement classification.
- No composite reviewer score, leaderboard, automatic competence determination, or personnel decision is produced.


## Versioned review rubric and benchmark registry

- `REVIEW-RUBRIC-AND-BENCHMARK-REGISTRY.md` defines versioned rubrics, immutable benchmark cases, governance approvals, candidate/reference separation, calibration constraints, and deployment safeguards.
- `python/review_rubric_registry.py` stores immutable rubric versions and benchmark cases in SQLite, records independent approval/retirement events, computes content hashes and append-only hash chains, and verifies registry integrity.
- `schemas/review-rubric.schema.json` and `examples/review-rubric.example.json` and `examples/review-benchmark-case.example.json` define and illustrate rubric and benchmark structures.
- `tests/test_review_rubric_registry.py` covers immutability, versioning, approval separation, benchmark-reference hiding by default, domain/criterion binding, and integrity verification. `calculate_pairwise_agreement` reports raw agreement and two-rater Cohen's kappa while excluding unknown, conflicting, not-assessed, unavailable, inconclusive, and not-applicable states from agreement calculations.
- Benchmark reference answers are not protected by the default read method; production access control must protect them. This reference implementation does not authenticate actors or establish truth of benchmark answers.


## Cross-domain review benchmark collection

The initial synthetic benchmark collection covers research evaluation, source verification, factual accuracy, logical reasoning, mathematical reasoning, workflow compliance, and uncertainty handling. Each domain has a separate versioned rubric and a paired synthetic case with criterion-level reference positions, rationale/evidence references, and limitations under `examples/review-benchmarks/`. Load the collection into a SQLite registry with `PYTHONPATH=modules/workflow-registry/python python -m review_benchmark_catalog --database /path/to/review-benchmarks.sqlite --examples-dir modules/workflow-registry/examples/review-benchmarks --actor-ref catalog-loader --created-at 2026-12-28T12:00:00Z`. The loader creates DRAFT records only; independent approval is a separate operation. See `REVIEW-BENCHMARK-CATALOG.md`.


## Review benchmark catalog and coverage

- `REVIEW-BENCHMARK-CATALOG.md` documents the synthetic seven-domain review benchmark seed set, its evaluator/candidate separation, and curation safeguards.
- `examples/review-benchmarks/coverage-matrix.json` declares criterion and evidence-state coverage requirements.
- `python/review_benchmark_coverage.py` produces a descriptive coverage report and explicit gap list; it does not validate benchmarks or measure competence.
- `tests/test_review_benchmark_catalog.py` and `tests/test_review_benchmark_coverage.py` exercise loading, immutable registration, criterion mapping, difficulty counts, and evidence-state coverage semantics.

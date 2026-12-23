# Framework Ontology and Structural Taxonomy

**Status:** Proposed canonical structural model  
**Version:** 0.1.0  
**Scope:** Design-time ontology for the workflow, state-machine, heuristics, rules, processing, and registry framework.

## 1. Purpose and modeling rules

This taxonomy defines the framework's vocabulary and the boundaries between its major element types. It is intended to become the shared conceptual basis for schemas, validation, registries, generators, simulations, runtime adapters, and user interfaces.

The taxonomy is descriptive before it is prescriptive: an element's presence in a model does not authorize execution, grant authority, establish truth, or imply that an implementation exists.

Modeling rules:

1. Give each concept one primary type; use references and composition rather than duplicating concepts.
2. Distinguish definitions (what something is) from instances (a particular occurrence or run).
3. Distinguish control flow, data flow, event flow, and evidence/provenance relationships.
4. Keep policies, rules, heuristics, and constraints distinct.
5. Represent uncertainty, source, confidence, and validation status explicitly.
6. Treat versions as immutable; revisions create new versions and preserve lineage.
7. Separate design-time validity, approval, registration, activation, and runtime authorization.
8. Permit extension namespaces without silently changing the meaning of established types.

## 2. Top-level taxonomy

| Family | Purpose | Primary elements |
|---|---|---|
| A. Identity and metadata | Identify and describe all modeled objects | Element ID, name, namespace, type, version, tags |
| B. Requirements and intent | Capture why a system exists and what it must do | Goal, requirement, constraint, assumption, question, acceptance criterion |
| C. Actors and authority | Describe who or what participates and what it may do | Actor, role, capability, authority grant, responsibility |
| D. Process and workflow | Describe organized work and its orchestration | Process, workflow definition, workflow instance, activity, task, subprocess |
| E. State and transition | Describe stateful behavior and legal change | State model, state, transition, guard, action, invariant |
| F. Decision and reasoning | Describe selection, evaluation, and inference | Decision, rule, rule set, heuristic, strategy, policy, evaluator |
| G. Data and information | Describe information entering, moving through, and leaving the system | Data entity, datum, schema, contract, event, message, artifact |
| H. Processing and computation | Describe transformations and computational operations | Operator, function, pipeline, stage, computation, model |
| I. Structure and topology | Describe how elements are connected | Graph, node, edge, dependency, port, interface, composition |
| J. Control and coordination | Describe timing, branching, concurrency, and orchestration | Trigger, scheduler, queue, dispatcher, join, checkpoint, lease |
| K. Failure and recovery | Describe abnormal outcomes and recovery behavior | Fault, error, exception, retry, timeout, compensation, escalation |
| L. Evidence and provenance | Explain where claims and artifacts came from | Source, citation, observation, evidence item, derivation, lineage |
| M. Validation and assurance | Evaluate conformance and quality | Validator, test, assertion, simulation, invariant check, audit |
| N. Governance and lifecycle | Control review, publication, and change | Status, approval, registration, deprecation, retirement, change record |
| O. Runtime and operations | Represent actual execution and operational state | Run, session, execution event, resource, metric, trace, log |
| P. Presentation and interaction | Present models and enable human interaction | View, projection, dashboard, form, editor, report |
| Q. Reuse and composition | Package and resolve reusable building blocks | Component, template, module, package, dependency, lockfile |

## 3. Canonical element classes

### 3.1 Identity-bearing elements

Every registrable element should have a common envelope:

- `apiVersion`: schema/API contract version.
- `kind`: canonical element type.
- `metadata.id`: stable identity within a namespace.
- `metadata.name`: human-readable label.
- `metadata.version`: immutable semantic version.
- `metadata.status`: lifecycle state.
- `metadata.provenance`: origin and derivation information.
- `metadata.compatibility`: supported framework/API ranges and declared constraints.
- `spec`: type-specific content.

Identity is not the same as version; a stable ID identifies the conceptual artifact, while a version identifies one immutable revision.

### 3.2 Requirements and intent

- **Goal:** desired high-level outcome.
- **Requirement:** testable or reviewable statement of need.
- **Constraint:** boundary that a valid design must respect.
- **Assumption:** provisional premise used in reasoning.
- **Open question:** unresolved information needed for a decision.
- **Acceptance criterion:** condition by which satisfaction is judged.
- **Rationale:** explanation of why a goal, requirement, or constraint exists.

Requirements should carry status (confirmed, inferred, proposed, disputed, unknown), source references, rationale, and verification method where available.

### 3.3 Actors and authority

- **Actor:** person, organization, role, service, device, or external system.
- **Role:** responsibility grouping assigned to actors.
- **Capability:** action or operation an actor/system can perform.
- **Authority grant:** explicit, scoped permission to perform an action.
- **Responsibility:** obligation to perform, review, or account for an action.

A role does not itself prove that a specific actor has been assigned. A capability does not imply permission. Authorization must be evaluated separately and at the point of action.

### 3.4 Process and workflow

- **Process:** domain-level description of coordinated activity, potentially independent of a particular orchestration technology.
- **Workflow definition:** formal, versioned orchestration specification.
- **Workflow instance:** one instantiated occurrence pinned to a definition version.
- **Activity:** abstract unit of work within a process.
- **Task:** assignable or executable unit with defined inputs, outputs, and completion semantics.
- **Subprocess:** reusable or nested process/workflow component.
- **Milestone:** meaningful progress or outcome boundary.

A process describes work and meaning; a workflow describes an organized route through that work; an instance records a particular attempt.

### 3.5 State and transition

- **State model:** finite or otherwise formally specified set of state variables and legal transitions.
- **State:** named condition or configuration.
- **Transition:** permitted change from a source configuration to a target configuration.
- **Guard:** predicate that must hold for a transition to be eligible.
- **Transition action:** effect associated with a transition.
- **Invariant:** condition that must remain true across all permitted states or transitions.
- **Entry/exit action:** behavior associated with entering or leaving a state.
- **History state:** remembered prior state used by a composite/statechart model.

State is not a workflow step. A workflow node may invoke a state transition, and a state transition may trigger workflow activity, but their semantics remain distinct.

### 3.6 Decision, rule, heuristic, strategy, and policy

- **Decision:** a selection among alternatives under stated context.
- **Rule:** explicit condition/action or condition/conclusion statement.
- **Rule set:** organized collection of rules with conflict and precedence semantics.
- **Heuristic:** defeasible method or preference that guides search or selection when exact determination is unavailable or too costly.
- **Strategy:** coordinated method for pursuing a goal across multiple decisions or steps.
- **Policy:** normative or governance statement defining permitted, required, or prohibited behavior.
- **Evaluator:** component that applies rules, heuristics, policies, or scoring functions to inputs.
- **Recommendation:** proposed action/result that may require separate acceptance or authorization.

Do not collapse these into a generic “logic” type. Rules can be deterministic; heuristics are defeasible; policies express normative constraints; strategies organize methods; decisions are outcomes of evaluation.

### 3.7 Data and information

- **Data entity:** modeled class of information.
- **Datum/record:** particular information instance.
- **Schema:** structural description of data.
- **Data contract:** expectations for shape, meaning, quality, ownership, and compatibility at an interface.
- **Event:** occurrence represented as an immutable fact or notification.
- **Message:** information transmitted between components.
- **Artifact:** durable output or file-like object.
- **Evidence item:** information used to support or challenge a claim.

Data contracts should distinguish syntactic validity, semantic validity, quality constraints, privacy classification, and compatibility.

### 3.8 Processing and computation

- **Operator:** typed processing component with declared inputs, outputs, effects, and execution contract.
- **Function:** computation with defined input/output semantics.
- **Pipeline:** ordered or graph-structured composition of operators.
- **Stage:** named segment of a pipeline.
- **Model:** computational or inferential representation used by an operator.
- **Adapter:** boundary component translating between interfaces or representations.

Operator declarations should specify purity/side effects, determinism, idempotency, retry safety, resource expectations, error behavior, and versioned input/output contracts where relevant.

### 3.9 Structure and relationships

- **Graph:** nodes and typed edges.
- **Node:** element occupying a position in a graph.
- **Edge:** typed relationship between nodes.
- **Dependency:** prerequisite relationship, distinct from mere ordering.
- **Port:** named typed input/output boundary.
- **Interface:** contract describing interaction with an element.
- **Composition:** assembly of elements into a larger element.

Relationships must be typed. At minimum, distinguish contains, specializes, depends_on, invokes, transitions_to, transfers_data_to, emits, consumes, constrains, governed_by, derived_from, validates, approves, supersedes, and instantiates.

## 4. Cross-cutting structural dimensions

These are not element types; they are dimensions that may apply to many types:

- **Time:** instantaneous, bounded, scheduled, periodic, deadline-based, temporal window.
- **Execution mode:** sequential, parallel, concurrent, event-driven, streaming, batch, incremental, adaptive, distributed, hybrid.
- **Scope:** local, component, workflow, tenant, system, organizational, external.
- **Certainty:** known, observed, inferred, estimated, assumed, disputed, unknown.
- **Effect profile:** pure, read-only, reversible, compensatable, irreversible, externally side-effecting.
- **Criticality:** informational, routine, important, safety-critical, legally or operationally constrained.
- **Visibility:** private, restricted, internal, shared, public.
- **Lifecycle:** proposed, draft, review, approved, registered, active, deprecated, retired, rejected.
- **Evidence quality:** unverified, partially supported, corroborated, independently verified, contradicted.

These dimensions should use controlled vocabularies where practical, but allow extension with namespaced values.

## 5. Relationship model

The framework should support typed relationships rather than relying on nested JSON alone.

| Relationship | Meaning |
|---|---|
| contains | Whole structurally includes a part |
| specializes | One type is a more specific form of another |
| depends_on | One element requires another |
| invokes | One element calls or initiates another |
| transitions_to | State/configuration changes to another |
| routes_to | Control flow selects a successor |
| transfers_to | Data/message is passed to another element |
| emits / consumes | Event production and subscription |
| constrained_by | Element is bounded by a constraint |
| governed_by | Element is subject to a policy |
| evaluated_by | Element is assessed by an evaluator |
| validated_by | Element is checked by a validator |
| supported_by | Claim or decision has evidence |
| derived_from | Element was generated or transformed from a source |
| approved_by | Approval record attests to a review decision |
| registered_as | Element has a registry record |
| supersedes | New immutable version replaces prior version for current use |
| instantiates | Definition/template gives rise to an instance |
| projects_to | Canonical model is rendered as a view/projection |

Relationship records should support source/target IDs, relationship type, provenance, validity interval, and optional qualifiers.

## 6. Definitions, instances, and records

The framework should explicitly separate:

1. **Type definitions:** schemas and contracts defining what an element may contain.
2. **Artifact definitions:** reusable, versioned descriptions such as workflow definitions, policies, operators, and templates.
3. **Instances:** concrete occurrences created from definitions.
4. **Events:** immutable records that something occurred.
5. **Projections:** derived representations for search, dashboards, trackers, and graph views.
6. **Evidence records:** sources and observations supporting claims or lifecycle decisions.

A projection is rebuildable and must not silently become the authoritative source if its underlying canonical records disagree.

## 7. Lifecycle and governance model

Recommended lifecycle stages:

`proposed → draft → review → approved → registered → active → deprecated → retired`

Not every element uses every stage. Rejected and withdrawn are terminal or branching outcomes, not synonyms for retired.

Important distinctions:

- **Validation** checks structural or semantic conditions.
- **Review** is a human or designated-agent assessment.
- **Approval** is an explicit governance decision with provenance.
- **Registration** records an immutable artifact in a catalog.
- **Activation** authorizes a definition for a specified environment/scope.
- **Execution** creates a run/instance and performs work.
- **Deprecation** discourages or disallows new use while preserving history.
- **Retirement** ends supported use without erasing records.

## 8. Reusable component taxonomy

The component registry should initially recognize these artifact kinds:

1. workflow_template
2. subprocess
3. state_model
4. transition_model
5. rule
6. rule_set
7. heuristic
8. strategy
9. policy
10. processing_operator
11. data_schema
12. data_contract
13. event_contract
14. adapter
15. validator
16. test_suite
17. simulation_model
18. view_definition
19. requirements_register
20. evidence_bundle

Each component should declare identity, version, digest, kind, provenance, lifecycle state, interface, dependencies, compatibility, and conformance tests. Component kinds may define additional required fields.

## 9. Recommended canonical package structure

```text
framework/
  ontology/
    taxonomy.md
    element-catalog.json
    relationship-catalog.json
    lifecycle-model.md
  schemas/
    common/
      element-envelope.schema.json
      relationship.schema.json
      provenance.schema.json
      lifecycle.schema.json
    elements/
      requirements.schema.json
      workflow-definition.schema.json
      state-model.schema.json
      rule.schema.json
      heuristic.schema.json
      policy.schema.json
      data-contract.schema.json
      operator.schema.json
      execution-record.schema.json
  registries/
    artifact-registry/
    schema-registry/
    policy-registry/
  services/
    generation/
    validation/
    resolution/
    simulation/
    projection/
```

This is a target organization, not a claim that all listed modules already exist.

## 10. Initial implementation sequence

1. Ratify the shared element envelope and relationship vocabulary.
2. Create machine-readable element and relationship catalogs.
3. Add schemas for state models, rules, heuristics, policies, data contracts, and operators.
4. Add typed component manifests and dependency/version resolution.
5. Add graph validation for relationship types, cardinality, references, and cycles.
6. Add conformance test declarations and reproducible lockfiles.
7. Extend registry and framework facade to register and resolve typed artifacts.
8. Generate graph, catalog, and lifecycle views from canonical records.

## 11. Open design questions

- Should statecharts, Petri nets, event-sourced aggregates, and dataflow graphs be distinct model kinds or profiles over a shared graph/state ontology?
- Which relationship types require acyclic graphs, and which legitimately permit cycles?
- Should policy evaluation be a separate service from rule/heuristic evaluation?
- What compatibility language should dependency constraints use?
- Which fields are mandatory for every artifact, and which belong only to specialized kinds?
- How should multi-tenant ownership, access control, and sensitive-data labels be represented without conflating identity with authorization?

## 12. Status and change control

This taxonomy is a proposed baseline, not a silently accepted final standard. New element types and relationship types should be introduced with definitions, rationale, examples, compatibility implications, and migration notes. Existing identifiers and meanings should not be changed without an explicit versioned change record.

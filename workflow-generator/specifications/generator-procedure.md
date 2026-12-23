# Workflow Generator — Formal Procedure

**Version:** 0.1.0  
**Status:** Initial normative specification

## 1. Input and output

### Inputs
The generator accepts one or more:
- natural-language requirements;
- existing procedures, policies, or manuals;
- process maps, tables, checklists, or tracker exports;
- structured task and event records;
- constraints, service targets, data contracts, and policy references;
- known examples, exceptions, and historical outcomes.

Every input receives a source identifier, source type, version or retrieval date where available, and provenance reference.

### Outputs
A generation package contains:
1. normalized requirements register;
2. ambiguity, assumption, and decision registers;
3. workflow definition in the canonical schema;
4. validation report;
5. scenario and simulation plan/results where simulation is available;
6. generated tracker/view specifications;
7. operator and data contracts for processing steps;
8. version, provenance, and change record;
9. implementation and activation checklist.

## 2. Generation states

The generator itself uses these states:

- `RECEIVED`: input captured and assigned a generation ID.
- `NORMALIZING`: source material is being segmented and normalized.
- `ANALYZING`: requirements, actors, constraints, and outcomes are extracted.
- `GAPS_IDENTIFIED`: unresolved requirements or contradictions exist.
- `MODELING`: candidate graph and processing contracts are assembled.
- `VALIDATING`: schema, graph, policy, evidence, and operational checks run.
- `SIMULATING`: representative paths and failure scenarios are evaluated.
- `REVIEW_REQUIRED`: human/domain review is required before approval.
- `READY_FOR_APPROVAL`: required checks passed; authorized approval remains.
- `APPROVED`: authorized party approved this exact definition version.
- `REGISTERED`: immutable definition version has been registered.
- `INSTANTIATED`: one or more runtime instances have been created.
- `REJECTED`, `BLOCKED`, `SUPERSEDED`: terminal or controlled exception outcomes.

A workflow can be structurally valid but not approved, approved but not registered, or registered but not activated. Do not collapse these into a single "complete" status.

## 3. Step A — Capture requirements

Assign:
- `generation_id`;
- source references;
- requested outcome;
- scope and exclusions;
- requesting authority and intended users;
- domain and jurisdiction, if relevant;
- desired operating mode;
- known constraints and deadlines.

Preserve original input. Do not overwrite source text with normalized summaries.

## 4. Step B — Normalize into atomic requirements

Represent each requirement as an independently testable statement. Assign stable IDs such as `REQ-001`.

Each requirement records:
- statement;
- category: outcome, functional, data, policy, security, privacy, quality, performance, operational, usability, compatibility;
- source reference and source location;
- priority / criticality;
- rationale ("why");
- acceptance criterion;
- status: confirmed, inferred, proposed, disputed, unknown;
- confidence and reviewer where appropriate.

Split compound statements without losing the relationship to their original source.

## 5. Step C — Analyze the process

Identify:
- trigger and terminal outcomes;
- work-item identity and cardinality;
- actors, roles, services, tenants, and affected parties;
- activities and subprocesses;
- inputs, outputs, artifacts, and data contracts;
- decisions, gates, and evidence;
- control-flow and data-flow dependencies;
- parallelizable work and synchronization;
- loops, retries, rework, and convergence;
- external events, waits, timers, and schedules;
- resource, throughput, latency, and cost constraints;
- authorization, policy, privacy, retention, and audit obligations;
- normal, exceptional, partial, and degraded outcomes.

Do not assume a process is linear or that every workflow has a single active stage.

## 6. Step D — Manage gaps and contradictions

Maintain explicit registers:
- `ASSUMPTION`: provisional interpretation needed to proceed;
- `OPEN_QUESTION`: material information not supplied;
- `CONFLICT`: incompatible requirements or policies;
- `DECISION`: resolved choice with authority, rationale, and date;
- `RISK`: plausible adverse outcome and treatment;
- `OUT_OF_SCOPE`: deliberately excluded concern.

Never silently convert an assumption into a fact. If a missing answer changes safety, authorization, legal obligations, data handling, or irreversible effects, block approval or route to qualified review.

Where possible, generate a draft with unresolved fields marked rather than inventing answers. Ask only the most consequential clarifying questions at a time.

## 7. Step E — Select the least complex faithful model

Choose:
- linear sequence for strictly ordered work;
- conditional graph for alternative routes;
- parallel split/join for concurrent activities;
- event-driven graph for asynchronous triggers;
- stateful loop for retries or iterative work;
- nested subprocess for reusable sub-workflows;
- streaming pipeline for continuous records;
- batch pipeline for finite datasets;
- hybrid workflow/pipeline when coordination and transformation coexist.

Stages are optional organizational groupings, not mandatory runtime states. A simple tracker profile may use a single current-stage projection, but the canonical runtime may contain multiple active tasks.

## 8. Step F — Formalize

Create stable IDs for workflow, nodes, edges, tasks, gates, policies, artifacts, and processing operators.

For each node specify, as applicable:
- purpose and requirement traceability;
- inputs and outputs;
- actor / role / capability;
- preconditions and postconditions;
- evidence and validation;
- timeout and deadline;
- retry and failure behavior;
- authorization and policy references;
- idempotency and side-effect classification;
- observability and audit events.

For each edge specify type, source, target, condition or trigger, and data contract if applicable.

For processing operators also specify input/output ports, schema, determinism, side effects, partitioning, ordering, delivery semantics, resource limits, and lineage.

## 9. Step G — Validate

Run the checks in the workflow definition schema and architecture documents. Minimum checks:
- unique IDs and resolvable references;
- valid start/end and reachability;
- valid edge endpoints and compatible ports;
- complete decision routes or explicit abstain/default;
- explicit loop semantics and termination/bounds policy;
- valid parallel joins;
- required inputs and outputs;
- evidence and authorization for protected actions;
- explicit failure, timeout, cancellation, and recovery behavior where material;
- policy conflicts resolved or escalated;
- privacy, tenant, and retention boundaries;
- requirement traceability and acceptance coverage;
- no unsupported assumptions presented as confirmed.

Validation results are typed: `PASS`, `FAIL`, `WARNING`, `UNKNOWN`, `NOT_APPLICABLE`. Unknown is not pass.

## 10. Step H — Simulate

Generate scenarios:
- nominal / happy path;
- every decision branch;
- rejected or stopped path;
- rework and retry;
- timeout and external wait;
- cancellation;
- partial completion;
- parallel branch failure and late completion;
- duplicate and out-of-order event;
- worker restart / recovery;
- policy denial and escalation;
- resource saturation and backpressure;
- tenant isolation and unauthorized access.

Simulation assumptions and limitations must be recorded. A simulated pass does not prove real-world correctness or authorize execution.

## 11. Step I — Generate operational views

Generate views from the canonical definition; do not create independently mutable duplicate state:
- master work-item tracker;
- task/assignment queue;
- stage board / Kanban;
- per-item checklist;
- hold / wait / quarantine register;
- batch view;
- SLA / deadline view;
- artifact and evidence register;
- pipeline lineage view;
- exception / dead-letter view;
- bottleneck and throughput report;
- audit trace.

Only generate views relevant to the process. A one-row-per-item tracker is appropriate only where it does not conceal parallel tasks or partial results.

## 12. Step J — Review, approve, register, instantiate

- Domain owners review domain-specific correctness.
- Security/privacy/legal reviewers are engaged when the scope requires them.
- Approval is bound to the exact definition version and relevant configuration.
- Registration stores an immutable version and source/provenance references.
- Instantiation pins a run to the registered version.
- Definition changes create a new version; they do not silently alter existing runs.
- In-flight migration requires an explicit, tested migration plan.

## 13. Change and learning loop

For each improvement:
1. capture observed issue or opportunity;
2. link evidence and affected run/version;
3. distinguish observation from hypothesis;
4. propose a requirement or model change;
5. assess impact and compatibility;
6. validate and simulate again;
7. obtain required approval;
8. publish a new immutable version;
9. measure whether the change improved outcomes.

Do not automatically promote a heuristic from one successful or failed run into a general rule without validation and scope definition.

## 14. Definition of done

A generated workflow package is complete for design review when requirements, graph, traceability, assumptions, validation report, scenarios, and view specifications exist.

It is eligible for approval only when blocking gaps are resolved or explicitly accepted by an authorized reviewer. It is eligible for execution only when approved, registered, configured, and activated under the runtime's authorization and safety controls.


## 15. Framework-wide operating controls

This generator procedure is the specialized design-time workflow for producing definitions. It is governed by the broader [Framework Operating Procedures](framework-operating-procedures.md), which additionally define registration, authorization, runtime, event handling, recovery, and retirement. Where a generated workflow includes rule sets, statecharts, Petri nets, or event-driven components, apply the corresponding paradigm-specific procedures in that document.

# Workflow Orchestration and Process Model

**Status:** Proposed architecture, 2026-12-23  
**Sources integrated:** Workflow/process/procedure tracker generations 1 and 2; lifecycle, execution/forwarding, consistency, failure/partition, scale/cost, observability, cross-organization policy, and postmortem materials.  
**Compatibility:** Additive. Preserve original source files and their examples. This document generalizes their useful ideas and explicitly identifies assumptions that must remain optional.

## 1. Purpose

The repository needs a workflow model that can describe, generate, execute, monitor, and improve processes across domains. A workflow is not necessarily a linear sequence. It may be sequential, branching, parallel, event-driven, cyclic, adaptive, distributed, long-running, or continuous.

The tracker-generation documents provide a practical human-readable foundation:
- identify the item or work unit;
- define stages and gates;
- define branches;
- assign ownership, time expectations, and evidence;
- derive statuses;
- generate item, batch, hold, board, and bottleneck views;
- test a successful path, a stopped path, and a rework path.

Retain this approach as a **simple workflow profile and tracker projection**, not as the universal execution semantics.

## 2. Core distinction: workflow, process, procedure, task, and run

- **Workflow definition:** A versioned graph describing permitted activities, dependencies, decisions, events, and outcomes.
- **Process:** A reusable description of how work or information is transformed to achieve an outcome.
- **Procedure:** A specified method for carrying out one or more activities, potentially including instructions and controls.
- **Task:** A unit of assigned or executable work.
- **Stage:** A named grouping or phase used for organization, reporting, or gating. A stage may contain multiple tasks and need not be the runtime's only state.
- **Work item:** The entity or case to which work relates.
- **Workflow run / instance:** One execution of a workflow definition, with its own identity, inputs, state, events, and outputs.
- **Activity attempt:** One attempt to execute a task or activity.
- **Artifact:** A produced or consumed information object, file, record, decision, or other deliverable.
- **Gate:** A condition that controls whether a path is permitted.
- **Checkpoint:** A durable record from which execution can resume or be audited.

These terms must not be used interchangeably. In particular, a workflow definition is not a workflow run, and a stage label is not sufficient to represent every task's runtime state.

## 3. Workflow graph model

Represent a workflow as a directed graph with typed nodes and edges.

### 3.1 Node types

Minimum node catalog:
- `START`, `END`
- `TASK` — work performed by an actor or service
- `SUBPROCESS` — invocation of another workflow definition
- `DECISION` — evaluate conditions and choose route(s)
- `GATE` — enforce a required condition or approval
- `PARALLEL_SPLIT`, `PARALLEL_JOIN`
- `EVENT_WAIT`, `EVENT_EMIT`
- `TIMER` / `DELAY`
- `HUMAN_REVIEW` / `APPROVAL`
- `TRANSFORM` — transform data or artifacts
- `VALIDATE` — validate input, output, or invariant
- `COMPENSATE` — compensate for a prior effect
- `QUEUE` / `DISPATCH`
- `CHECKPOINT`
- `ESCALATE`
- `TERMINATE` / `CANCEL`

A profile may add domain-specific node types. Unknown node types must not be silently treated as successful no-ops.

### 3.2 Edge types

- control-flow dependency;
- conditional route;
- parallel fork / join relationship;
- event trigger;
- data dependency;
- error / retry / timeout route;
- compensation relationship;
- cancellation propagation;
- human escalation / approval return.

A control-flow edge and a data dependency are different. An activity may need an artifact produced by another activity without requiring that the producer be its immediate predecessor in a simple sequence.

### 3.3 Graph validation

Before activation, validate:
- all node and edge IDs are unique and stable within the definition version;
- references resolve;
- start/end semantics are valid;
- required inputs are produced or explicitly external;
- conditional branches are complete or have a declared default/abstain route;
- parallel joins define their completion condition;
- cycles have explicit loop semantics and termination / bounds policy;
- subprocess references resolve to compatible versions;
- failure, timeout, cancellation, and compensation behavior are defined where required;
- no path bypasses mandatory policy, authorization, or verification gates;
- unreachable nodes and dead ends are reported;
- sensitive artifacts have declared access and retention rules.

A cycle is not automatically invalid: it may represent retry, polling, iterative refinement, or continuous operation. It must, however, have a defined exit, limit, or intentional unbounded-running policy.

## 4. Execution semantics

### 4.1 Multiple simultaneous task states

A workflow run may have multiple active tasks at once. Do not impose the tracker document's "one item, one status, one stage" rule as a universal runtime constraint.

Use separate state dimensions:
- run lifecycle;
- node/task execution;
- work-item lifecycle;
- approval and authorization;
- artifact validation;
- external dependency / wait state;
- cancellation and compensation state.

A simple sequential tracker can still display one current stage as a projection. A parallel workflow must display several active activities or a summary such as "3 of 5 branches complete."

### 4.2 Parallelism and joins

Support:
- all-of join;
- any-of join;
- threshold / quorum join;
- first-success;
- race with cancellation of remaining branches;
- best-effort completion;
- partial result aggregation.

Each join must define what happens to late results, failures, and branches that never complete. "Any-of" must not imply that all other branches' external side effects can be safely abandoned.

### 4.3 Loops and iterative work

Represent loop conditions, maximum attempts or iterations, backoff, progress checks, and exit criteria explicitly. Distinguish:
- retry of the same operation;
- rework after failed quality review;
- iterative refinement with changed inputs;
- periodic polling;
- continuous stream processing.

Retries should preserve attempt identity and idempotency context. A rework loop should record what changed and why the item returned.

### 4.4 Long-running and event-driven workflows

Support durable waits for:
- external events;
- human responses;
- scheduled deadlines;
- resource availability;
- upstream completion;
- manual intervention.

A wait must record its correlation key, timeout policy, cancellation behavior, and subscription lifetime. The engine must be able to recover after restart without losing its wait state or processing the same event twice.

## 5. Ownership, assignment, and responsibility

The tracker documents recommend one owner per stage. Retain a single **accountable owner** where useful, but distinguish it from:
- responsible assignee(s);
- reviewer / verifier;
- approver;
- consulted parties;
- notified parties;
- system or service executor;
- delegator and delegated authority.

A task may have multiple contributors. Assignment may be role-based, queue-based, capability-based, load-balanced, or manually assigned. A named individual is not always known at workflow-definition time.

Each assignment should carry:
- assignee or role;
- required capabilities / credentials;
- scope and tenant;
- assignment time and deadline;
- delegation / authority reference;
- lease or claim expiry where work is claimed from a queue;
- reassignment reason and history.

Accountability does not mean assigning personal blame. Preserve the repository's distinction between accountability for improving outcomes and blame or shaming.

## 6. Evidence, artifacts, and quality gates

A stage should not advance merely because someone checked a box. Define completion evidence and its validation.

Evidence requirements may include:
- artifact or record reference;
- content hash / version;
- source and provenance;
- validation result;
- actor and timestamp;
- independent review;
- required fields and quality threshold;
- jurisdiction, scope, or retention metadata.

Distinguish:
- evidence required to start;
- evidence produced during work;
- evidence required to complete;
- evidence required to authorize the next action;
- evidence retained for audit.

A quality failure may route to rework, quarantine, rejection, or escalation. Preserve the failed artifact and the validation report where retention policy permits.

## 7. Scheduling, queues, and resource management

Workflow execution needs scheduling primitives:
- ready queue;
- delayed / timer queue;
- retry queue;
- dead-letter / poison-item queue;
- human work queue;
- priority and aging;
- deadline and SLA timers;
- concurrency limits;
- rate limits and quotas;
- resource / capability requirements;
- backpressure and admission control;
- fairness across tenants and work classes.

Priority must not create starvation. Use aging, quotas, weighted fairness, or explicit service classes. SLA expiry should trigger an action such as notify, escalate, reassign, or mark breached; it should not silently alter task correctness.

Batch size 20 is an example, not a universal rule. Batch sizing should be configurable by work type, resource limits, latency target, failure isolation, and review cost.

## 8. Multi-tenant and cross-organizational workflows

The cross-organization policy material correctly identifies that multiple authorities may apply to one workflow. Its example hierarchy must not be treated as a universal legal hierarchy.

Represent policy sources and scope explicitly:
- applicable law and jurisdiction;
- contract and parties;
- organization / employer;
- host or location authority;
- vendor;
- individual rights, consent, and preferences;
- delegated role and operational policy.

Resolve policies by **domain and scope**, not with one global ranking. For example, employment authorization, site access, privacy, contract payment, and tenant consent may each have different applicable sources. Mandatory law cannot be displaced by an ordinary organizational preference. Contract interpretation and legal priority require jurisdiction-specific validation.

When multiple policies apply:
1. collect all relevant policies and their versions;
2. determine jurisdiction, parties, domain, scope, and effective dates;
3. identify mandatory requirements and prohibitions;
4. identify compatible requirements that must all be satisfied;
5. detect true conflicts rather than assuming every difference is a conflict;
6. apply a documented, domain-specific resolution strategy;
7. abstain and escalate when authority or interpretation is unclear;
8. record the reasoning and affected parties.

Tenant isolation must apply to workflow definitions, runs, events, queues, artifacts, logs, metrics, and search. Cross-tenant operations require explicit authorization and auditable purpose.

## 9. Execution, reliability, and recovery

Integrate the execution/forwarding material, with these refinements:
- Validate before dispatch or forwarding.
- Make local state changes atomic where possible.
- Use idempotency keys and deduplication for retried external actions.
- Do not assume distributed multi-system actions can be made globally atomic.
- Use transactions for local atomicity and saga / compensation patterns for multi-step external effects.
- Treat timeout as an unknown outcome until reconciled; the remote side effect may have happened.
- Use bounded exponential backoff with jitter and retry budgets.
- Distinguish retryable, permanent, ambiguous, and policy-denied failures.
- Use dead-letter queues for exhausted or poison work, with explicit replay authorization.
- Propagate cancellation cooperatively; do not claim an already completed external effect was undone.
- Persist checkpoints and execution history so a worker can recover after crash.

Every action definition should declare whether it is idempotent, atomic locally, externally reversible, compensatable, retryable, and safe to parallelize.

## 10. Generated trackers as projections

Retain the tracker generator as a human-facing projection of the workflow graph.

Possible views:
- master work-item tracker;
- per-item checklist;
- Kanban / stage board;
- task and assignment queue;
- hold / wait / quarantine tracker;
- batch tracker;
- SLA and deadline dashboard;
- bottleneck / throughput report;
- artifact and evidence register;
- exception / dead-letter report;
- audit and decision trace.

Do not duplicate the same item when moving it between stages. The underlying work-item and task identities remain stable; views are queries or projections over events and current snapshots.

A single-row-per-item view is valid when the process has one active work item and one meaningful current stage. For parallel work, show multiple task rows or a parent item with child activities. Never hide active work merely to preserve a simple spreadsheet layout.

## 11. Workflow generation procedure — revised

The existing 7-step generation procedure should be expanded as follows:

1. Define outcome, scope, trigger, and work-item identity.
2. Identify actors, tenants, authority, and affected parties.
3. List activities and group them into optional stages.
4. Draw dependencies and classify control-flow versus data-flow.
5. Add decisions, gates, parallel splits/joins, loops, events, timers, and subprocesses.
6. Define inputs, outputs, artifacts, evidence, and validation.
7. Define task ownership, capabilities, assignment, and approvals.
8. Define deadlines, SLAs, queues, resources, and backpressure.
9. Define retry, timeout, cancellation, compensation, and recovery behavior.
10. Define security, privacy, retention, audit, and tenant boundaries.
11. Generate trackers and operational views.
12. Validate graph invariants and simulate representative paths.
13. Activate a versioned workflow definition and create durable run instances.

The original short template remains available for simple linear processes. Do not force complex workflows into the short form.

## 12. Operational metrics

Measure, at minimum where applicable:
- throughput and completion rate;
- queue depth and queue age;
- stage / task duration distributions;
- end-to-end cycle time;
- wait time versus active processing time;
- SLA attainment and breach reasons;
- retry and failure rates;
- rework and rejection rates;
- partial completion and compensation frequency;
- resource utilization and saturation;
- fairness across tenants and priorities;
- evidence / validation failure rates;
- human review latency;
- cost per successful outcome.

Do not use averages alone: retain percentiles and tail latency. Metrics should be segmented by workflow version, tenant, branch, task type, and relevant resource class without exposing sensitive data.

## 13. Failure learning and postmortems

Preserve the blameless postmortem model:
- factual timeline;
- contributing conditions and system factors;
- what went well and poorly;
- corrective actions with accountable owners and deadlines;
- follow-up verification;
- learning from successful outcomes as well as failures.

Refine "5 Whys" as an optional facilitation technique, not a required exact count or proof of root cause. Complex failures may have multiple interacting causes; avoid forcing a single root cause. Distinguish good-faith error, inadequate training, ambiguous procedure, unsafe system design, negligence, and intentional misconduct using evidence and fair process. Blameless learning does not eliminate legitimate accountability or appropriate due process.

## 14. Versioning and migration

- Version workflow definitions immutably.
- Pin each run to the definition version it started with, unless an explicit migration is applied.
- Define whether in-flight runs remain on the old version, migrate at safe checkpoints, or require manual intervention.
- Preserve old templates and generated tracker schemas.
- Introduce a graph-to-tracker adapter rather than replacing the current tracker model.
- Record migration mapping for node IDs, task states, artifacts, and pending timers.
- Compare old and new outputs in shadow mode.
- Never silently reinterpret a historical run using a newer definition.

## 15. Acceptance criteria

The workflow subsystem is ready for implementation when:
- linear and branching workflows are representable;
- parallel branches and joins have deterministic declared semantics;
- cycles and retries are bounded or explicitly continuous;
- human approvals are bound to exact action parameters and version;
- events and tasks survive worker restarts;
- duplicate delivery does not duplicate protected side effects;
- timeouts and partial failures are recoverable;
- tenant isolation is tested;
- tracker projections do not conceal parallel tasks;
- in-flight workflow version behavior is explicit;
- audit traces reconstruct decisions, assignments, artifacts, and outcomes.

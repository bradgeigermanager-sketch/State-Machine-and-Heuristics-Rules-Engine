# Decision Trees for Governed Workflows

## Purpose

Decision trees are versioned workflow artifacts. They describe questions, evidence requirements, branch outcomes, unresolved states, permitted next processes, and review responsibilities. They do not independently establish facts, legal conclusions, or authority to act.

## Universal decision-node contract

Each node MUST define:

- `node_id`: stable identifier within the tree version.
- `question`: one neutral, answerable question.
- `question_kind`: factual, evidentiary, applicability, authority, procedural, safety, or disposition.
- `scope`: subject, event, jurisdiction, time interval, and process boundary to which the question applies.
- `evidence_requirements`: source quality, provenance, freshness, independence, and limitations.
- `outcomes`: explicit edges for every supported answer.
- `unknown_route`: where to go when the answer cannot be established.
- `conflict_route`: where to go when credible evidence conflicts.
- `review_role`: role authorized to resolve or accept the finding.
- `prohibited_inferences`: conclusions that must not be drawn from this node.

## Standard answer vocabulary

| Outcome | Meaning | Default handling |
|---|---|---|
| YES | Affirmatively supported within scope | Follow the defined yes edge |
| NO | Affirmatively disproven within scope | Follow the defined no edge |
| UNKNOWN | Insufficient information to determine | Preserve uncertainty; seek evidence or review |
| CONFLICTING | Material sources disagree | Preserve both accounts; resolve or escalate |
| NOT_APPLICABLE | Question does not apply in this case | Record rationale; skip only the scoped requirement |
| NOT_ASSESSED | No assessment was performed | Do not treat as negative |
| UNAVAILABLE | Needed evidence or source cannot currently be accessed | Record cause and retrieval attempts |
| INCONCLUSIVE | Assessment occurred but did not resolve the question | Retain result and limitations |

No default branch may convert UNKNOWN, NOT_ASSESSED, UNAVAILABLE, or INCONCLUSIVE into NO. A decision tree may define a safe procedural hold, escalation, or alternative route for these outcomes.

## Tree-level contract

A tree definition includes:

```text
tree_id, version, title, purpose
domain_pack, jurisdiction, effective_period
entry_nodes[], nodes[]
terminal_nodes[], transitions[]
required_context[], policy_references[]
human_review_roles[], appeal_or_reconsideration_routes[]
prohibited_automation[], validation_rules[]
```

Trees must be acyclic unless a loop is explicitly declared with a termination condition, maximum iteration count, and event audit rule. Every reachable nonterminal node must have a defined route for every supported answer. Every terminal node must state whether it closes, pauses, or hands off the workflow.

## Decision evaluation sequence

1. Confirm the tree version and effective date.
2. Confirm subject, jurisdiction, time, and scope.
3. Check whether the question applies.
4. Gather evidence with provenance and limitations.
5. Classify the answer using the standard vocabulary.
6. Evaluate contradiction and evidence sufficiency.
7. Check authority, role, and procedural prerequisites for the proposed next step.
8. Route to the defined node or review queue.
9. Record the answer, evidence references, rationale, actor, policy version, and transition.
10. Preserve correction, appeal, and reassessment routes.

## Initial domain pack: border, travel, immigration, customs, and biosecurity

The following are workflow families, not a single combined tree:

1. Arrival and admission.
2. Primary inspection and secondary referral.
3. Interior encounters, fixed checkpoints, and transportation checks.
4. Custody, processing, and transfer.
5. Protection, fear claims, humanitarian and medical referrals.
6. Immigration adjudication and review.
7. Cargo entry, examination, release, and customs disposition.
8. Vessel arrival, crew, stowaways, and departure reconciliation.
9. Electronic-device examination and international mail.
10. Outbound travel, export, currency, and child-protection processes.
11. Agriculture, quarantine, and biosecurity.
12. Interagency referral, handoff, and case closure.

Each family has its own legal/policy references, jurisdiction, authorized roles, and version lifecycle. Shared tree mechanics do not make legal standards interchangeable.

## Starter decision tree: arrival process integrity

This is a procedural routing model, not an admission eligibility algorithm.

```text
START: arrival event recorded
  |
  v
Q1: Is the responsible authority and jurisdiction established?
  | YES -> Q2
  | NO / UNKNOWN / CONFLICTING -> authority review; no automated adverse disposition
  |
Q2: Is the subject and event scope sufficiently identified?
  | YES -> Q3
  | UNKNOWN / CONFLICTING -> identity/evidence review; preserve competing records
  |
Q3: Are required records available and attributable to reliable sources?
  | YES -> Q4
  | UNAVAILABLE / NOT_ASSESSED -> record limitation; seek authorized source/review
  | CONFLICTING -> reconcile sources; do not select one silently
  |
Q4: Does a protection, medical, child-safety, or trafficking indicator require referral?
  | YES -> create separate protected referral; preserve confidentiality and safeguards
  | NO -> Q5
  | UNKNOWN -> route for appropriate human assessment; do not infer absence
  |
Q5: Is the proposed next inspection step authorized for this context and scope?
  | YES -> proceed only within documented scope and safeguards
  | NO -> do not initiate that step; route to lawful alternative/review
  | UNKNOWN / CONFLICTING -> legal/policy review
  |
Q6: Is a legally responsible human decision-maker required?
  | YES -> obtain and record that decision
  | NO -> only perform an explicitly authorized administrative transition
  |
END: record disposition, reasons, evidence, limitations, responsible actor,
     notice/review routes, unresolved issues, and handoff acceptance.
```

The tree intentionally does not decide whether a person is admissible, removable, entitled to relief, or subject to search. Those questions require current law, facts, applicable procedure, and the legally authorized decision-maker.

## Cross-workflow decision trees

### Primary inspection and secondary referral

Decision dimensions:
- Is the encounter at a legally relevant location and within the actor's authority?
- What is the stated purpose and scope of the inspection?
- Is referral based on a documented, reviewable reason?
- Are any additional steps separately authorized?
- Is the encounter becoming prolonged or changing in purpose?
- Is a protection, medical, accessibility, language, or child-safety need present?
- What is the lawful disposition or review route?

A referral is a process transition, not proof of wrongdoing. A tool alert, database hit, inconsistent answer, or missing document is evidence to assess, not an automatic legal conclusion.

### Interior encounter and checkpoint

Decision dimensions:
- Fixed checkpoint, roving encounter, transportation setting, or other context?
- Which legal authority and standard apply to this exact context?
- Is the action within the permitted scope and duration?
- Has the encounter materially changed in purpose or intrusiveness?
- Is there a separate basis for any further detention, search, or seizure?
- What records support the stated basis?

Do not reuse a border-search rule as a universal checkpoint rule. The tree must require context-specific legal authority references and review.

### Custody, processing, and transfer

Decision dimensions:
- Is custody status and legal basis documented?
- Is the person correctly identified, with uncertainty preserved?
- Are time limits, conditions, medical needs, age-related protections, and required notifications tracked?
- Is a specialized protection or child-safety process required?
- Is the receiving entity authorized and able to accept transfer?
- Has acceptance actually been acknowledged?
- Are property, records, and responsibility reconciled?

A transfer request is not a completed transfer. Until acknowledged, responsibility remains with the current accountable custodian under applicable rules.

### Protection and humanitarian referral

Decision dimensions:
- Has a person expressed fear, requested protection, disclosed danger, or shown an indicator requiring referral?
- Is an interpreter or accessibility accommodation needed?
- Which screening or protection process applies under current law?
- Are confidentiality and separation from unrelated enforcement decisions required?
- Has the referral been accepted by the appropriate authority?
- Are review, counsel, and appeal rights or notices applicable?

A protection request is not evidence of wrongdoing. A negative, incomplete, missed, or unavailable screening record must not be silently treated as a finding that no protection issue exists.

### Immigration adjudication and review

Decision dimensions:
- Was the charging or initiating document properly issued and served under applicable rules?
- Is the tribunal's jurisdiction established?
- Were notice, language access, representation opportunities, and hearing procedures addressed?
- Which claims and applications were actually filed?
- What evidence was admitted, excluded, disputed, or unavailable?
- What decision was issued, by whom, and under which authority?
- Is an appeal, motion, stay, or other review route available and timely?

The tree tracks procedure and records; it does not predict outcomes or substitute for legal advice or adjudication.

### Cargo and customs

Decision dimensions:
- Is the shipment and responsible importer/exporter identified?
- Are manifest, entry, classification, valuation, origin, and partner-agency requirements applicable?
- Are records verified, inconsistent, missing, or amended?
- Is an examination or hold separately authorized?
- Are safety, prohibited-goods, and agency referral requirements implicated?
- Are release, seizure, duties, penalties, and appeal/review decisions made by authorized officials?

A risk score or targeting flag is not proof of a violation. Classification, valuation, origin, and admissibility require evidence and applicable procedures.

### Vessel, crew, and stowaway processes

Decision dimensions:
- Is vessel arrival/departure and manifest scope established?
- Do listed persons reconcile with observed persons and authorized records?
- Are discrepancies verified or merely unexplained?
- What legal category and process apply to each individual?
- Are shore permissions, time limits, and departure requirements applicable?
- Has departure or transfer been verified from reliable records?
- Are unresolved discrepancies assigned to a responsible reviewer?

A missing manifest entry is not, by itself, a complete finding about intent, status, or legal consequence.

### Electronic devices and international mail

Decision dimensions:
- Is the item/person within the relevant jurisdiction and inspection context?
- What specific authority governs this kind of item and examination?
- Is the proposed examination basic, advanced, destructive, intrusive, or otherwise specially regulated?
- Are required suspicion thresholds, approvals, scope limits, and handling controls documented?
- Are remote/cloud access, retention, copying, sharing, and deletion governed separately?
- Is chain of custody and evidence integrity maintained?
- Is the affected person notified where required and is review available?

Do not assume that rules for physical goods, sealed mail, parcels, and digital devices are identical.

### Outbound travel, exports, currency, and child protection

Decision dimensions:
- What outbound declaration or export-control regime applies?
- Is the item, currency, person, or transaction within the rule's scope?
- Are thresholds and exceptions current and correctly applied?
- Is there a child-safety or custody order issue requiring a specialized process?
- Are identity, consent, guardianship, and legal authority established?
- Are records and referrals handled with appropriate privacy and safeguards?

A threshold crossing, declaration omission, or database alert is not itself a complete determination of intent or liability.

### Agriculture and biosecurity

Decision dimensions:
- What organism, commodity, soil, plant, animal, or product is involved?
- Which jurisdiction and regulatory regime apply?
- Is identification reliable and sufficiently specific?
- Is the item prohibited, restricted, conditionally admissible, or unresolved under current rules?
- Is sampling, treatment, quarantine, re-export, destruction, or release authorized?
- Are chain of custody, humane handling, environmental controls, and appeal/review needs addressed?

Unidentified material remains unidentified; it must not be assigned a prohibited identity by guesswork.

### Interagency referral and closure

Decision dimensions:
- Is the receiving agency competent and authorized for the referral?
- Is the referral basis, purpose, data scope, and legal sharing authority documented?
- Is only necessary information disclosed?
- Has receipt and acceptance been acknowledged?
- Who retains responsibility while acceptance is pending?
- Are conflicting agency findings preserved and reconciled transparently?
- Are all actions, notices, deadlines, property, and unresolved issues accounted for before closure?

A referral sent is not a referral accepted; acceptance is not a final finding; case closure is not proof that every allegation was true.

## Validation requirements

A decision-tree validator should reject:
- Duplicate or missing node IDs.
- Missing branches for supported answer values.
- Unreachable nodes or terminal nodes with no defined terminal behavior.
- Edges to nonexistent nodes.
- Implicit conversion of unknown/unavailable/not-assessed into no.
- Automated adverse dispositions without an explicitly authorized rule and human review requirements.
- Nodes without scope, provenance requirements, and review responsibility where material.
- Expired or unversioned legal/policy references.
- Unbounded loops.
- A terminal closure that silently discards unresolved issues or pending handoffs.

## Versioning and governance

Every tree version is immutable after publication. Corrections create a new version with a change record, rationale, effective date, affected workflows, migration notes, and regression tests. A legal or policy change must trigger a review of affected trees; it must not silently rewrite historical decisions.


---

# Extended specification

## 1. Conformance levels and implementation status

Decision-tree artifacts MUST declare a conformance level so that a definition is not mistaken for an executable workflow.

| Level | Meaning | Permitted use |
|---|---|---|
| D0 — Concept | Narrative questions, routes, and safeguards | Discussion and design only |
| D1 — Declarative | Machine-readable nodes, outcomes, metadata, and references | Review and static validation |
| D2 — Compilable | Passes structural validation and produces branch-coverage tests | Controlled test environments |
| D3 — Governed execution | Runtime records answers, evidence, identity, authorization, and events with audit controls | Only after deployment governance and domain approval |
| D4 — Verified operation | Operational monitoring, independent review, version control, recovery, and demonstrated controls | Only within the verified deployment scope |

A higher level MUST NOT be claimed merely because a JSON file parses or a traversal function runs. The current reference compiler is a D2-oriented structural validator and answer router. It is not a D3 execution engine.

Every artifact MUST identify its conformance level, implementation status, owner, last review date, and known limitations. Distinguish implemented, tested, planned, simulated, manually performed, and unavailable capabilities.

## 2. Canonical version-1 data contract

The current reference compiler uses the following canonical top-level fields:

- `tree_id`: stable, globally unique tree identifier.
- `version`: immutable version identifier.
- `status`: for example, `draft`, `illustrative_not_authoritative`, `reviewed`, or `approved_for_scoped_use`.
- `title`, `purpose`, `jurisdiction`.
- `entry_node`: one node ID for the v1 single-entry DAG.
- `answer_vocabulary`: exactly the supported answer values.
- `nodes[]`: node definitions.
- `governance`: owner, review, approval, and automation constraints.
- `limitations[]`: explicit scope and deployment limitations.

Each nonterminal node MUST use:
- `node_id`: stable within this version; never recycle an ID for a different question.
- `kind`: node classification such as `factual`, `evidentiary`, `applicability`, `authority`, `procedural`, `safety`, or `disposition`.
- `question`: one neutral, answerable question.
- `scope[]`: exact subject, event, action, jurisdiction, time, and process boundaries as applicable.
- `evidence_requirements[]`: what would be needed to answer, including source, provenance, freshness, independence, and limitations.
- `prohibited_inferences[]`: conclusions that cannot be drawn from this node.
- `outcomes`: a mapping from every answer-vocabulary value to exactly one next node ID.

A terminal node MUST use `kind: "terminal"` and define `terminal_behavior` and a human-readable `description`. A terminal behavior is a workflow routing instruction, not authority to act.

The earlier conceptual terms `entry_nodes[]`, `terminal_nodes[]`, and `transitions[]` describe the generalized future model. In v1, entry and terminal nodes are derived from `entry_node` and the nodes' `kind`; transitions are derived from `outcomes`. Do not add parallel representations that can disagree.

The earlier conceptual fields `question_kind`, `unknown_route`, and `conflict_route` are represented in v1 by `kind` and the explicit `UNKNOWN` and `CONFLICTING` entries in `outcomes`. Future schema versions may normalize these fields, but a migration MUST preserve semantics and IDs.

## 3. Question design and answerability

A decision question MUST:
1. Ask one thing at a time; split compound questions when their components can differ.
2. Identify the subject, event, action, and relevant time interval.
3. Distinguish whether a fact exists, whether it was observed, whether it was recorded, whether it was verified, and whether it is legally or procedurally relevant.
4. State what evidence would support each answer.
5. Avoid presupposing the conclusion in the question.
6. Avoid treating an actor's belief, an automated score, an allegation, or a third-party characterization as an established fact.
7. Provide an answer route for all eight answer values, including when a value is not applicable.
8. Define who may supply, verify, challenge, or accept the answer.

Compound questions such as "Is the person correctly identified and is the record accurate?" MUST be decomposed. An affirmative identity match does not establish the accuracy of every attached record.

Questions MUST distinguish:
- event occurred vs event documented;
- document exists vs document is authentic;
- source is accessible vs source is reliable;
- information is absent vs information was searched for and not found;
- assessment not performed vs assessment performed with negative result;
- a condition is unknown vs a condition is not applicable;
- no evidence found vs evidence that the proposition is false.

## 4. Evidence and claim model

A node answer is a claim about a scoped proposition, not a free-floating label. Where evidence is used, the evaluation record SHOULD retain:

- claim or proposition ID and exact wording;
- answer value and the scope to which it applies;
- evidence item IDs and source identifiers;
- source creator, collector, custodian, and retrieval method where known;
- event time, record time, collection time, and retrieval time separately;
- integrity/hash or other integrity check where available;
- direct observation, first-hand report, hearsay, inference, automated output, or derived-data classification;
- source limitations, coverage, known error rates, and missing context;
- corroborating, contradicting, dependent, and derivative sources;
- reviewer identity/role, review time, and rationale;
- confidence or uncertainty description, if used, with its method and calibration status.

Multiple copies or downstream citations of one original source MUST NOT be counted as independent corroboration. A source's authority in one domain does not make it authoritative for every proposition.

Evidence should be assessed for relevance, authenticity, integrity, completeness, temporal fit, independence, and fitness for the particular proposition. A reliability score MUST NOT conceal these dimensions or replace an explanation.

### Evidence state is not answer state

The evidence disposition vocabulary used by the universal workflow registry (including SUPPORTS, CONTRADICTS, INCONCLUSIVE, NOT_APPLICABLE, NOT_PERFORMED, UNAVAILABLE, MISSING, and UNKNOWN) MUST remain distinct from the decision answer vocabulary. A finding that evidence CONTRADICTS a proposition does not automatically mean the proposition is false unless the applicable evaluation rule supports that conclusion. NOT_PERFORMED and MISSING are not negative findings.

## 5. Contradiction, uncertainty, and competing explanations

The tree MUST preserve material contradictions rather than silently selecting one source. A contradiction record SHOULD identify:
- the propositions that cannot both be true within the same scope;
- the sources and their independence relationships;
- whether the apparent conflict could be explained by different times, definitions, subjects, jurisdictions, or measurement methods;
- what additional evidence could resolve the conflict;
- who has authority to resolve it;
- whether any safe procedural action can occur while the conflict remains unresolved.

A contradiction is not automatically evidence of deception, misconduct, or intent. Inconsistency may result from memory, translation, transcription, timing, system synchronization, different definitions, incomplete records, or deliberate alteration; the tree must not select a cause without evidence.

The system MUST distinguish:
- unresolved uncertainty;
- competing but compatible accounts;
- genuinely incompatible evidence;
- an identified error;
- a corrected record;
- a superseded but historically valid record;
- a deliberately altered record, only when supported by evidence.

No answer may be upgraded from UNKNOWN or INCONCLUSIVE merely because a deadline, workflow pressure, or desired outcome exists.

## 6. Temporal and change-sensitive decisions

Where a decision depends on time, the node MUST define the relevant temporal semantics:
- event time vs observation time vs record-entry time vs retrieval time;
- effective date and expiry of a policy, authorization, credential, or rule;
- time zone and clock source where material;
- required freshness window;
- whether a fact can change during the workflow;
- whether a previous answer must be reassessed after a material change.

A time-sensitive answer MUST NOT be reused beyond its freshness window without revalidation. Expired evidence is not necessarily false; it may simply be insufficient for a current decision.

Changes in purpose, location, actor, subject, proposed action, duration, governing authority, or material facts SHOULD trigger re-evaluation of affected nodes. Prior approval for one state or action does not automatically authorize a materially changed state or action.

## 7. Multi-path workflows, joins, loops, and subprocesses

The current v1 compiler supports a single-entry directed acyclic graph (DAG). It does not implement parallel joins, loops, or subprocess execution. These are specified here as future capabilities and MUST NOT be represented as if the current compiler executes them.

A future multi-path schema SHOULD support:

- multiple named entry points with explicit invocation conditions;
- parallel branches with independent state and evidence records;
- join nodes with explicit policies such as ALL_REQUIRED, ANY_REQUIRED, QUORUM, or HUMAN_RECONCILIATION;
- subprocess calls with a contract, input scope, output schema, version pin, failure route, and return behavior;
- bounded loops with explicit exit conditions, maximum iterations, timeout, and audit events;
- asynchronous waits and external events with correlation IDs and expiry behavior;
- cancellation, suspension, resume, compensation, and recovery semantics.

A join MUST NOT treat an absent branch result as success. ANY_REQUIRED and QUORUM policies MUST state why they are appropriate, how contradictory results are handled, and which branches are independent. A parallel branch cannot silently overwrite another branch's evidence or answer.

Every loop MUST have:
- a measurable termination condition;
- a maximum iteration count or time bound;
- an accountable owner for nontermination;
- a repeated-work and side-effect policy;
- an event for each iteration;
- a safe timeout route.

A subprocess MUST NOT inherit authority, permissions, or identity beyond the explicitly passed scope. Its returned result MUST include its version and provenance. A failed or unavailable subprocess is not a negative answer.

## 8. Preconditions, invariants, and postconditions

Every action-oriented transition in a future executable workflow MUST declare:
- preconditions that must be true before the transition;
- invariants that must remain true during it;
- postconditions that must be verified afterward;
- responsible actor and required role;
- authorization reference and exact scope;
- side effects and reversibility;
- failure, interruption, and recovery routes.

A decision-tree path is not proof that its postconditions occurred. A request sent is not an accepted handoff; an authorization granted is not proof that the action was performed; an action recorded is not proof that it succeeded; a success response is not proof that the intended result was verified.

Where the transition can affect a person, property, rights, access, safety, or legal status, the model MUST identify the required human decision-maker and prohibit automated adverse determinations unless a separately approved and legally valid policy explicitly permits a narrowly scoped automated action with meaningful review.

## 9. Authority, roles, and accountability

The model MUST distinguish:
- who may ask a question;
- who may provide an answer;
- who may verify evidence;
- who may approve a transition;
- who may execute an action;
- who may review, correct, appeal, or reverse a result.

A role name alone is not proof that a particular actor holds that role or has current authority. Runtime use requires authenticated identity, current role assignment, delegation scope, and (where applicable) separation of duties.

The same person SHOULD NOT both create and independently approve a consequential finding where separation is practicable. Exceptions MUST be explicit, justified, time-bounded, and auditable.

Authority MUST be specific to actor, action, subject, location, time, purpose, and applicable jurisdiction. A general authorization, previous step, agency affiliation, or successful earlier check MUST NOT be treated as universal authority for subsequent actions.

## 10. Fairness, accessibility, and procedural safeguards

Tree designers MUST examine whether questions or evidence requirements create unjustified barriers or proxies. At minimum, assess:
- language access and interpretation quality;
- disability access and reasonable accommodation;
- age, capacity, and child-safety requirements;
- medical, emergency, and humanitarian needs;
- privacy, confidentiality, and data minimization;
- opportunity to correct inaccurate information;
- notice, explanation, representation, appeal, and reconsideration where applicable;
- the risk that an automated score or historical label perpetuates prior errors or bias.

A missing accommodation record does not establish that an accommodation was unnecessary or offered. A person's inability to answer, lack of familiarity with a process, communication difference, distress, or request for clarification MUST NOT by itself be treated as deception or noncompliance.

Where a safeguard is applicable but unassessed, unavailable, or unresolved, the tree MUST route to a safe review or pause rather than silently bypass it.

## 11. Assumptions, expectations, and expertise

A tree MUST NOT presume that a person knows a procedure, understands terminology, has prior experience, or has received onboarding merely because the procedure is common, a notice was issued, or the person has encountered a similar process before.

If familiarity or expertise is material, model it as a separate, evidence-based question. Distinguish:
- information provided;
- information received;
- information understood;
- opportunity to ask questions;
- demonstrated task competence;
- formal qualification or authorization;
- current familiarity after changes in procedure.

A warming-up, onboarding, transition, or cooling-off period MUST be explicit when required. Its start condition, duration, permitted activity, supervision, completion criteria, exceptions, and reassessment must be defined. Do not infer completion from elapsed time alone.

## 12. Decision explanation and traceability

For every evaluated node, a governed runtime SHOULD record:
- tree ID, version, and content hash;
- node ID and question text/version;
- subject and event scope;
- answer and answer source;
- evidence references and evidence dispositions;
- rationale and unresolved issues;
- actor, role, reviewer, and timestamps;
- selected edge and why it was selected;
- policy/authority references and effective dates;
- prior and resulting workflow states;
- notices, handoffs, acceptance, and review routes;
- correction, challenge, appeal, or override events.

The explanation MUST be reconstructable from retained records. It MUST distinguish observed facts, reported statements, machine-generated findings, human judgments, and policy rules. A bare outcome label is insufficient for a consequential decision.

Overrides MUST be append-only events that identify the original result, new result, actor, authority, reason, scope, time, and review status. Never rewrite history to make an override appear to have been the original path.

## 13. Formal verification and test design

A conformance test suite SHOULD include the following test families:

1. **Structural:** required fields, unique IDs, valid edges, reachability, terminal completeness, schema compatibility.
2. **Branch coverage:** every node and every supported answer value.
3. **Uncertainty preservation:** UNKNOWN, NOT_ASSESSED, UNAVAILABLE, INCONCLUSIVE, and CONFLICTING never collapse into NO or a successful completion.
4. **Evidence integrity:** provenance, duplicate-source dependence, missing evidence, stale evidence, altered records, and source withdrawal.
5. **Contradiction:** conflicting sources, temporal mismatch, incompatible definitions, and unresolved competing explanations.
6. **Temporal:** expiry, freshness, clock skew, policy changes, changed circumstances, and revalidation triggers.
7. **Authority:** wrong actor, expired delegation, wrong scope, missing approval, and scope expansion.
8. **Safety and rights:** inaccessible steps, language needs, child/medical/protection referrals, privacy, and appeal routes.
9. **Workflow behavior:** handoff not accepted, subprocess failure, timeout, cancellation, retry, duplicate event, and recovery.
10. **Adversarial:** malformed inputs, prompt/instruction injection in source data, manipulated identifiers, spoofed evidence, and attempted branch bypass.
11. **Regression:** old versions retain their historical behavior; changed versions document intentional differences.
12. **Human factors:** ambiguous wording, compound questions, inconsistent interpretation, and unrealistic assumptions about familiarity or expertise.

Tests MUST include negative tests demonstrating that prohibited transitions do not occur. A successful test suite proves only the tested properties within its assumptions; it does not establish legal validity, factual truth, or deployment safety.

## 14. Risk tiers and automation boundaries

Each tree and consequential node SHOULD carry a risk tier:
- LOW: informational or reversible administrative routing;
- MODERATE: material workflow effect with limited and recoverable consequences;
- HIGH: affects rights, safety, liberty, property, eligibility, access, or legal status;
- CRITICAL: immediate danger, irreversible action, or substantial rights impact.

Risk classification must consider impact, reversibility, uncertainty, scale, and affected population—not merely the apparent simplicity of the question.

High and critical risk paths require human review, documented authority, meaningful explanation, and a correction/review mechanism. Automation may assist with organizing information, checking completeness, or routing for review; it must not silently convert a model score, heuristic, missing record, or inferred probability into a final consequential determination.

## 15. Versioning, migration, and change impact

A published version is immutable. Every new version MUST include:
- semantic version or equivalent version identifier;
- change rationale and author;
- approval/review records;
- effective date and any sunset date;
- changed, added, deprecated, or removed node IDs;
- migration mapping for active instances;
- impact analysis for dependent workflows and subprocesses;
- regression results and unresolved defects;
- rollback or safe-suspension plan.

An active instance MUST remain pinned to the version under which it began unless a documented migration is approved. Migration MUST preserve its prior events and explain how in-flight state was mapped. A legal/policy update MUST NOT retroactively rewrite historical answers or outcomes.

## 16. Deployment readiness checklist

Before D3 or D4 use, verify at least:
- approved scope, owner, jurisdiction, and current authority references;
- threat model, privacy assessment, access control, and data retention;
- authenticated identities and role/delegation enforcement;
- append-only event history and integrity protection;
- recovery, backup, rollback, and incident procedures;
- independent review and appeal/correction routes;
- monitoring for error rates, disparate impacts, overrides, and unresolved queues;
- documented human training and competency checks;
- tested behavior under outages, stale data, conflicting sources, and partial completion;
- clear user notice about what the system does and does not decide.

A deployment MUST fail closed for actions whose required authority, evidence, safeguard, or accountable human approval cannot be verified. "Fail closed" means pause or route for review; it does not mean automatically deny, punish, or classify the subject adversely.

## 17. Known implementation boundary and roadmap

The current compiler:
- validates a single-entry DAG;
- expects explicit outcome edges for the eight answer values;
- rejects cycles and unreachable nodes;
- checks unresolved answers that route directly to unsafe terminal behaviors;
- generates branch-coverage cases;
- traverses using caller-provided answers and returns ANSWER_REQUIRED when an answer is absent.

The current compiler does NOT:
- authenticate actors or enforce permissions;
- resolve external law, policy, or evidence;
- assess source reliability or determine factual truth;
- implement parallel branches, joins, loops, subprocesses, or temporal guards;
- persist runtime events or connect to the universal registry;
- execute actions, approvals, notices, or handoffs;
- perform formal model checking or fairness audits.

These future capabilities require separate specifications, implementations, tests, and deployment approval. Documentation of a capability is not evidence that it exists.


## Additional domain pack: wellbeing and symptom assessment

The `domain-packs/WELLBEING-DECISION-TREES.md` catalog defines five illustrative, non-diagnostic trees covering acute safety, pain, stress/distress, sickness/systemic symptoms, and discomfort/environmental context. They structure human assessment; they do not diagnose, prescribe treatment, assess credibility, or make automated care decisions. Emergency screening precedes routine symptom characterization. Unresolved information routes to human review. Qualified clinical, accessibility, privacy, and local emergency-pathway review is required before operational use.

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

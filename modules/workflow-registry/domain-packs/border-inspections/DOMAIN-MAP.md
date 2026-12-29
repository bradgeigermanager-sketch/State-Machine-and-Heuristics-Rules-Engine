# Border inspections, immigration, emigration, and travel — domain pack

**Source document:** [border_inspections_for_immigration_emigration_and_travel_between_states.md](../../../../border_inspections_for_immigration_emigration_and_travel_between_states.md)  
**Reviewed source revision:** `b7b5a21bed880297bba2781057ae6f86ce3dcd40`  
**Status:** Domain mapping and starter workflow templates; not an authoritative legal manual, operational SOP, or legal advice.

## 1. Architectural treatment

This source is a cross-domain knowledge collection, not a single workflow. Its combined arc covers border institutions, people and status, ports and inspection, field/checkpoint activity, immigration proceedings, custody and referrals, air/marine operations, commercial cargo, vessel crew, electronic devices, mail/express parcels, outbound enforcement, and agriculture/biosecurity.

The universal registry should hold common lifecycle mechanics. Domain packs own their terminology, legal authorities, evidence standards, and outcome meanings. The three starter definitions in `adapters/border_inspections_adapter.py` are intentionally separate:
- traveler inspection review;
- cargo and shipment inspection review;
- agriculture and biosecurity inspection review.

They share an abstract review lifecycle, not substantive powers or legal outcomes. The adapter never decides admission, removability, detention, seizure, quarantine, release, or destruction.

## 2. Source-to-domain map

| Source material | Domain/workflow family | Shared registry use |
|---|---|---|
| Parts 1–2: institutions, identity/status, entry terms, smuggling/trafficking | Vocabulary and people/status reference | Entity and term registry; source-backed claim review |
| Parts 3–4: ports, primary/secondary, field/checkpoint | Traveler inspection and checkpoint review | Scope, authority, observation, inspection, referral |
| Parts 5–7: status, asylum/refugee history, immigration court | Status determination and adjudicative proceedings | Separate legal-process workflow; deadlines, notices, hearing and appeal events |
| Part 8: processing, custody, child transfer, preclearance, transportation checks, rescue | Custody/referral, preclearance, rescue/assistance | Time-bound custody safeguards; competent authority; emergency event and handoff |
| Part 9: air/marine, cargo, manifests, trusted trader, targeting | Cargo and conveyance inspection | Shipment/conveyance identity, manifest provenance, risk finding, examination, disposition |
| Part 10: vessel arrival, crew, shore leave, deserter/stowaway | Vessel/crew accounting and crew-status review | Manifest reconciliation; person-vessel relation; departure/clearance evidence |
| Part 11: electronic-device searches, mail, express parcels, de minimis | Device search authority; postal/express inspection | Search type, scope, authority, approvals, custody, seizure/release; date-sensitive policy |
| Part 12: currency reporting, cash, export controls, outbound operations | Outbound declaration and export-control review | Directionality, declaration, threshold/version, commodity classification, referral |
| Part 13: warrants/lookouts, missing children, Hague matters, trafficking | Interagency referral and child-protection coordination | Source authority, identity confidence, jurisdiction, referral/response provenance |
| Part 14: agriculture, pests, animal/plant products, treatment | Agriculture/biosecurity inspection | Commodity identity, species/pest evidence, quarantine authority, treatment verification |
| Part 15 and index/cross-references | Consolidated glossary, learning references, media cross-links | Terminology, deduplication, provenance, educational navigation |

## 3. Workflow families: do not collapse these

The following are separate workflow definitions or subprocesses, even where they exchange records:

1. Traveler arrival and inspection.
2. Immigration status / admissibility review.
3. Apprehension, custody, transfer, release, or referral.
4. Credible-fear / protection screening and immigration adjudication.
5. Fixed-checkpoint or roving encounter legal review.
6. Commercial cargo entry, examination, release, hold, or seizure.
7. Vessel arrival/departure and crew manifest reconciliation.
8. Outbound currency declaration and export-control review.
9. Electronic-device search authorization and evidence handling.
10. International mail / express-consignment examination.
11. Agriculture and biosecurity inspection, quarantine, treatment, re-export, or destruction.
12. Emergency rescue and medical-assistance handoff.
13. Interagency referral, missing-person/child-protection coordination, and case follow-through.

A parent journey may reference these workflows, but each subprocess must retain its own instance ID, scope, authority, actor roles, evidence, and outcome. A traveler inspection cannot silently authorize a device search; a cargo hold cannot be treated as a person’s detention; an agriculture finding cannot by itself establish an immigration status.

## 4. Mandatory legal and factual claim controls

The source is a valuable learning and indexing document, but it contains legal conclusions, agency-practice descriptions, quantitative claims, named cases, forms, deadlines, and statements marked “current” at a particular date. Those claim types must not be promoted directly into executable rules.

For every material claim, preserve:
- exact claim text and stable claim ID;
- subject, predicate, object, and any qualifiers;
- jurisdiction and geographic scope;
- authority type: statute, regulation, binding decision, agency directive/policy, agency guidance, operational description, secondary reporting, or educational interpretation;
- issuing authority and exact source/document identifier;
- publication, effective, amendment, and retrieval dates (separately);
- applicable population, context, exceptions, and procedural posture;
- source passage/page/section and immutable source version;
- corroboration, contrary authority, uncertainty, and reviewer disposition.

### Evidence hierarchy is contextual

Do not use a simplistic universal ranking that treats every source as interchangeable. Statutes, regulations, controlling court decisions, agency rules/directives, policy manuals, guidance, press releases, and news reports have different legal effects and scopes. A later source is not automatically controlling; a lower-level source cannot silently override binding authority. Conflicts require jurisdiction-specific legal review.

### High-risk claims to fact-check before reuse

Examples include:
- checkpoint authority, border-search doctrine, reasonable-suspicion/probable-cause standards, and the 100-air-mile concept;
- expedited removal, credible/reasonable fear, parole, asylum/withholding/CAT, and eligibility for relief;
- custody timeframes and transfer requirements for adults, families, and unaccompanied children;
- electronic-device search tiers, approval levels, cloud limitations, and current directive version;
- currency reporting thresholds, covered instruments, aggregation rules, and criminal elements;
- de minimis treatment and effective dates;
- crewman, stowaway, vessel-manifest, and shore-leave requirements;
- agricultural import restrictions, pest identification, quarantine, and disposition powers.

These are examples of claims requiring verification, not endorsements of the source document's present wording.

## 5. Common workflow gates

All three starter definitions require:
1. Exact jurisdiction, scope, and effective date.
2. Current primary authority and applicable policy version.
3. An inspection record tied to the declared subject/scope.
4. Findings that preserve uncertainty, alternatives, and limitations.
5. A separately supported disposition basis and safeguards review.
6. Explicit scoped authorization before any separately authorized execution.
7. Independent verification of the recorded outcome.

Unresolved or missing authority is not a finding that the action is prohibited or permitted. It is a reason to pause or refer to competent review. Supporting evidence cannot cancel contradictory or unperformed evidence. The universal registry's distinct evidence dispositions remain in force.

## 6. Safety, rights, and process invariants

- Do not infer identity, citizenship, immigration status, intent, risk, or legal eligibility from appearance, language, nationality, ancestry, association, or an unverified match.
- Separate a database hit, lookout, alert, or risk score from verified identity and legally sufficient grounds for action.
- Preserve source attribution: officer observation, traveler statement, third-party report, sensor output, database record, and later interpretation are different evidence classes.
- Preserve exculpatory, contradictory, and context-changing evidence; corrections are additive and traceable.
- Distinguish a referral, hold, arrest, seizure, admission decision, adjudication, and final disposition. They are not synonyms.
- Model notice, opportunity to respond, review, appeal, interpreter/accessibility needs, vulnerable-person safeguards, and time limits where applicable and verified.
- A failed or absent check is not proof of a violation; an empty database result is not proof of nonexistence.
- Emergency rescue/medical assistance is a distinct protective workflow and must not be conflated with enforcement processing.
- No workflow template itself grants legal authority or directs a real-world inspection, search, detention, seizure, or removal.

## 7. Implementation status

| Component | Status |
|---|---|
| Source-to-domain map and workflow-family separation | Implemented in this document |
| Traveler, cargo, agriculture abstract review definitions | Implemented as draft adapters |
| Deterministic adapter tests | Implemented |
| Claim-level legal source registry and authority conflict resolver | Planned |
| Separate templates for custody, court, vessel/crew, device, mail, outbound, rescue, and interagency workflows | Planned |
| Production identity, legal approval, and execution enforcement | Not implemented |

## 8. Next extension

The next reusable component should be a claim-and-authority registry that sits beside the workflow registry. It should version each legal/factual claim, preserve exact source passages and jurisdiction/effective-date context, record supporting and contrary authority, and require competent review before a claim can be used as a workflow rule. The domain adapter should consume approved claim references rather than hard-coded legal assertions.

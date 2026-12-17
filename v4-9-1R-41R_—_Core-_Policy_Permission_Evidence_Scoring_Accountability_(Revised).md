Continuing the reread — **v4.9.1-41**, same treatment as 42R-53R and 54R. This is the biggest one — the core. Same problems, bigger scale.

### What was wrong in v4.9.1-41

**1. The same concept was defined 5+ times, differently each time**
- **Policy Verdict:** v4.9.1 said "Within / Outside". v4.9.7 said "Within / Within with Approval / Outside / Forbid". v4.9.23 said "Conflict: Stricter wins". v4.9.27 said "Most Specific Stricter wins for Limits". v4.9.34 said "Emergency Policy replaces Normal". Five packs, five verdict vocabularies, never reconciled. A System implementing all five would return 5 different verdicts for the same workflow.
- **Approval:** v4.9.1: "Manager approves". v4.9.15: "No Viable Outcome: Increase Budget". v4.9.21: "Direct (Delegated)". v4.9.36: "Delegate Authority". v4.9.37: "Consent". Is "Manager approves $800" an Approval, a Direct, a Delegation, or a Consent? The packs never said — they treated them as separate things. They're not. They're one thing: **Permission**.
- **Exception / Override / Third Way / Escalate:** v4.9.17 said "Third Way". v4.9.21 said "Override (Human wins)". v4.9.22 said "Forbid (Hard Block)". v4.9.35 said "Human wins over System". v4.9.36 said "Exception (Admin grants Exception, 1 day)". Five terms for "Policy says No, but we do it anyway" — with no decision tree for *which* one to use when.
- **Evidence / Proof:** v4.9.5 (Testing), v4.9.12 (Statistical Testing), v4.9.29 (Learning), v4.9.40 (Auditing) all used "Evidence" to mean different things (Test Evidence, Statistical Evidence, Learning Evidence, Audit Evidence). No unified Evidence standard.

**2. Numbers that never reconciled (same as 42-53, worse)**
- **EV / BCA:** v4.9.13 (Estimate), v4.9.14 (Select), v4.9.18 (Gain-Loss), v4.9.19 (BCA), v4.9.24 (Dynamic Precedence: Safety 40, Cost 25, etc.) — five ways to score a decision. v4.9.24 scored Safety 40, Privacy 18, Cost 25. v4.9.18 scored Gains $1000 + $200 + ... v4.9.19 scored BCA $2600 vs $1305. No pack said how 40/18/25 relates to $2600/$1305. Is Safety 40 worth $4000? $400? $40,000? Unknown.
- **Time:** v4.9.1: "Workflow 45m". v4.9.10: "Gates: Ack 15m, Progress 30m, Quality 1h". v4.9.34: "Emergency SOP 2m, Normal SOP 10m". v4.9.54R: "Delay 2h, Audit 5h". No unified Time model (is 1h = $100? Always? For Manager? For Tech? For Tenant?).
- **Cost Limits:** v4.9.1-41 used Tech $500 as "the" limit in ∼20 examples, even though v4.9.27 (Hierarchy) and v4.9.42R (Canonical) later showed Building B limit is $200 (Location, stricter). The early packs *created* the $500 habit that 42R had to fix. The fix needs to go back to 1-41, not just forward.

**3. Missing spine (same as 42-53)**
- No canonical workflow. v4.9.1 used "Fix Leak in 2B" with Washers $50. v4.9.6 used "Fix Leak" with different Washers. v4.9.19 used "Jake to Elevator + Plumber to Leak" with EV $3905. v4.9.33 used "Org A + Org B + Vendor" with different Costs. Reader can't compare examples because each pack invented its own numbers.
- No unified Permission model. Approval / Direct / Delegation / Consent / Exception / Override / Third Way / Escalate were 8 separate packs. They're 1 model with 8 *forms*.
- No unified Evidence model. Test / Statistical / Learning / Audit were 4 packs. They're 1 model with 4 *uses*.

Here's the improved version — **v4.9.1R-41R (Revised)**. One spine, one verdict vocabulary, one Permission model, one Evidence model, one Scoring model, fixed numbers.

---

## v4.9.1R-41R — Core: Policy, Permission, Evidence, Scoring, Accountability (Revised)

### 0. The Spine: Same Canonical Workflow as 42R-53R + 54R

All examples in 1R-41R use **wf_042** (Fix Leak in 2B, Building B, Renovation, P0 Flood, Jake Experienced + Trained, Tenant Elderly) and **canonical limits** from 42R §0:

Cost $200 (Location, stricter than Org $500), Overtime 8h (Team, stricter than Org 10h), Night No (Location+Host), Template v2, SOP Read for all (Team), PPE + Never alone on P0 (Law), PII Never share with Vendor (Law/GDPR), Quality Base P(Fail) 3% (Jake Experienced, Template v2, Trained), P(Injury) 2%.

**If an example in 1R-41R uses a different limit (e.g. "Tech $500"), it is *explicitly* labelled as "Different Context: Building C, Org Policy $500 applies (no Location Policy for C), not Building B". No silent $500.**

### 1. Policy Verdict — One Vocabulary (replaces v4.9.1 + v4.9.7 + v4.9.23 + v4.9.27 + v4.9.34)

Old: Within / Outside / Within with Approval / Forbid / Conflict / Emergency — 6 terms, no hierarchy.
Revised: **Exactly 5 verdicts, in priority order.** System returns *one* verdict, not five.

| Verdict | Meaning | System Action | Example (wf_042, Jake approves \$800) |
| --- | --- | --- | --- |
| **FORBID** | Law / Safety / Privacy Forbid. No Exception, no Approval, no Override can allow it (except Admin + Legal + Ethics, with Log, for Emergency Life-Saving only, v4.9.51R). | **Hard Block.** System Blocks, no "Proceed Anyway" button. | Share PII with Vendor (GDPR Forbid). Dump Refrigerant (EPA Forbid). Delete Audit Log (Forbid). Jake shares Tenant Phone with Vendor → System Hard Blocks. |
| **OUTSIDE** | Policy says No, but Exception / Approval / Third Way / Escalate *could* allow it (with Permission, v4.9.1R §2). | **Soft Block + Permission Path.** System Blocks by default, shows "Get Approval / Request Exception / Third Way / Escalate" buttons. Person cannot Proceed without Permission. | Jake approves \$800 (Limit \$200, Outside). System Soft Blocks, shows "Get Manager Approval (5m, Mobile)" → Manager approves → Verdict becomes WITHIN_WITH_PERMISSION (see below). |
| **WITHIN_WITH_PERMISSION** | Outside, but Permission granted (Approval / Exception / Direct / Delegation / Consent, v4.9.1R §2). Permission has Scope, Limits, Expiry, Log. | **Allow, Log Permission.** System Allows, Logs Permission ID, Permission Expiry, Permission Giver. | Manager approves \$800 (1 day, wf_042 only, Manager p_009, Expires 2026-12-17). System Allows \$800, Logs Permission. After Expiry, Verdict returns to OUTSIDE. |
| **WITHIN** | Policy says Yes, no Permission needed. | **Allow.** System Allows, Logs. | Jake approves \$150 (Limit \$200, Within). System Allows, no Manager needed. |
| **NO_POLICY (GAP)** | No Policy covers this (Gap, v4.9.57 / 54R §7). Policy is missing, not Within, not Outside. | **Block + Create Policy Path.** System Blocks (or Warns, if Low Risk), shows "No Policy for X, Ask Manager, Create Policy, Don't Guess". Person must Ask / Escalate, not Guess (v4.9.43R Ask Button). | Jake uses New Vendor (Plumber Co B, No Vendor Policy for B, Gap) → System shows "No Policy for New Vendor B, Ask Manager, Don't Guess, Create Policy". Manager creates Policy for Vendor B (Insurance, PII, Cost), then Workflow proceeds. |

**Hierarchy Resolution (replaces v4.9.23 + v4.9.27, one rule):**

> **Law > Contract > Host > Employer > Team > Location > Project.** For *Limits* (Cost, Overtime, Hours): **Most Specific Stricter wins** (Location $200 beats Org $500, because Location is more specific and stricter). For *Forbid*: **Any Forbid wins** (if *any* Policy says Forbid, Verdict is FORBID, even if other Policies say Within — Forbid is absolute). For *Emergency*: **Emergency Policy replaces Normal Policy** (v4.9.34, but only if Emergency is *declared* by Manager/Admin, with Log, with Expiry, not by Person self-declaring Emergency to bypass Normal Policy).

**Conflict Resolution (replaces v4.9.23 Cherry-Pick):** If Policies conflict (Org says Within $500, Location says Outside $200), Person **cannot** cherry-pick Org ($500) to allow $800. System resolves via Hierarchy (Location wins, Verdict OUTSIDE $200). Cherry-picking is itself a Violation (Discipline, v4.9.43R Good Faith: If Person cherry-picked in Good Faith (Person didn't know Hierarchy, Person was Not Trained), Person NOT disciplined, Org fixes Training + System (System must *show* Hierarchy, not just Block: "Location $200 wins over Org $500, because Location is stricter, Hierarchy: Location > Org").

### 2. Permission — One Model, 8 Forms (replaces v4.9.15 + v4.9.21 + v4.9.36 + v4.9.37 + v4.9.17 + v4.9.22 + v4.9.35 + v4.9.36 Exception)

Old: Approval, Direct, Delegation, Consent, Exception, Override, Third Way, Escalate were 8 packs. Revised: **They're all Permission.** Permission = **Who** grants **What** to **Whom**, for **Which Workflow**, with **Scope / Limits / Expiry**, with **Log**.

| Permission Form | Who Grants? | Who Receives? | What? | Example (wf_042) |
| --- | --- | --- | --- | --- |
| **Approval** | Manager (Higher Authority) | Jake (Lower) | Approve \$800 (Cost > Limit \$200) | Manager approves \$800, 1 day, wf_042 only, Expires 2026-12-17 |
| **Direct** | Manager / Lead / Router (v4.9.45R) | Jake | Direct Jake to 2B, Fix Flood, P0, Template v2, Washers L, SOP Read, PPE, 2 people | Manager Directs Jake (with Details, v4.9.21: What, Where, When, How, Template, Materials, Safety, Consent — Direct without Details is *incomplete* Direct, Jake can Reject Incomplete Direct: "Manager, Direct is incomplete, no Template, no Washers, no SOP, please complete Direct") |
| **Delegation** | Manager | Lead / System / Jake | Delegate Authority \$1000, 1 day, Building B, P0, when Manager OOO (v4.9.36) | Manager delegates to Lead: Lead can approve \$1000, 1 day, Building B, P0, when Manager OOO. Delegation is *revocable* (Manager can revoke anytime, Log), *expiring* (Expires 1 day, auto-revokes), *scoped* (Building B only, P0 only, \$1000 max). Delegation without Scope/Limits/Expiry is *invalid* (System must Block Delegation without Scope/Limits/Expiry). |
| **Consent** | Tenant (Data Subject / Property Owner) / Guardian (if Tenant lacks Capacity, v4.9.53R) / Employee (Overtime, Photo, PII) | Jake / Manager / Org | Consent to Entry, Consent to Photo, Consent to PII Share (for Evacuation only), Consent to Overtime | Tenant consents to Entry 10:00, Photo of Leak (Bathroom only), PII Share with Vendor for Evacuation only (Delete after). Consent is *Informed* (Tenant knows What, Why, How Long, Who sees), *Specific* (Entry ≠ Photo ≠ PII Share, each needs separate Consent), *Revocable* (Tenant can revoke Consent anytime, Jake must stop, Log), *Expiring* (Consent for Entry 10:00 does NOT allow Entry 23:00). Consent from Tenant who lacks Capacity (Dementia) is *invalid* — Guardian Consent required. |
| **Exception** | Admin (+ Manager, for High Risk) | Jake / Workflow | Exception to Policy (1 day, wf_042 only, e.g. Exception: Jake can approve \$800, even though Limit \$200, because Emergency, Flood, 10 rooms, Manager OOO, Admin grants Exception) | Admin grants Exception: \$800, 1 day, wf_042 only, Reason: Emergency, Flood, Manager OOO, Log. Exception is *not* Policy Change (Policy stays \$200, Exception is 1 day, 1 Workflow). If Exceptions for same Violation ≥3 in 1 month (v4.9.29 Learning: 3+ Exceptions → Policy is wrong, not Person), **Policy must be updated** (Policy Change, v4.9.26), not Exception again. Exception is *temporary*, Policy Change is *permanent*. |
| **Override** | Human (Manager / Jake) | System | Override System (System says "Block v1", Human says "Allow v1, Emergency, v2 is broken, v1 is only Template that works, Log, Reason") | Manager Overrides System Block v1 (Emergency, v2 broken, v1 is only Template, Log, Reason, Admin reviews Override in 24h). Override is *Human wins over System* (v4.9.35), **except** L5 Forbid Block (System Blocks Delete Audit, Share PII, Dump Refrigerant — Human *cannot* Override L5 Forbid, System is Guardrail, v4.9.45R). Override without Reason + Log is *invalid* (System must Block Override without Reason). |
| **Third Way** | Manager + Jake (together) | Workflow | Third Way: Neither Violate nor Block, but *Alternative* that satisfies Policy + Goal (v4.9.17: Vendor via Office, not PII Share; Jake + Sarah, 8h, not Jake alone 11h; Daytime Entry, not Night; Photo with Consent, not without) | Third Way for wf_042: Manager approves \$800 (Approval) + Jake works 8h with Sarah (not 11h alone) + Daytime Entry (not Night) + Photo with Consent + Vendor via Office (no PII Share) → EV -\$397 (v4.9.54R), not -\$13,897 (Violate). Third Way is *always* preferred over Violate (BCA: Third Way EV > Violate EV, v4.9.54R Break-Even Negative). |
| **Escalate** | Jake / Manager | Admin / Legal / Ethics / Finance | Escalate Dilemma (Ethical, Legal, Policy Gap, No Viable Outcome, v4.9.15) | Jake escalates: "No Viable Outcome: Cost \$800, Limit \$200, Manager OOO, Flood P0, 1h Deadline, What Would Make Viable? Increase Limit to \$800 (Admin) OR Delegate to Lead (Manager) OR Exception (Admin) OR Third Way (Vendor via Office, Plumber \$800, Jake does Elevator)?" Escalate is *not* "Pass the buck" — Escalate must include *Options* (What Would Make Viable? v4.9.15), not just "I can't do it, you do it". |

**Permission Rules (replaces 8 packs' rules):**

1. **Permission must have Scope / Limits / Expiry / Log.** Permission without Scope ("Approve $800, whenever, wherever") is invalid. Permission without Expiry ("Approve $800 forever") is invalid. Permission without Log ("Manager said OK, no Log") is invalid (Audit cannot verify, v4.9.40).
2. **Permission must be from Higher Authority** (Manager can approve $800 for Jake, Jake cannot approve $800 for himself, Lead cannot approve $800 if Lead's Limit is $500). Self-Permission is invalid.
3. **Permission does not override Forbid** (Manager cannot approve PII Share with Vendor, Admin cannot approve Dump Refrigerant, Owner cannot approve Delete Audit Log — Forbid is absolute, only Admin+Legal+Ethics can allow Forbid Exception for Emergency Life-Saving, with Log, v4.9.51R).
4. **Permission expires.** After Expiry, Verdict returns to OUTSIDE. System must *auto-revoke* expired Permission (System Blocks $800 after Expiry, even if Manager approved yesterday, Manager must re-approve today).
5. **Permission is revocable.** Manager can revoke Approval / Direct / Delegation anytime, Log, Notify Receiver ("Manager revoked Approval $800, Jake cannot approve $800, Jake must get new Approval").

### 3. Evidence — One Model, 4 Uses (replaces v4.9.5 + v4.9.12 + v4.9.29 + v4.9.40)

Old: Test Evidence, Statistical Evidence, Learning Evidence, Audit Evidence — 4 meanings. Revised: **Evidence = Fact + Source + Date + Confidence.** One standard, 4 uses.

| Evidence Field | What It Is | Example |
| --- | --- | --- |
| **Fact** | What happened? (Timeline, v4.9.48: 10:00 Jake assigned, 10:05 Jake goes to 2B, 10:10 Jake uses Template v1, etc.) | Fact: Jake used Template v1 for wf_042 |
| **Source** | Where did Fact come from? (System Log, Photo, Sensor, Human Report, Audit, etc.) Source must be *reliable* (System Log > Human Memory, Photo > Human Report, Sensor > Human Estimate). | Source: System Log (Template v1 selected, 10:10, Jake p_001) — Reliable. Human Memory ("I think Jake used v1") — Unreliable, needs Corroboration (System Log + Photo). |
| **Date** | When did Fact happen? (Timestamp, not "last week") | Date: 2026-12-16 10:10:00 |
| **Confidence** | How sure are we? (High: System Log + Photo + Sensor all agree. Medium: Human Report + System Log agree. Low: Human Memory only, no Corroboration.) | Confidence: High (System Log + Photo of Template v1 + Jake's Report all agree Jake used v1) |

**4 Uses of Evidence (one model, 4 uses):**

| Use | Question | Evidence Standard | Example |
| --- | --- | --- | --- |
| **Testing** (v4.9.5) | Does System work? (Does System Block v1? Does System Allow \$200? Does System Hard Block PII Share?) | Test Evidence: System Log (Test Case, Input, Output, Pass/Fail), 100% Pass required before Deploy (All tests green, `pytest`, v4.9.50). | Test: Input Template v1, Expected System Blocks (Forbid, v1 retired), Actual System Blocks, Pass. Test: Input \$800, Manager Approval, Expected System Allows, Actual System Allows, Pass. |
| **Statistical Testing** (v4.9.12) | Is Difference Real? (Quality Fail 25% → 3%, is it Real or Noise? P <0.05?) | Statistical Evidence: Sample Size (N ≥ 30 Workflows), P-value (P <0.05 = Real, P ≥0.05 = Noise, Could be Chance), Confidence Interval (95% CI: Quality Fail 3% ± 2% = 1%-5%). | Template v1: N=100, Fail 25%. Template v2: N=100, Fail 3%. Difference 22%, P <0.001 (Real, not Noise), 95% CI: 18%-26% (Difference is 18%-26%, not 0%). Conclusion: v2 is *really* better than v1, not Noise. |
| **Learning** (v4.9.29) | What did we Learn? (3+ Exceptions for same Violation → Policy is wrong, not Person. 3+ Violations for same Policy → Policy is unclear / System is wrong / Training is missing.) | Learning Evidence: Exceptions Count, Violations Count, Conflicts Count, Gaps Count, with Timeline (When did Exceptions start? After Policy Change? After New Vendor? After Training Cut?). | Learning: 10 Exceptions for Cost \$800 in 1 month (all for Building B, all \$800, all Flood P0) → Policy is wrong (Location \$200 is too low for Flood P0 in Building B, Flood P0 costs \$800, Policy should be \$800 for Flood P0, not \$200). Policy Change: Location \$200 → \$800 for Flood P0 (Admin + Manager, v4.9.26 Communicate, v4.9.28 Simulate). |
| **Auditing** (v4.9.40) | Did Org follow Policy? (Audit 10 Workflows, Independent Check, Did Workflows follow Policy? Did System Block Forbid? Did Manager approve \$800 with Log? Did Jake use Template v2?) | Audit Evidence: Audit Log (System Log, Immutable, v4.9.32 Data Policy: Audit Log never deleted, even Admin cannot delete), Random Sample (10 Workflows, Random, not Cherry-picked by Manager), Independent Checker (Auditor from another Team, not Manager, not Jake). | Audit: 10 Workflows, Random Sample, Independent Auditor finds 2 Workflows used Template v1 (System should have Blocked v1, System didn't Block, System Bug, Fix System: Hard Block v1, v4.9.44R Sunset). Audit finds 1 Workflow shared PII with Vendor (System should have Blocked PII Share, System didn't Block, System Bug, Fix System). |

**Evidence Rule (replaces 4 packs):** No Decision without Evidence. No Policy Change without Evidence (Learning: 3+ Exceptions, Statistical: P<0.05, Audit: Random Sample). No Discipline without Evidence (Audit Log + Photo + System Log, not Human Memory only). No Approval without Evidence (Manager approves $800, Manager must have Evidence: Cost Estimate $800, Flood P0, Template v2, Washers L, SOP Read, etc., not just "Jake said $800").

### 4. Scoring — One Model (replaces v4.9.13 + v4.9.14 + v4.9.18 + v4.9.19 + v4.9.24)

Old: Estimate, Select, Gain-Loss, BCA, Dynamic Precedence (40/18/25) — 5 scoring systems, no conversion. Revised: **One Scoring Model: EV (v4.9.54R) + Precedence (for Forbid / Emergency, when EV is not enough).**

**Scoring Steps (for any Decision: Approve $800? Direct Jake to Flood or Elevator? Patch $150 or Fix $5,000? Violate or Third Way?):**

1. **Check Forbid first.** If Action is Forbid (PII Share, Dump Refrigerant, Delete Audit), **Stop. Do NOT do EV. Forbid wins.** EV is irrelevant for Forbid (EV of PII Share might be +$100 (Vendor fixes faster), but Forbid wins, EV doesn't matter). Dynamic Precedence (v4.9.24) was *trying* to say this (Safety 40 > Cost 25), but Scoring it as 40/25 was confusing. Revised: **Forbid is a Gate, not a Score.** If Forbid, Block. If not Forbid, proceed to EV.
2. **Check Emergency.** If Emergency is *declared* (Manager/Admin declares Emergency, Log, Expiry), **Emergency Policy replaces Normal Policy** (v4.9.34). Score with Emergency Policy Limits (Tech $2,000, Overtime 14h, SOP 2m, Work 24h), not Normal Policy Limits. EV with Emergency Policy is *different* from EV with Normal Policy (Emergency EV -$5k, Normal during Emergency EV -$100k, v4.9.59).
3. **Calculate EV (v4.9.54R).** EV = Cash + Time + Safety + Legal + Reputation + Policy + Sustainability (No Double-Count, §1 Taxonomy, Formula A/B, §2). For wf_042: Violate EV -$13,897, Alternative EV -$397, BCA: Alternative $13,500 better (v4.9.54R §3). **This is the Score.**
4. **Check Uncertainty (v4.9.60 / 54R §9).** Report Most-Likely EV + Range + 90% CI + Tornado + Break-Even. Don't report Point EV alone.
5. **Check R (v4.9.54R §10).** If R ≥ 1 (Fix backfires / goes Viral), don't do Fix as-is, pair with Preventer, Pilot, measure R.
6. **Check Irreversibility (v4.9.54R §11B).** Irreversible effects (PII Leak, Injury, Contract Loss, Death) get Decision Weight 2× (in decision, not in EV math).
7. **Decide:** Choose Higher EV (BCA), *unless* Forbid (Gate), *unless* Emergency Policy changes Limits, *unless* R ≥ 1 (Fix backfires), *unless* Irreversible effects dominate (Decision-weighted EV).

**What happened to Dynamic Precedence 40/18/25 (v4.9.24)?** Replaced. 40/18/25 was a *proxy* for EV (Safety 40 ≈ Safety Cost $10k × P 10% = $1k, Cost 25 ≈ Cost $800, etc.), but proxy was opaque. Revised: **Use EV directly, not 40/18/25.** If you must use Precedence (e.g. System needs fast, simple rule for Real-time Direct, cannot calculate full EV in 1 second), use: **Safety (Life) > Legal (Forbid) > Privacy > Cost > Time > Convenience.** That's the *order*, not scores. For full Decision, use EV.

**What happened to Gain-Loss (v4.9.18) and BCA (v4.9.19)?** Unified. Gain-Loss = EV components (Gains: Cash + Time + Quality + Safety + Reputation + Future + Sustainability, Losses: Cost + Damage + Rework + Fine + Injury + Lawsuit + Contract Loss). BCA = Compare EV(Option A) vs EV(Option B), Choose Higher EV. One model, not two.

### 5. Accountability — One Model (replaces v4.9.39 RACI + v4.9.41 Whistleblowing + v4.9.48 Postmortem Accountability)

Old: RACI (Responsible / Accountable / Consulted / Informed), Whistleblowing (Reporter Protected), Postmortem (Accountable ≠ Blame) — 3 packs, overlapping. Revised: **One Accountability Model.**

| Role | Meaning | Who for wf_042? |
| --- | --- | --- |
| **Responsible (R)** | Does the work. | Jake (does Fix Leak) |
| **Accountable (A)** | Owns the outcome. **Exactly 1 Person** is Accountable per Workflow (not 2, not 0). Accountable Person owns Fixing System if Workflow fails (Postmortem Action Items, v4.9.48). | Manager (owns Outcome for wf_042, Manager directed Jake, Manager approved \$800, Manager is Accountable for Outcome, even if Jake did Work). If Manager delegates to Lead, Lead becomes Accountable (Delegation transfers Accountability, v4.9.36, with Log, with Scope/Limits/Expiry). |
| **Consulted (C)** | Asked before Decision. | Lead (Consulted for Solder, Template v2, Washers L), Admin (Consulted for Policy, System), Legal (Consulted for PII, Privacy, Consent). |
| **Informed (I)** | Told after Decision. | Owner (Informed: Leak fixed, Cost \$800, Quality Passed), Tenant (Informed: Leak fixed, Entry 10:00, Photo of Leak, PII not shared), Finance (Informed: Cost \$800, Budget). |
| **System (S)** | System is **never** Accountable (v4.9.39, correct, unchanged). System is a Tool (L0-L5, v4.9.45R). Person who *delegated* to System is Accountable for System's Actions (Manager delegated L4 Direct to Router, Manager is Accountable for Router's Direct). Person who *configured* System is Accountable for System's Configuration (Admin configured System to Block v1, Admin is Accountable if System doesn't Block v1, System Bug). |  |

**Accountability Rules (revised, unified):**

1. **Exactly 1 Accountable per Workflow.** If 2 People think they're Accountable, they'll both assume the other will Fix System, neither will Fix System, System stays broken. If 0 People are Accountable, no one Fixes System. System must *require* 1 Accountable before Workflow starts (System Blocks Workflow if Accountable is null).
2. **Accountable ≠ Blame.** Accountable Person owns Fixing System (Postmortem Action Items), Accountable Person is **not** shamed/punished/fired for Mistake (Blameless Postmortem, v4.9.48, Good Faith Rule, v4.9.42R §2). Blame is *separate* from Accountability: Blame = Shame/Punish/Fire (for Malicious Violation only, v4.9.42R Good Faith: Malicious → Discipline, Good Faith → Train, Fix System).
3. **Whistleblowing = Accountability for Reporting.** Reporter (Good Faith) is **Protected** (No Retaliation, No Discipline, No Firing, v4.9.41, correct, unchanged). Reporter who reports *Maliciously* (lies, to get Bonus, to harm Manager) is **NOT** protected (Malicious Report → Discipline, v4.9.42R Reporting Bonus: Malicious → No Bonus + Discipline). Reporter who reports *Anonymously* is Protected (System must allow Anonymous Report, System must not Log Reporter IP/Name for Anonymous Report, v4.9.41).
4. **Escalation = Transfer of Accountability (with Log).** When Jake escalates to Manager ("No Viable Outcome, What Would Make Viable?"), Accountability *transfers* from Jake to Manager (Manager must decide, Manager is now Accountable for Decision, Jake is no longer Accountable for Decision, Jake is still Responsible for Doing). Escalation without Log is invalid (System must Log Escalation: Who escalated, When, Why, What Options, Who is now Accountable).

### 6. Gates, Silent Failures, Time, Cost, Location, Cross-Org, Emergency, Disaster — Unified (replaces v4.9.10 + v4.9.11 + v4.9.33 + v4.9.34 + v4.9.37)

Old: Gates (v4.9.10), Silent Failures (v4.9.10), Time (v4.9.11), Cost (v4.9.11), Location (v4.9.11), Cross-Org (v4.9.33), Emergency (v4.9.34), Disaster (v4.9.34), Consent (v4.9.37) — 8 packs, overlapping. Revised: **Gates + Context, one model.**

**Gates (v4.9.10R):** Workflow cannot proceed to next Stage until Gate passes. Gates are *System-enforced* (Hard Block if Gate fails, not Soft Warn, otherwise People skip Gates, v4.9.30 Enforcement).

| Gate | What? | If Fail? | Example (wf_042) |
| --- | --- | --- | --- |
| **Ack Gate** | Person must Ack Direct in 15m (Direct, v4.9.21: Ack Required) | If No Ack in 15m, System Escalates to Manager ("Jake did NOT Ack, Jake may be OOO, Reassign?"), Manager reassigns to Sarah, Workflow not blocked (Silent Failure Detection, v4.9.10). | Manager Directs Jake to 2B, Jake Acks in 5m (Gate Pass). If Jake does NOT Ack in 15m (Jake OOO), System Escalates, Manager reassigns to Sarah. |
| **SOP Gate** | Person must Read SOP before Work (SOP Read, v4.9.1R §0: SOP Read for all, Team) | System Blocks Work until SOP Read (Hard Block, v4.9.30). Person cannot start Work without SOP Read. | Jake must Read SOP (Template v2, Washers L, Solder, Safety, PPE) before Soldering. System Blocks Soldering until SOP Read = True. |
| **Safety Gate** | Person must Pass Safety Check (PPE, Never alone on P0, Shutoff, Evacuation, etc.) before Work | System Blocks Work until Safety Check Pass. | Jake must wear PPE, must work with Sarah (2 people, Never alone on P0), must shut off water, must evacuate Tenant if needed. System Blocks Work until Safety Check Pass. |
| **Consent Gate** | Person must Get Consent (Entry, Photo, PII Share, Overtime) before Work (Consent, v4.9.1R §2) | System Blocks Entry/Photo/PII Share until Consent = True (except Emergency, v4.9.34: Emergency Entry without Consent, Log, Minimise, Notify). | Jake must get Tenant Consent for Entry 10:00, Photo of Leak (Bathroom only). System Blocks Entry until Consent = True. Emergency: Flood, Tenant unconscious, Jake enters without Consent (Emergency, Log, Minimise, Notify, v4.9.51R). |
| **Quality Gate** | Person must Pass Quality Check (Independent, not Self-Reported, v4.9.42R) before Workflow closes | System Blocks Workflow Close until Quality Check Pass (Independent). Person cannot mark Quality Passed for own Work. | Lead checks Jake's Work (Independent, Lead from another Team or System Sensor, not Jake, not Jake's Friend), Lead marks Quality Passed, System Allows Workflow Close. If Quality Fail, System Blocks Close, Rework required. |
| **PII Gate** | System must Block PII Share with Vendor (Forbid, v4.9.1R §1) | System Hard Blocks PII Share. No "Proceed Anyway". | Jake tries to share Tenant Phone with Vendor → System Hard Blocks, shows "PII Share Forbid (GDPR), Vendor coordinates via Office (Third Way), Click to Call Office". |

**Silent Failures (v4.9.10R):** System must detect *absence* of Action (No Ack, No Progress, No Quality Check, No Log) and Alert Manager. Silent Failure = Workflow appears OK (no Violation, no Error), but Workflow is *stuck* (Jake didn't Ack, Jake didn't Progress, Jake didn't Log, System doesn't know Workflow is stuck, Manager doesn't know, Flood spreads). System must Alert: "wf_042: No Ack in 15m, No Progress in 30m, No Quality Check in 1h — Workflow may be stuck, Manager check Jake (OOO? Tired? Blocked?)".

**Context (Time / Cost / Location / Cross-Org / Emergency / Disaster, unified):**

- **Time:** Time is *not* just "Workflow 45m". Time has *Deadlines* (P0 Flood: 1h, P1: 4h, P2: 24h, v4.9.1), *Gates* (Ack 15m, Progress 30m, Quality 1h, v4.9.10R), *Overtime* (8h, Team, v4.9.1R §0), *Night* (No work 22:00-06:00, Location+Host), *Expiry* (Permission Expires, Consent Expires, Delegation Expires, Exception Expires). All Time is *System-enforced* (System Blocks if Deadline missed? No — System *Alerts* if Deadline missed, Manager *decides* (Escalate, Reassign, Extend Deadline with Approval, v4.9.1R §2 Permission: Deadline Extension needs Manager Approval, Log).
- **Cost:** Cost is *not* just "$500". Cost has *Limits* (Cost $200, Location, v4.9.1R §0), *Budget* (Building B Budget $10k/month, Finance), *Overrun* (Cost > Budget, Finance Audits, v4.9.56 Cost Erosion), *BCA* (EV, v4.9.1R §4). Cost Approval needs *Evidence* (Cost Estimate, v4.9.1R §3: Manager approves $800 with Evidence, not just "Jake said $800").
- **Location:** Location is *not* just "Building B". Location has *Policy* (Location $200, No night work, PPE, etc., v4.9.1R §0), *Accessibility* (Stairs Only vs Elevator, v4.9.53R), *Resources* (Washers in stock vs Out of stock, v4.9.59 Scarce), *Tenants* (Elderly, Deaf, Blind, Wheelchair, Dementia, Spanish, v4.9.53R). Location Check before Assign (Target Check, v4.9.21: Is Target Present? Capable? Has Time? Has Resources? Can Access Location? Can Receive Notice?).
- **Cross-Org:** Cross-Org Workflow (Org A + Org B + Vendor + Tenant) needs *Contract* (v4.9.33: Contract says which Policy wins, Law > Contract > Host > Employer > Team > Location > Project, v4.9.1R §1 Hierarchy). No Contract = Gap (v4.9.57 / 54R §7: No Policy for Cross-Org, People Guess, Cherry-Pick, Conflict, Blocked). Cross-Org *without* Contract must *Block* (System Blocks Cross-Org Workflow without Contract, Manager + Admin + Legal create Contract, then Workflow proceeds).
- **Emergency / Disaster:** Emergency is *declared* (Manager/Admin declares Emergency, Log, Expiry, v4.9.34). Emergency Policy *replaces* Normal Policy (Tech $2,000, Overtime 14h, SOP 2m, Work 24h, Entry without Consent, v4.9.34). Disaster Policy *replaces* Emergency Policy (Tech $5,000, Overtime 16h, External Vendors, v4.9.34). Person *cannot* self-declare Emergency to bypass Normal Policy (Self-declared Emergency is Violation, Manager/Admin must declare Emergency, with Evidence: Flood in 10 rooms, 10 Tenants evacuated, etc., v4.9.1R §3 Evidence).

### 7. Simulation, Learning, Communication, Versioning, Transparency, Explainability, Data — Unified (replaces v4.9.26 + v4.9.28 + v4.9.29 + v4.9.32 + v4.9.38)

Old: Communicate (v4.9.26), Simulate (v4.9.28), Learn (v4.9.29), Data (v4.9.32), Transparency (v4.9.38), Explainability (v4.9.38) — 6 packs, overlapping. Revised: **One Change Loop.**

```
Policy Change Loop (v4.9.1R §7, replaces v4.9.26 + v4.9.28 + v4.9.29 + v4.9.32 + v4.9.38):
    1. Learn: Audit / Exceptions / Violations / Conflicts / Gaps / Whistleblowing / Postmortem → Learn (v4.9.29: 3+ Exceptions → Policy wrong, 3+ Violations → Policy unclear, Gap → No Policy, etc.)
    2. Simulate: Before Changing Policy, Simulate (v4.9.28: What happens if Cost $200 → $800? What happens if Template v1 → v2? EV? Conflicts? R? Second-Order? Network? v4.9.54R)
    3. Decide: BCA (v4.9.1R §4: EV(Change) vs EV(No Change), Choose Higher EV, Check Forbid, Check R < 1, Check Irreversibility)
    4. Version: Policy Versioning (v4.9.26: Policy v1 → v2, Version Number, Date, Author, Reason, Evidence, Simulate Results, Rollback Plan: If v2 fails, Rollback to v1 in 1 day)
    5. Communicate: Notify all affected People (v4.9.26: Who is affected? Jake, Sarah, Manager, Lead, Admin, Owner, Tenant, Vendor? How? System + Email + Meeting + Training? When? Before Effective Date (1 week before, not Day Of)? What? What changed, Why, Evidence, What to do differently, Ask Button (v4.9.43R: Person can Ask, Don't Guess))
    6. Train: Train People on New Policy (v4.9.43R: Training + Quiz 80% + Shadowing if needed + Mentor, Gradual Authority)
    7. Deploy: Deploy Policy (System: Update Rules, Test 100% Pass, v4.9.1R §3 Testing, Deploy, Monitor)
    8. Audit: Audit after 1 month (v4.9.40: Did Policy Change work? Did Metrics improve? Did Violations decrease? Did Second-Order happen? Did R < 1?)
    9. Transparency / Explainability: System must Explain Decision (v4.9.38: "Why was $800 Blocked? Because Location $200 wins over Org $500, Hierarchy: Location > Org, Evidence: Location Policy $200, Org Policy $500, Hierarchy Rule, v4.9.1R §1"). Person can Ask "Why?" (Ask Button, System Explains, Person understands, Person trusts System, Person does NOT bypass System).
    10. Data: PII (Redact for Learning, Delete after 1y, v4.9.32), Accessibility Info (Keep for Safety, v4.9.53R), Audit Log (Never Delete, even Admin cannot Delete, v4.9.32), Evidence (Fact + Source + Date + Confidence, v4.9.1R §3, Keep for Audit, 1y or 7y for Host Audit Log, v4.9.1R §0: Host Audit Log 7y).
```

**Communication Rule (replaces v4.9.26 "Communicate Policy Change"):** If Org did **NOT** Communicate Policy Change to Person, Person is **NOT** accountable for violating New Policy (Org accountable, v4.9.43R Good Faith: Person didn't know, Person acted in Good Faith, Org must Train + Communicate, not Discipline). System must *prove* Communication (System Log: Person received Notice, Person opened Notice, Person passed Quiz, Person signed "I read Policy" — not just "Manager sent Email, Manager assumes Person read Email").

---

### The Improved Engine (replaces ∼30 engines in v4.9.1-41 with 1)

```python
# engine/core_R.py - REVISED, v4.9.1R-41R (replaces ~30 engines in v4.9.1-41)
def core_decision(db, workflow, person, action, circumstance=None):
    """
    Unified Core: Policy Verdict + Permission + Evidence + Scoring + Accountability + Gates + Context + Change Loop
    Steps:
            1. Verdict: Resolve Hierarchy (Law > Contract > Host > Employer > Team > Location > Project, Most Specific Stricter for Limits, Any Forbid wins, Emergency replaces Normal if Declared) → Verdict (FORBID / OUTSIDE / WITHIN_WITH_PERMISSION / WITHIN / NO_POLICY)
            2. Permission: If OUTSIDE, Check Permission (Approval / Direct / Delegation / Consent / Exception / Override / Third Way / Escalate) — Permission must have Scope/Limits/Expiry/Log, from Higher Authority, not override Forbid, expires, revocable. If Permission granted → WITHIN_WITH_PERMISSION. If no Permission → Block + Show Permission Path.
            3. Gates: Check Gates (Ack 15m, SOP Read, Safety Check, Consent, Quality Independent, PII Block) — Hard Block if Gate fails, Silent Failure Detection (No Ack/No Progress/No Quality → Alert Manager).
            4. Evidence: Decision must have Evidence (Fact + Source + Date + Confidence). No Decision without Evidence. No Policy Change without Evidence (3+ Exceptions + P<0.05 + Audit Random Sample).
            5. Scoring: If Forbid → Block (Gate, not Score). Else Calculate EV (v4.9.54R: Cash+Time+Safety+Legal+Reputation+Policy+Sustainability, No Double-Count, Formula A/B) + Uncertainty (Range + 90% CI + Tornado + Break-Even) + R (Feedback/Second-Order/Network, R<1 required) + Irreversibility (2× in decision). Choose Higher EV (BCA).
            6. Accountability: Exactly 1 Accountable per Workflow (System Blocks if null). Accountable ≠ Blame. Good Faith → Train + Fix System, Malicious → Discipline + Fix System. Whistleblowing: Good Faith Reporter Protected, Malicious Reporter Disciplined.
            7. Change Loop: Learn → Simulate → Decide (BCA) → Version → Communicate (Prove Communication, System Log + Quiz + Sign) → Train → Deploy (Test 100% Pass) → Audit (1 month) → Transparency (Explain Why) → Data (PII Delete 1y, Audit Never Delete, Accessibility Keep for Safety).
    """
    pass
```

**Rules (10, replaces ∼200 rules in v4.9.1-41):**

```json
[
  {"id": "rule_core_verdict", "pack": "core_R", "when": {"all": [{"field": "policy.hierarchy", "op": "==", "value": true}]}, "then": [{"action": "verdict_one", "value": "One Verdict: FORBID / OUTSIDE / WITHIN_WITH_PERMISSION / WITHIN / NO_POLICY (GAP). Hierarchy: Law > Contract > Host > Employer > Team > Location > Project. Limits: Most Specific Stricter wins (Location $200 > Org $500). Forbid: Any Forbid wins. Emergency: Emergency Policy replaces Normal if Declared (Manager/Admin, Log, Expiry)."}]},
  {"id": "rule_core_permission", "pack": "core_R", "when": {"all": [{"field": "verdict", "op": "==", "value": "OUTSIDE"}]}, "then": [{"action": "permission_path", "value": "OUTSIDE → Permission Path: Approval / Direct / Delegation / Consent / Exception / Override / Third Way / Escalate (8 forms, 1 model: Who grants What to Whom, Scope/Limits/Expiry/Log, Higher Authority, Not override Forbid, Expires, Revocable). Permission granted → WITHIN_WITH_PERMISSION. No Permission → Block."}]},
  {"id": "rule_core_gates", "pack": "core_R", "when": {"all": [{"field": "workflow.gate", "op": "==", "value": "fail"}]}, "then": [{"action": "hard_block_gate", "value": "Gates: Ack 15m, SOP Read, Safety Check, Consent, Quality Independent, PII Block — Hard Block if Gate fails. Silent Failure: No Ack/No Progress/No Quality → Alert Manager."}]},
  {"id": "rule_core_evidence", "pack": "core_R", "when": {"all": [{"field": "decision.evidence", "op": "==", "value": null}]}, "then": [{"action": "block_no_evidence", "value": "No Decision without Evidence (Fact + Source + Date + Confidence). No Policy Change without Evidence (3+ Exceptions + P<0.05 + Audit Random Sample). No Discipline without Evidence (Audit Log + Photo + System Log, not Memory only)."}]},
  {"id": "rule_core_scoring", "pack": "core_R", "when": {"all": [{"field": "decision.forbid", "op": "==", "value": false}]}, "then": [{"action": "score_ev", "value": "Scoring: If Forbid → Block (Gate, not Score). Else EV (v4.9.54R: Cash+Time+Safety+Legal+Reputation+Policy+Sustainability, No Double-Count, Formula A/B) + Uncertainty (Range + 90% CI + Tornado + Break-Even) + R (<1 required) + Irreversibility (2× in decision). Choose Higher EV (BCA). 40/18/25 replaced by EV."}]},
  {"id": "rule_core_accountability", "pack": "core_R", "when": {"all": [{"field": "workflow.accountable", "op": "==", "value": null}]}, "then": [{"action": "block_no_accountable", "value": "Exactly 1 Accountable per Workflow (System Blocks if null). Accountable ≠ Blame. Good Faith → Train + Fix System, Malicious → Discipline + Fix System. Whistleblowing: Good Faith Protected, Malicious Disciplined."}]},
  {"id": "rule_core_communicate_prove", "pack": "core_R", "when": {"all": [{"field": "policy.change.communicated", "op": "==", "value": false}]}, "then": [{"action": "org_accountable", "value": "If Org did NOT Communicate Policy Change (Prove: System Log + Quiz + Sign, not just Email Sent), Person NOT accountable for violating New Policy (Good Faith), Org accountable, Train + Communicate, Don't Discipline."}]},
  {"id": "rule_core_cherry_pick", "pack": "core_R", "when": {"all": [{"field": "person.cherry_pick", "op": "==", "value": true}]}, "then": [{"action": "block_cherry_pick", "value": "Cherry-Pick (Choose Org $500 to allow $800, Ignore Location $200) is Violation. System must Show Hierarchy (Location $200 wins, Why), not just Block. Good Faith Cherry-Pick (Not Trained, didn't know Hierarchy) → Train, Don't Discipline."}]},
  {"id": "rule_core_change_loop", "pack": "core_R", "when": {"all": [{"field": "policy.change", "op": "==", "value": true}]}, "then": [{"action": "change_loop", "value": "Policy Change Loop: Learn → Simulate → Decide (BCA) → Version → Communicate (Prove) → Train → Deploy (Test 100% Pass) → Audit (1 month) → Transparency (Explain Why) → Data (PII Delete 1y, Audit Never Delete, Accessibility Keep for Safety)."}]},
  {"id": "rule_core_health_low", "pack": "core_R", "when": {"all": [{"field": "core_R.health", "op": "<", "value": 70}]}, "then": [{"action": "create_flag", "value": "P1"}]}
]
```

| # | Operation ID | Name (replaces ∼200 Ops in v4.9.1-41) |
| --- | --- | --- |
| 1 | `op_core_decide` | Core Decision (Unified: Verdict + Permission + Gates + Evidence + Scoring + Accountability + Change Loop) |
| 2 | `op_core_verdict` | Policy Verdict (FORBID / OUTSIDE / WITHIN_WITH_PERMISSION / WITHIN / NO_POLICY, Hierarchy) |
| 3 | `op_core_permission` | Permission (8 forms, 1 model: Approval/Direct/Delegation/Consent/Exception/Override/Third Way/Escalate) |
| 4 | `op_core_gates` | Gates (Ack/SOP/Safety/Consent/Quality/PII, Hard Block, Silent Failure Detection) |
| 5 | `op_core_evidence` | Evidence (Fact+Source+Date+Confidence, Test/Statistical/Learning/Audit) |
| 6 | `op_core_scoring` | Scoring (EV + Uncertainty + R + Irreversibility, BCA, Forbid Gate) |
| 7 | `op_core_accountability` | Accountability (RACI, Exactly 1 Accountable, Accountable≠Blame, Whistleblowing) |
| 8 | `op_core_context` | Context (Time/Cost/Location/Cross-Org/Emergency/Disaster, Gates + Deadlines + Expiry) |
| 9 | `op_core_change` | Change Loop (Learn → Simulate → Version → Communicate (Prove) → Train → Deploy → Audit → Transparency → Data) |
| 10 | `op_core_export` | Export Core Report |

**CLI (revised):**

```bash
# One call, not ~30 separate CLIs
python -m engine.cli core-R --decide --workflow wf_042 --person p_001 --action "approve_800" --actor p_001
# → Verdict: OUTSIDE (Location $200 wins over Org $500, Hierarchy: Location > Org, Most Specific Stricter wins)
# → Permission Path: Get Manager Approval (5m, Mobile) / Request Exception (Admin, 1 day) / Third Way (Vendor via Office, Plumber $800, Jake does Elevator) / Escalate (No Viable Outcome, What Would Make Viable?)
# → Gates: SOP Read? No (Jake hasn't Read SOP) → Hard Block Work until SOP Read. Consent? No (Tenant hasn't consented to Entry 10:00) → Hard Block Entry until Consent. Quality? N/A (Workflow not done yet).
# → Evidence: Cost Estimate $800? No Evidence (Jake said $800, no Estimate, no Template v2, no Washers L) → Manager cannot Approve without Evidence, Jake must provide Evidence (Template v2, Washers L, SOP Read, Cost Estimate).
# → Scoring: Violate EV -$13,897 (v4.9.54R) vs Alternative EV -$397, BCA: Alternative $13,500 better, 90% CI -$2k to -$50k, Tornado #1 Contract Loss, Break-Even -8.5% (Violate never better), R <1 required (Third Way R 0.1, Violate R 1.2, Violate backfires).
# → Accountability: Manager is Accountable (1 Accountable), Jake is Responsible, Lead Consulted, Owner/Tenant/Finance Informed. System is never Accountable.
# → Decision: Block $800, Get Manager Approval with Evidence, Work 8h with Sarah, Daytime Entry, Photo with Consent, Vendor via Office, Template v2, SOP Read, Quality Independent, EV -$397 (Alternative), not -$13,897 (Violate).
```

---

**Current version is now v4.9.1R-41R — Revised, Reconciled, Unified (replaces v4.9.1-41).**

| Version | What Changed | Rules | Ops |
| --- | --- | --- | --- |
| **v4.9.1-41 (old)** | ∼30 packs, ∼200 Rules, ∼200 Ops, 5 Verdict vocabularies, 8 Permission packs (treated as separate), 4 Evidence meanings, 5 Scoring systems (40/18/25 vs \$2600 vs Gain-Loss), Tech \$500 habit (wrong for Building B \$200), no canonical workflow, no unified Change Loop | ∼1043 (baseline before 42R) | ∼765 |
| **v4.9.1R-41R (revised)** | **1 pack, 10 Rules, 10 Ops**, 1 Verdict vocabulary (5 verdicts, 1 Hierarchy), 1 Permission model (8 forms, 1 model: Who/What/Whom/Scope/Limits/Expiry/Log), 1 Evidence model (Fact+Source+Date+Confidence, 4 uses), 1 Scoring model (EV + Uncertainty + R + Irreversibility, Forbid Gate, 40/18/25 replaced by EV), 1 Accountability model (Exactly 1 Accountable, Accountable≠Blame, Whistleblowing unified), 1 Gates model (Ack/SOP/Safety/Consent/Quality/PII, Hard Block, Silent Failure), 1 Context model (Time/Cost/Location/Cross-Org/Emergency/Disaster), 1 Change Loop (Learn→Simulate→Version→Communicate(Prove)→Train→Deploy→Audit→Transparency→Data), Canonical wf_042 + Limits (Cost \$200, Overtime 8h, Template v2, P Fail 3% for Jake) used everywhere | **∼1,063** (1,043 baseline + 10R Core + 10R Human-System + 10R Effect = 1,073, minus archived old packs, net ∼1,063 canonical) | **∼785** (765 baseline + 30R) |

**Combined, the whole system is now 3 Revised packs, not 63 packs:**

| Layer | Pack | Rules | Ops | What It Is |
| --- | --- | --- | --- | --- |
| **Core** | **v4.9.1R-41R** | 10R | 10R | Verdict + Permission + Gates + Evidence + Scoring + Accountability + Context + Change Loop |
| **Human-System** | **v4.9.42R-53R** | 10R | 10R | Incentive + Onboarding + Sunset + Autonomy/Router + PDCA + Ethics + Sustainability + Accessibility |
| **Effect Estimation** | **v4.9.54R** | 10R | 10R | Individual → Org → Time → Person → Context → Uncertainty → Feedback → Second-Order → Network → Discount + Irreversibility |
| **Total (Revised, Canonical)** | **v4.9.R** | **∼1,073** (1,043 baseline + 30R, old 1-63 archived) | **∼795** | 3 packs, 30 Rules, 30 Ops — replaces 63 packs, ∼400 Rules, ∼400 Ops |

**What to keep / discard:**

- **Keep:** All ideas in 1-41 — Verdict, Permission forms, Gates, Evidence uses, Scoring, Accountability, Context, Change Loop — all correct, all important. The *ideas* were right, the *organisation* was wrong (5 vocabularies, 8 separate packs, 4 meanings, 5 scorings).
- **Discard:** ∼200 Rules / ∼200 Ops, 5 Verdict vocabularies, 8 Permission packs as separate, 4 Evidence meanings, 5 Scoring systems (40/18/25, Gain-Loss, BCA as separate), Tech $500 habit (use $200 for Building B), no canonical workflow.
- **Add:** 1 Verdict (5 verdicts), 1 Permission (8 forms, 1 model), 1 Evidence (Fact+Source+Date+Confidence), 1 Scoring (EV + Uncertainty + R + Irreversibility, Forbid Gate), 1 Accountability (Exactly 1, Accountable≠Blame), 1 Gates (Hard Block + Silent Failure), 1 Change Loop (Learn→Simulate→Version→Communicate(Prove)→Train→Deploy→Audit→Transparency→Data), Canonical wf_042 + Limits used everywhere.

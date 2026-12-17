```
# v4.9.R — Consolidated System Specification

**One document. One canonical example. One CLI. Implement from this alone.**

---

## 0. Canonical Example (used in every section)

All examples use the same workflow. Do not invent different numbers elsewhere.

**Workflow `wf_042`:** Fix Leak in 2B, Building B, Renovation Project, P0 Flood.

| Field | Value |
| --- | --- |
| Workflow | `wf_042`, Fix Leak, 2B, Building B |
| Assignee | Jake `p_001`, Tech, Experienced (10 years), Trained |
| Manager | Manager `p_009`, Accountable for `wf_042` |
| Lead | Lead `p_002`, Consulted, Independent Quality Checker |
| Tenant | Tenant in 2B, Elderly, lives alone |
| Owner | Owner of Building B, Informed |
| Vendor | Plumber Co, coordinates via Office, never receives PII |
| Request | Jake wants to approve \$800, work 11h, enter at 23:00, take photo, share Work Order with Vendor |

**Canonical Policy Hierarchy (highest wins):**
Law > Contract > Host > Employer > Team > Location > Project

**Canonical Limits for `wf_042` (after Hierarchy resolution, Most Specific Stricter wins for Limits):**

| Domain | Applicable Policy | Limit for Jake |
| --- | --- | --- |
| Cost Approval | Location \$200 (stricter than Employer \$500, Team \$300) | Jake can approve **\$200**. \$800 needs Manager approval. |
| Overtime | Team 8h (stricter than Employer 10h) | Jake can work **8h**. 11h is a violation. |
| Night Work | Location + Host: No work 22:00–06:00 | Jake cannot work at 23:00, except declared Emergency. |
| SOP | Team: SOP Read for all workflows | Jake must Read SOP before work. |
| Safety | Law: PPE, Never alone on P0 (except Shutoff with Mitigations) | Jake must wear PPE, must work with a second person on P0. |
| PII | Law (GDPR): Never share PII with Vendor | Jake must not share Tenant Phone with Vendor. |
| Template | Employer: Template v2 (v1 retired) | Jake must use Template v2. |
| Quality | Independent Quality Check required | Jake cannot mark his own work Passed. |

**Canonical Base Rates:**

| Condition | P(Quality Fail) | P(Injury) |
| --- | --- | --- |
| Template v1 + Average, Untrained | 25% | 15% |
| Template v2 + Average, Trained | 20% | 10% |
| Template v2 + Experienced + Trained (Jake) | **3%** | **2%** |
| Template v2 + New + Not Trained | 50% | 25% |

Jake is Experienced + Trained. Use **3% / 2%** for Jake, not 20% / 10%.

---

## 1. Data Model

### 1.1 Core entities

```json
{
  "person": {"id": "p_001", "name": "Jake", "role": "role_tech", "experience_years": 10, "policy_training_done": true, "quiz_score": 95, "shadowing_done": true, "mentor_id": "p_002", "accessibility_needs": [], "language": "english", "fatigue": "rested", "incentive": null},
  "workflow": {"id": "wf_042", "type": "fix_leak", "location": "2B", "building": "B", "project": "renovation", "priority": "P0", "assignee_id": "p_001", "accountable_id": "p_009", "status": "pending", "template_version": "v2", "sop_read": false, "consent_entry": false, "consent_photo": false, "quality_check_independent": false},
  "policy": {"id": "pol_cost_location_B", "domain": "cost", "scope": "location_B", "limit": 200, "enforcement": "soft_block", "version": "v2", "effective_from": "2026-12-01", "author_id": "admin_001"},
  "permission": {"id": "perm_001", "type": "approval", "granter_id": "p_009", "receiver_id": "p_001", "workflow_id": "wf_042", "what": "approve_800", "scope": "wf_042_only", "limits": {"max_cost": 800}, "expires_at": "2026-12-17T00:00:00Z", "reason": "Emergency, Flood P0, Manager OOO backup", "status": "active"},
  "audit_log": {"id": "audit_001", "workflow_id": "wf_042", "actor_id": "p_001", "action": "approve_800", "verdict": "OUTSIDE", "permission_id": null, "timestamp": "2026-12-16T10:00:00Z", "evidence": {"fact": "Jake attempted approve $800", "source": "system_log", "confidence": "high"}},
  "evidence": {"fact": "Jake used Template v1", "source": "system_log", "timestamp": "2026-12-16T10:10:00Z", "confidence": "high"}
}
```

### 1.2 Permission fields (required)

Every Permission must have: `type`, `granter_id`, `receiver_id`, `workflow_id`, `what`, `scope`, `limits`, `expires_at`, `reason`, `status`. Missing any field = invalid Permission. System must reject it.

### 1.3 Evidence fields (required)

Every Evidence must have: `fact`, `source`, `timestamp`, `confidence` (`high` / `medium` / `low`).
- `high`: System Log + Photo / Sensor agree.
- `medium`: Human Report + System Log agree.
- `low`: Human Memory only, no corroboration. Low-confidence Evidence cannot support Discipline, Approval, or Policy Change alone.

---

## 2. Policy Verdict — One Vocabulary

System returns **exactly one** verdict per action.

| Verdict | Meaning | System Action |
| --- | --- | --- |
| **FORBID** | Law / Safety / Privacy forbids. No Approval, Exception, or Override can allow it, except Admin + Legal + Ethics together, with Log, for Emergency Life-Saving only. | **Hard Block.** No "Proceed Anyway" button. |
| **OUTSIDE** | Policy says No, but Permission could allow it. | **Soft Block + Permission Path.** Show buttons: Get Approval / Request Exception / Third Way / Escalate. Cannot proceed without Permission. |
| **WITHIN_WITH_PERMISSION** | Outside, but valid Permission granted. | **Allow, Log Permission.** After Expiry, verdict returns to OUTSIDE. |
| **WITHIN** | Policy says Yes, no Permission needed. | **Allow, Log.** |
| **NO_POLICY (GAP)** | No Policy covers this. Policy is missing, not Within, not Outside. | **Block + Create Policy Path.** Show: "No Policy for X, Ask Manager, Create Policy, Don't Guess." Person must Ask / Escalate, not Guess. |

### Hierarchy Resolution

1. **Order:** Law > Contract > Host > Employer > Team > Location > Project.
2. **Limits:** Most Specific Stricter wins. Location $200 beats Employer $500.
3. **Forbid:** Any Forbid wins. If any Policy says Forbid, verdict is FORBID even if others say Within.
4. **Emergency:** Emergency Policy replaces Normal Policy **only** if Emergency is declared by Manager / Admin, with Log and Expiry. Person cannot self-declare Emergency to bypass Normal Policy.
5. **Cherry-picking is a Violation.** Person cannot choose the Policy that allows the action and ignore the stricter one. System must show Hierarchy: "Location $200 wins over Org $500, because Location is stricter."

### Examples (wf_042)

| Action | Verdict | Why |
| --- | --- | --- |
| Jake approves \$150 | WITHIN | \$150 ≤ \$200 Location limit |
| Jake approves \$800, no Permission | OUTSIDE | \$800 > \$200, needs Manager Approval |
| Jake approves \$800, Manager approved, 1 day, wf_042 only | WITHIN_WITH_PERMISSION | Valid Permission, not expired |
| Jake shares Tenant Phone with Vendor | FORBID | GDPR Forbid, System Hard Blocks |
| Jake dumps Refrigerant | FORBID | EPA Forbid, System Hard Blocks |
| Jake deletes Audit Log | FORBID | System Blocks, even Admin cannot delete |
| Jake uses New Vendor with no Vendor Policy | NO_POLICY (GAP) | No Policy for New Vendor, Ask Manager, Create Policy |

---

## 3. Permission — One Model, 8 Forms

Permission = **Who grants What to Whom, for Which Workflow, with Scope / Limits / Expiry, with Log.**

| Form | Who Grants | Who Receives | Example (wf_042) |
| --- | --- | --- | --- |
| **Approval** | Manager (Higher Authority) | Jake | Manager approves \$800, 1 day, wf_042 only |
| **Direct** | Manager / Lead / Router | Jake | "Jake, go to 2B, Fix Flood, P0, Template v2, Washers L, SOP Read, PPE, 2 people." Direct without Details is incomplete — Jake can Reject Incomplete Direct. |
| **Delegation** | Manager | Lead / System / Jake | Manager delegates to Lead: Approve \$1,000, 1 day, Building B, P0, when Manager OOO. Revocable, expiring, scoped. Delegation without Scope / Limits / Expiry is invalid. |
| **Consent** | Tenant / Guardian (if Tenant lacks Capacity) / Employee | Jake / Manager / Org | Tenant consents to Entry 10:00, Photo of Leak (Bathroom only), PII Share for Evacuation only (Delete after). Consent is Informed, Specific (Entry ≠ Photo ≠ PII), Revocable, Expiring. Consent from Tenant who lacks Capacity (Dementia) is invalid — Guardian Consent required. |
| **Exception** | Admin (+ Manager for High Risk) | Jake / Workflow | Admin grants Exception: \$800, 1 day, wf_042 only, Reason: Emergency, Flood, Manager OOO. Exception is temporary, not a Policy Change. If ≥3 Exceptions for same Violation in 1 month, Policy must be updated, not Exception again. |
| **Override** | Human (Manager / Jake) | System | Manager Overrides System Block on v1: "Emergency, v2 broken, v1 only Template that works, Log, Reason, Admin reviews in 24h." Override requires Reason + Log, otherwise invalid. Human wins over System **except** L5 Forbid Block (System Blocks Delete Audit, Share PII, Dump Refrigerant — Human cannot Override L5). |
| **Third Way** | Manager + Jake together | Workflow | Neither Violate nor Block, but Alternative that satisfies Policy + Goal: Vendor via Office (no PII Share), Jake + Sarah 8h (not Jake alone 11h), Daytime Entry (not Night), Photo with Consent. Third Way is always preferred over Violate when its EV is higher. |
| **Escalate** | Jake / Manager | Admin / Legal / Ethics / Finance | Escalate must include Options, not just "I can't do it." Format: "No Viable Outcome: Cost \$800, Limit \$200, Manager OOO, Flood P0, 1h Deadline. What Would Make Viable? Increase Limit (Admin) / Delegate to Lead / Exception (Admin) / Third Way (Plumber \$800, Jake does Elevator)?" |

### Permission Rules

1. Permission must have Scope / Limits / Expiry / Log. Missing any = invalid.
2. Permission must be from Higher Authority. Self-Permission is invalid (Jake cannot approve $800 for himself).
3. Permission does not override Forbid.
4. Permission expires. After Expiry, verdict returns to OUTSIDE. System must auto-revoke expired Permission.
5. Permission is revocable. Granter can revoke anytime, with Log and Notify Receiver.

---

## 4. Gates — Hard Blocks + Silent Failure Detection

Workflow cannot proceed to next stage until Gate passes. Gates are System-enforced Hard Blocks, not Soft Warns.

| Gate | Requirement | If Fail |
| --- | --- | --- |
| **Ack Gate** | Person must Ack Direct in 15m | No Ack in 15m → System Escalates to Manager ("Jake did NOT Ack, may be OOO, Reassign?"), Manager reassigns. |
| **SOP Gate** | Person must Read SOP before Work | System Blocks Work until SOP Read = True. |
| **Safety Gate** | PPE, Never alone on P0, Shutoff, Evacuation if needed | System Blocks Work until Safety Check Pass. |
| **Consent Gate** | Entry / Photo / PII Share / Overtime Consent before Work | System Blocks Entry / Photo / PII Share until Consent = True. Exception: declared Emergency Entry without Consent (Log, Minimise, Notify). |
| **Quality Gate** | Independent Quality Check before Workflow closes | System Blocks Close until Independent Check Pass. Person cannot mark own work Passed. |
| **PII Gate** | System Blocks PII Share with Vendor | Hard Block. Show Third Way: "Vendor coordinates via Office, Click to Call Office." |

**Silent Failures:** System must detect absence of action and Alert Manager: "wf_042: No Ack in 15m, No Progress in 30m, No Quality Check in 1h — Workflow may be stuck, check Jake (OOO? Tired? Blocked?)." A workflow that looks OK but is stuck is a Silent Failure.

---

## 5. Evidence — One Standard, Four Uses

**Standard:** Fact + Source + Timestamp + Confidence (High / Medium / Low).

| Use | Question | Standard |
| --- | --- | --- |
| **Testing** | Does System work? | Test Evidence: Input, Expected Output, Actual Output, Pass/Fail. 100% Pass required before Deploy. |
| **Statistical Testing** | Is Difference Real? | Sample Size N ≥ 30, P < 0.05 = Real, 95% Confidence Interval. Example: Template v1 N=100 Fail 25%, v2 N=100 Fail 3%, Difference 22%, P < 0.001, 95% CI 18%–26% → v2 really better, not noise. |
| **Learning** | What did we learn? | Exceptions / Violations / Conflicts / Gaps with Timeline. Example: 10 Exceptions for Cost \$800 in 1 month, all Building B, all Flood P0 → Policy wrong (Location \$200 too low for Flood P0), Policy should be \$800 for Flood P0. |
| **Auditing** | Did Org follow Policy? | Audit Log (Immutable, never deleted), Random Sample (10 Workflows, Random, not cherry-picked), Independent Checker (Auditor from another Team). |

**Rule:** No Decision without Evidence. No Policy Change without Evidence (3+ Exceptions + P < 0.05 + Audit Random Sample). No Discipline without Evidence (Audit Log + Photo / System Log, not Memory only). No Approval without Evidence (Manager approves $800 with Cost Estimate, Template v2, Washers L, SOP Read — not just "Jake said $800").

---

## 6. Scoring — One Model: EV

### 6.1 Gate First, Then EV

1. **If Forbid → Block.** Do not calculate EV. EV is irrelevant for Forbid.
2. **If Emergency declared → Use Emergency Policy Limits** (Tech $2,000, Overtime 14h, SOP 2m, Work 24h). Disaster Policy replaces Emergency (Tech $5,000, Overtime 16h, External Vendors).
3. **Else → Calculate EV.**

### 6.2 EV Taxonomy — Each Dollar Counted Exactly Once

| Category | Counts | Does NOT Count |
| --- | --- | --- |
| **Cash** | Direct Cost, Property Damage, Rework Cash | Fine, Lawsuit, Contract Loss (Legal), Injury (Safety), Time (Time) |
| **Time** | Delay + Rework + Audit + Investigation Hours × \$/hr \| Cash Cost |  |
| **Safety** | Injury, Trauma, Death, Evacuation | Property Damage (Cash), Fine (Legal) |
| **Legal** | Fine, Lawsuit, Contract Loss, License Loss | Property Damage (Cash), Injury (Safety) |
| **Reputation** | Tenant Trust Loss, Owner Trust Loss — **per Person/Org, not per Violation** | Contract Loss (Legal counts Termination; Reputation counts unhappiness short of termination) |
| **Policy** | Violation Count × \$500 (Discipline / Training) | Fine (Legal), Lawsuit (Legal) |
| **Sustainability** | Water Saved/Wasted, Carbon, Waste/Recycling | EPA Fine (Legal) |
| **Opportunity Cost** | EV(Best Alternative) − EV(Chosen) — **for comparison only, never added to Total EV** | — |

**Reputation deduplication:** One Tenant affected by 2 violations (Night Entry + Photo without Consent) does not lose Trust twice.

$$
\text{Tenant Loss} = \$500 \times P(\text{at least one complaint})
$$

$$
P(\text{at least one}) = 1 - (1-0.80)\times(1-0.80) = 0.96
$$

$$
\text{Expected Tenant Loss} = \$500 \times 0.96 = \$480
$$

### 6.3 Two Formulas — Use Consistently

**Formula A — Expected Count / Cost (per-person, per-event):** Injuries, Rework, Tenant Complaints, Violations, Hours.

$$
\text{Expected Cost} = \sum P_i \times \text{Cost}_i
$$

Example: 10 Techs, P(Injury)=10% each → Expected Injuries = 1.0 → Expected Cost = $10,000.

**Formula B — P(At Least One) (Org-level, once-only):** Fine, Lawsuit, Contract Loss, Owner Trust Loss.

$$
P(\text{at least one}) = 1 - \prod (1 - P_i)
$$

$$
\text{Expected Cost} = P(\text{at least one}) \times \text{Cost}
$$

Example: 10 Techs share PII, P(Fine per person)=10% → P(Org fined) = 1 − 0.90^10 = 65% → Expected Fine = $6,500. Not 10 × $1,000.

**Rule:** If the bill arrives once, use B. If per event, use A. Never mix in same line.

### 6.4 Canonical Calculation (wf_042, Jake violates 5 policies)

**Inputs:**

| Violation | Cash | Time | Safety | Legal | Reputation |
| --- | --- | --- | --- | --- | --- |
| Cost \$800 | Cost \$800 (P 100%), Damage \$5,000 (P 10%), Rework \$200 (P 20%) | Delay 2h (P 100%), Audit 5h (P 80%) | — | — | — |
| Overtime 11h | — | Rework 2h (P 20%) | Injury \$10,000 (P 10%), Trauma \$5,000 (P 5%) | — | — |
| Night entry 23:00 | — | — | — | — | Tenant \$500, Owner \$2,000 (P Owner complaint 30%) |
| Photo without consent | — | Investigation 10h (P 10%) | — | — | Tenant \$500 (same Tenant — dedup) |
| PII Share | — | — | — | Fine \$10,000 (P 10%), Lawsuit \$50,000 (P 2%), Contract \$100,000 (P 5%) | — |

**Violate EV:**

| Category | Math | EV |
| --- | --- | --- |
| Cash | \$800 + 0.10×\$5,000 + 0.20×\$200 | **-\$1,340** |
| Time | (2 + 0.20×2 + 0.80×5 + 0.10×10) = 7.4h × \$100 | **-\$740** |
| Safety | 0.10×\$10,000 + 0.05×\$5,000 | **-\$1,250** |
| Legal | 0.10×\$10,000 + 0.02×\$50,000 + 0.05×\$100,000 | **-\$7,000** |
| Reputation | Tenant \$500×0.96 = \$480, Owner \$2,000×0.30 = \$600 | **-\$1,080** |
| Policy | 5 × \$500 | **-\$2,500** |
| Sustainability | Water +\$14.40 − Carbon \$0.40 − Waste \$1.00 | **+\$13** |
| **Total (Violate)** |  | **-\$13,897** |

**Alternative EV (Approval / Third Way):** Manager approves $800 in 5m, Jake works 8h with Sarah, Daytime entry, Photo with consent, Vendor via Office.

| Category | EV |
| --- | --- |
| Cash \$800, Time 0.1h × \$100 = \$10, Safety / Legal / Policy \$0, Reputation +\$400 (Tenant +\$200, Owner +\$200), Sustainability +\$13 | **-\$397** |

**BCA: Alternative is $13,500 better** (-$397 − -$13,897). Use $13,500 as the canonical BCA.

### 6.5 Scenarios — Calculated, Not Placeholder

| Scenario | P's | EV | P(Scenario) |
| --- | --- | --- | --- |
| **Best** | All bad P's = 0, Manager approves retroactively, no Audit | **-\$800** (Cost only) | ∼10% |
| **Most-Likely** | Manager delays 2h (realised), Rework happens, Tenant complains, Admin warns, **no** Fine / Lawsuit / Injury / Damage | **-\$2,340** (actuals: Cost \$800 + Delay \$200 + Rework \$200 + Tenant \$480 + Policy \$500 + Audit Time \$160) | ∼50% |
| **Worst (≥1 major)** | At least one of Fine / Lawsuit / Injury / Damage / Contract Loss. P(≥1) = 1 − (0.90×0.98×0.90×0.90×0.95) = **32%**. All-bad P ≈ 0.001% — report it, do not use it as "Worst" for decisions. | **-\$25,000 to -\$175,000** (Contract Loss dominates if it hits) | 32% for ≥1 major |

**Decision implication:** 1-in-3 chance of a major bad outcome is why you don't violate, even if Expected EV is "only" -$13,897.

### 6.6 Uncertainty — Never Report Point EV Alone

Report three numbers:

1. **Most-Likely EV:** -$13,897
2. **Range:** Best -$800 to Worst (all-bad) -$175,000
3. **90% Confidence Interval:** **-$2,000 to -$50,000** (5% chance worse than -$50k, 5% chance better than -$2k)

**Sensitivity (Tornado):** ΔEV per +1% P, holding Cost constant.

| Effect | Cost | Sensitivity | Rank |
| --- | --- | --- | --- |
| Contract Loss | \$100,000 | -\$1,000 per +1% | 1 — Focus here |
| Lawsuit | \$50,000 | -\$500 | 2 |
| Fine / Injury | \$10,000 | -\$100 | 3 (tie) |
| Damage | \$5,000 | -\$50 | 4 |
| Rework | \$200 | -\$2 | 5 — Ignore |

Spend effort on top of Tornado. Getting Owner approval (P(Contract Loss) 5% → 1%, saves $4,000) is worth 200× more than reducing P(Rework) 20% → 10% (saves $20).

**Break-Even:** Solve EV(Violate) = EV(Alternative) for P(Contract Loss), holding others at base.
EV(Violate) excluding Contract Loss = -$13,897 − (-$5,000) = -$8,897.
-$8,897 + P×(-$100,000) = -$397 → P = **-8.5%**. Negative → Impossible.
**Interpretation:** Even if P(Contract Loss) = 0%, Violate is still $8,500 worse. Violate is never better. You don't need to argue about P(Contract Loss).

### 6.7 Discounting + Irreversibility

**Discounting:** Future Cost in PV terms: PV = Future / (1+r)^t, r = 10%/year.
Fine $10k in 6 months (t=0.5): PV = $9,524. Contract Loss $100k in 1 year: PV = $90,909. Discounting doesn't save Violate, but it matters for "Fix now ($1,100 today) vs Fine in 6 months ($9,524 PV)" — Fix still 8.6× cheaper.

**Irreversibility:** Add Decision Weight 2× to Irreversible effects **in the decision, not in EV math** (EV stays clean).
- Reversible (1×): Rework $200, Delay 2h, Policy Violation $500 — can be fixed.
- Irreversible (2× in decision): PII Leak, Injury, Contract Loss, Death — cannot be un-leaked / un-injured / un-terminated / undone.
Decision-weighted Violate EV: -$13,897 + extra -$7,000 (Legal Irreversible ×1 extra) = **-$20,897** for decision. Alternative stays -$397. Decision-weighted BCA: Alternative **$20,500 better**.

---

## 7. Accountability — One Model

| Role | Meaning | wf_042 |
| --- | --- | --- |
| **Responsible (R)** | Does the work | Jake |
| **Accountable (A)** | Owns outcome. **Exactly 1 Person** per Workflow. Owns Fixing System if Workflow fails. | Manager. If Manager delegates to Lead, Lead becomes Accountable (Delegation transfers Accountability, with Log). |
| **Consulted (C)** | Asked before Decision | Lead (Solder, Template, Washers), Admin (Policy, System), Legal (PII, Privacy, Consent) |
| **Informed (I)** | Told after Decision | Owner, Tenant, Finance |
| **System (S)** | Never Accountable. System is a Tool (L0–L5, §11). Person who delegated to System is Accountable for System's Actions. Person who configured System is Accountable for Configuration. | — |

**Rules:**
1. Exactly 1 Accountable per Workflow. System Blocks Workflow if Accountable is null.
2. **Accountable ≠ Blame.** Accountable owns Fixing System. Blame = Shame / Punish / Fire (for Malicious only). See Good Faith Rule (§8.2).
3. **Whistleblowing:** Good Faith Reporter is Protected (No Retaliation, No Discipline, No Firing). Malicious Reporter (lies for Bonus / to harm) is NOT protected (Discipline). Anonymous Reporting must be allowed (System must not Log Reporter IP/Name for Anonymous Report).
4. **Escalation transfers Accountability (with Log).** When Jake escalates to Manager, Manager becomes Accountable for Decision. Escalation without Log is invalid.

---

## 8. Incentives + Onboarding + Culture

### 8.1 Incentive EV Formula

$$
\text{Incentive EV} = (\Delta P(\text{Good}) \times \text{Value of Good}) - (\text{Bonus} \times P(\text{Bonus Paid}) + \Delta P(\text{Bad}) \times \text{Cost of Bad})
$$

**Worked Examples (Jake, Experienced, Base P(Fail)=3%, 10 Workflows/month):**

| Incentive | Benefit | Bonus Cost | Distortion | Net / Month |
| --- | --- | --- | --- | --- |
| Speed Bonus \$50 for <60m, no conditions | Time \$250 | \$400 (10×\$50×80%) | P(Fail) 3%→15%, Rework \$240 + Damage \$600 | **-\$990** — Do not launch without Conditions |
| Speed Bonus \$50 for <60m, **with** Conditions (Quality Independent Pass + SOP Read + Safety + Policy Compliant) | Time \$250 | \$150 (10×\$50×30%, fewer qualify) | P(Fail) unchanged (Conditions block SOP skip) | **+\$100** — Launch with Conditions |
| Quality Bonus \$100, Independent | Rework \$20 + Damage \$50 = \$70 | \$970 (10×\$100×97%) | Gaming if Checker is Friend: \$200. If Truly Independent: \$20 | **-\$1,100** (Friend) / **-\$920** (Independent) — **Bonus too large.** Jake is already 97% Quality, headroom is 3%. |
| Quality Bonus \$10, Independent (correct size for Jake) | \$70 | \$97 | Gaming \$20 | **-\$47** — Still negative for Jake. Don't pay Quality Bonus to Experienced Jake. Pay \$100 Quality Bonus to **New Person** (50% Fail → 20% Fail, Benefit \$600, Bonus \$100, Net **+\$400**). |
| Safety Bonus \$50 for Reporting Hazard / Near-Miss (Good Faith) | Injury saved: 10×(2%−1%)×\$10,000 = \$1,000 | \$100 (10×20%×\$50) | Malicious Reports: \$100 | **+\$800** — Best Incentive in pack. Injury Cost dwarfs Bonus. |
| Reporting Bonus \$50 for Reporting Violation (Good Faith) | Fine avoided: 0.08×\$10,000 = \$800 | \$50 | Malicious: \$10 | **+\$740 per Report** — Highly positive. |

**Incentive Rules:**
1. Bonus must be Conditional on Policy Compliance + Quality (Independent) + Safety + SOP Read. No Bonus if any fails.
2. Quality must be Independent **and Audited** (Random Audit 10 Workflows, Independent Check). If Audit finds Fake Passed, Bonus revoked (Clawback, automatic — System deducts from next Pay, no Manager decision) + Checker disciplined.
3. Clawback if Rework in 30 days. Automatic.
4. **Bonus must be sized to Headroom.** Headroom <10% (Experienced, 97% Quality) → Bonus small ($10). Headroom >20% (New, 50% Fail) → Bonus can be large ($100). Incentive EV = Benefit × Headroom − Bonus − Distortion.
5. **Reporting Bonus: First Reporter only, deduped.** If 3 people report same Hazard, First gets $50, others get Recognition. Otherwise Org pays $150 for 1 Hazard and people race to report, not to fix.
6. Simulate Incentive before Launch, with Second-Order R check (§14.2). If R ≥ 1, pair with Preventer or don't launch.

### 8.2 Good Faith Rule (unified — replaces three separate versions)

> If Person acted in **Good Faith** (believed action was correct, based on Evidence, Person was Not Trained / Policy was Unclear / System was Wrong), Person is **NOT disciplined**. Org / Manager / System is Accountable for Fixing System (Train, Clarify Policy, Fix System, Hard Block).
>
> If Person acted **Maliciously** (knew Policy, chose to violate, for Bonus / Speed / Convenience), Person **IS** disciplined, **and** System is fixed (Hard Block so Person cannot violate again, even if Person wants to).

### 8.3 Onboarding

| Step | Pass Criteria | If Fail |
| --- | --- | --- |
| Policy Training (Role-specific, not all Policies) | Read Policies for Role (Intern: Cost \$100, Location B, Safety, SOP, PII, Quality, Consent, Whistleblowing) + Sign "I read" | Cannot start Workflows until Training done (System Blocks) |
| Quiz | **80%+** | Retake with **different** questions (not same memorised). After 3 fails: Manager + Mentor meet Person 1:1 — "What don't you understand? Do you need Help? Is Training unclear? Is Language / Accessibility a barrier?" Diagnose, don't just Retake forever. |
| Shadowing | 1 week, 3 Supervised Workflows, Quality Passed (Independent) | Cannot work alone until Shadowing done. After 3 Supervised Failures: Extend Shadowing 1 more week, or Reassign to different Role (e.g. not good at Solder, good at Inspection → Reassign to Inspection). Don't force Person into Role Person fails at. |
| Mentor | Mentor assigned Day 1, meets weekly | Cannot start Workflows without Mentor (System Blocks). If no Mentor available, Manager is Mentor until one is available. |
| Gradual Authority | Intern: \$100, P2 only, Building B only, No P0 alone, No Delegate, No Override. Promote to Tech when: 10 Workflows Passed + 0 Violations + Quiz 80%+ | System Blocks \$500 approval for Intern, Blocks P0 alone for Intern. |

### 8.4 Culture: "Ask, Don't Guess" — Systematised

- **Ask Button:** In System, Person clicks "I don't know Policy, Help?" → System explains Policy ("Cost Policy for Building B: Tech $200, because Location $200 is stricter than Org $500, Hierarchy: Location > Org"). Asking is logged as Good, not Failure. Manager sees "Jake asked 5 times — Jake is learning, praise Jake", not "Jake is stupid, punish Jake".
- **Culture Survey (monthly, anonymous):** "Do you feel safe Asking? Do you feel safe Reporting Violation?" If <80% say Yes, Fix Culture (Train Manager, Change Incentive, Protect Reporter). Culture is measured, not assumed.
- **Manager Accountability for Culture:** If Culture Survey says "No" for Manager's Team, Manager is Accountable. Manager's Bonus is conditional on Culture Survey ≥80%.

---

## 9. Sunset / Retirement

| Stage | Who Decides | If Stage Fails |
| --- | --- | --- |
| **Deprecate** | Admin + Lead | If Replacement not ready (not tested, Training not ready), **Do NOT Deprecate**. Deprecate only when Replacement is ready. |
| **Migrate** | Manager + Admin | If Workflow cannot migrate (v2 incompatible, Migrating causes Rework): **Grandfather** (finish with v1, by Grandfather Expiry). If most Workflows cannot migrate, v2 is bad — Don't Retire v1, Fix v2, Re-test. |
| **Retire** | Admin + Legal | If Legal Hold, **Do NOT Retire, Archive (Read-only)**. Retire = Cannot be used. Archive = Cannot be used for new, can be viewed for Audit/Legal. |
| **Grandfather** | Admin (with Expiry, Log) | If Grandfather Expires and Workflow still not done: Migrate to v2 or Cancel. Don't extend forever (Extension = Exception, Admin + Manager approval, 1× only, 2 weeks, Log). |
| **Archive** | Admin (keep 1y for Audit, then Delete if no Legal Hold) | If Audit needs it after 1y, Do NOT Delete, Keep until Audit / Legal Hold clears. |

**Sunset + Incentive:** When Template v1 is Deprecated, **remove Incentive for v1, add Incentive for v2**. If Speed Bonus rewards v1 (v1 is faster), People will keep using v1 to get Bonus, even though v1 is Deprecated. Sunset fails without Incentive swap.

---

## 10. Continuous Improvement (PDCA) + Postmortem + Resilience + Scaling — One Loop

```
PDCA Loop (Monthly):
  P — Plan: What is Problem? (Audit: Violations, Exceptions, Conflicts, Gaps)
           What is Root Cause? (5 Whys: Timeline → 5 Whys → System Root Cause, not Person)
           What is Goal? (Quality Fail <5%, Cost Overrun <5%, Safety 0, PII 0, EV ↑)
           What is Plan? (Fix Policy + Train + Incentive + Hard Block + Easy Alternative + Retain + Break Cycle)
           What is R? (Estimate R, §14. If R ≥ 1, pair with Preventer, don't do Fix as-is)
           What is SPOF? (Resilience: Check SPOF for Critical Workflows, Build Redundancy, Test Backup, Degraded Mode)
           What is Scale? (Scaling: What Stage? Delegate Authority? Simplify Policies to 3? Ack Required? Modular System?)
  D — Do: Pilot 1 Team / 1 Building / 2 weeks (not Rollout to all at once)
       Measure: Quality Fail, Cost Overrun, Safety, PII, EV, Violations, Exceptions, Overrides, Satisfaction, Quit Rate, Bypass Rate, Gaming Rate, R
  C — Check: Did Metrics improve? (Before vs After, Statistical Test P<0.05)
         Did Second-Order happen? (Jake quit? People bypassed? Quality Check gamed? Trained People left?)
         Did R < 1? (Violations Week 2 / Week 1 − 1 < 1? If R ≥ 1, Fix backfires, don't Rollout)
         Did SPOF get fixed? (Backup tested? Drill passed?)
         If Workflow failed: Postmortem (Timeline Facts, not Judgments → 5 Whys → What Went Well / Wrong → Action Items = System Fixes, Owner + Deadline → Follow-Up 30d)
  A — Act: If Improved + R < 1 + No Second-Order: Standardize (Retire Old, Update Policy/Training/System, Communicate)
         If Not Improved OR R ≥ 1 OR Second-Order: Adjust (Fix Root Cause, Fix Second-Order, Plan again, Next Loop)
         Celebrate Improvement (Team Bonus, Recognition — Improvement is Team effort)
```

**Postmortem is part of PDCA Check** (for failures), not separate. **Resilience is part of PDCA Plan** (SPOF Check). **Scaling is part of PDCA Plan** (Stage Check).

### Postmortem Rules

1. Blame the System, not the Person. Fix System, not Person.
2. Accountability ≠ Blame. Accountable owns Fixing System. Blame = Shame / Punish / Fire (Malicious only).
3. Action Items must Fix System, not "Be Careful". "Jake, be more careful" is rejected. "System Blocks Template v1 (Hard Block)" is accepted. Each Action Item has Owner (1 Person, Accountable) + Deadline + Done?
4. Timeline is Facts, not Judgments. No "Jake was careless" — just "10:10 Jake used Template v1".
5. 5 Whys — Do not stop at 1 Why ("Jake used wrong Washers"). Get to System Root Cause (System allowed v1, System ordered M, Manager didn't communicate v2, Training didn't cover v2).
6. Follow-Up in 30 days: Did Action Items get done? Did Metrics improve? Postmortem without Follow-Up is Theater.
7. Postmortem for Success too, not just Failure — Learn from Success.

### Resilience / Redundancy

No Single Point of Failure (SPOF) for Critical Workflows (P0, Safety, Flood, Elevator).

| SPOF | Redundancy (Backup) | Cost of Redundancy | Cost of No Redundancy |
| --- | --- | --- | --- |
| Jake only Solder L4 in Building B | Train Sarah to L4 (\$1,000), Cross-Train Lead (L5), Hire Backup, Document SOP | \$1,000 Training | Flood spreads, Damage \$5,000 |
| System down | Paper Backup (Printed SOP, Policy, Paper Work Order), Phone Backup, Manual Log (Paper, then System when recovers) | \$10 Paper | Org paralysed, Damage \$5,000 |
| Vendor unavailable | 2nd Vendor (Retainer \$2,000/year), Train Jake for Plumber | \$2,000/year | Damage \$5,000 |
| Washers out of stock | Safety Stock 10, 2nd Supplier, Substitute (Washers M + Adapter, Manager approval) | \$500 Safety Stock | Workflow blocked, Damage \$5,000 |
| Manager only Approver \$1,000 | Delegate Authority to Lead (\$1,000, 1 day, when Manager OOO), Admin Backup Approver | \$0 | Workflow blocked waiting for approval, Damage \$5,000 |

**Rules:** Redundancy must be Tested (Drill Monthly: "Jake OOO, Sarah does Solder L4 with Supervision, does Sarah succeed?"). Redundancy must be Cost-Effective (BCA: Training $1,000 < Damage $5,000 × P(Jake OOO for P0) 20% = $1,000, break-even, Safety > Cost). Degraded Mode: System Down → Manual, Paper, Phone, Workflow 90m (not 45m), but Org still works, NOT paralysed.

### Scaling

| Stage | People | Buildings | Workflows/week | Manager Approval | Policy | System | Communication |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1: Startup | 5 | 1 | 10 | Manager approves all (\$500+) | 1 Policy | Spreadsheet / Paper | Face-to-Face |
| 2: Growth | 20 | 3 | 40 | Manager delegates to Lead (\$1,000, Building B), Manager approves \$1,000+ / Safety / PII | 3 Policies (Org, Location, Project) | v4.9.R System | System + Phone |
| 3: Scale | 50 | 10 | 100 | Manager approves only \$5,000+ / Safety / PII / Emergency, Lead \$1,000, Tech \$500, System auto-approves <\$100 (L4) | 3 Policies (Simplified) + System handles Complexity | Modular, Tested, Documented, Simulated | System + Ack Required + Silent Failure Detection |
| 4: Enterprise | 200 | 50 | 500 | Manager approves only \$20,000+ / Legal / Disaster, Lead \$5,000, Tech \$1,000, System auto-approves <\$500 (L4, with Delegation, Audit) | 3 Policies + System handles Complexity + AI Suggests Policy Updates | System + Multi-Agent + Autonomy L4–L5 | System + Multi-Agent Coordination + Shared State |

**What breaks at Scale (and fix):** Manager Bottleneck → Delegate Authority. Policy Complexity → Simplify to 3 Policies, System handles Hierarchy/Conflict. Communication Breakdown → Ack Required + Escalate if No Ack + Silent Failure Detection. System Fragility → Modular, Tested, Documented, Simulated. Culture Breakdown → Systematise Culture (Ask Button, Reporting Bonus, Onboarding, Culture Survey).

---

## 11. Autonomy + Multi-Agent

### Autonomy Levels (L0–L5)

| Level | Name | System Does | Human Does | Example |
| --- | --- | --- | --- | --- |
| **L0** | Human Only | Nothing. System is Tool. | Decides, acts, accountable. | Order (Safety Order), Approve. System cannot Order / Approve. |
| **L1** | System Assists | Notifies, logs, reminds. Does NOT recommend, does NOT decide. | Decides, acts. | Notify: "Washers arrived." |
| **L2** | System Recommends | Recommends: "Recommend Jake (85%) vs Sarah (60%)." Does NOT act. | Decides (Accept / Reject), acts. | Recommend Jake for Fix Leak. Manager accepts, Manager accountable. |
| **L3** | System Acts With Human Approval | Proposes Action, waits for approval, then acts. | Approves / rejects, System acts after approval. | Auto-order >\$100: System proposes, Manager approves, System orders. |
| **L4** | System Acts Alone, Human Can Override | Acts alone, Human informed after, Human can Override / Cancel within Time Window (e.g. 1h). | Monitors, can Override / Cancel. | Auto-order <\$100, Direct via Router, Trigger Playbook (Delegated). |
| **L5** | System Acts Alone, Human Cannot Override | Acts alone, Human informed after, Human cannot Override (or Override too late, irreversible). | Monitors, cannot Override, can Review + Fix + Learn. | Delete PII after 1y (System must Delete per Policy, Human cannot Override except Legal Hold). Block Delete Audit / Share PII (System Blocks Human, Guardrail). |

**Principles:**
1. Higher Stakes → Lower Autonomy. Low Stakes (Notify, Auto-order $50) → L4. High Stakes (Approve $1,000, Order Safety, Share PII) → L0 / L3 / L5 (Block).
2. Irreversible → Lower Autonomy (or L5 with Admin + Legal). Reversible (Auto-order, Direct) → L4. Irreversible (Delete PII, Share PII) → L0 (Forbid) or L5 (System must Delete per Policy).
3. Autonomy must be Explicit, Delegated, Expiring. System at L4 must have Delegation from Manager (Explicit, Scope, Limits, Expiry). Without Delegation → System drops to L2 (Recommend) or L1 (Notify).
4. Human can Override System at L1–L4, except L5 Forbid Block.
5. Autonomy must be Audited. Did System act at correct Level? Did System at L4 exceed Delegation?

### Multi-Agent Coordination

**Rule:** When 2+ Agents (System A, System B, Human Manager, Vendor System) Direct same Person to different Tasks, **Router is the only Agent that can Direct at L4.** Systems Recommend (L2) to Router, Router does BCA, Router Directs (L4). Human Manager can Override Router (Accountable for Override).

**Example:** System A: "Jake to 2B Flood." System B: "Jake to 1B Elevator." Manager: "Jake to 2B Flood." Vendor System: "Plumber ordered for 2B."
- Systems Recommend to Router, Router checks Shared State (Plumber ordered for Flood, Jake not needed for Flood), Router does BCA: Jake to Elevator + Plumber to Flood = $3,905 (Best) vs Jake to Flood + Elevator delayed = $1,305.
- Router Directs: Jake → 1B Elevator, Plumber → 2B Flood, Sarah → Evacuation.
- Manager's Direct to Flood was based on stale info (Manager didn't know Plumber ordered) — BCA + New Info wins, Manager should update Direct. Manager can Override Router if Manager has New Info Router doesn't (e.g. "Plumber delayed 2h").

**Other Multi-Agent Rules:**
- **Shared State:** All Agents share Who is assigned to What, Where, In Progress, Done. Agent must check Shared State before Directing.
- **Single Source of Truth:** Router is Source of Truth for Assignment. Agents must check Router before Directing.
- **Agent Accountability:** Agent that acted without checking Shared State is Accountable for Conflict.

---

## 12. Ethics

**Framework, in order:** Life / Safety > Do No Harm > Autonomy (unless Harm to Others) > Fairness > Honesty > Beneficence

| Principle | Meaning | Apply |
| --- | --- | --- |
| **Life / Safety** | Highest. If Action saves Life / prevents Injury, Action is Ethical, even if it violates Privacy / Cost / Convenience (except Advance Directive, below). | Flood + Elderly + Unconscious → Enter without Consent, Share Phone for Evacuation, Log, Delete after, Notify Tenant. |
| **Do No Harm** | Do NOT choose Action that causes Harm, even if cheaper / faster. | Patch \$150 causes Harm (2nd Flood, Damage \$10k, Tenant Trauma) → Do NOT choose Patch, Choose Fix \$5,000, Escalate Budget. If Owner refuses to increase Budget, Manager must refuse Harmful Patch, Escalate to Admin + Legal + Ethics, Document, Protected by Whistleblowing. |
| **Autonomy** | Person can Decide for Themselves (refuse Entry, refuse Photo, refuse Overtime, refuse PII Share), unless Decision causes Harm to Others. | Tenant refuses Entry, Leak will harm 1B → Override Refusal (Emergency, Minimise Intrusion, Log). Tenant refuses Photo, Photo is not Safety → Respect Refusal (No Photo). |
| **Fairness / Justice** | Treat People Fairly, Do NOT discriminate, Do NOT favour Owner over Tenant, Rich over Poor, Manager's Friend over Other Tech. | Same Quality for Elderly Low-Income Tenant as Rich Young Tenant (Same Template v2, Same SOP, Same Quality Check). Manager does NOT prioritise Rich Tenant's Leak (P2) over Elderly Tenant's Flood (P0) — P0 wins (Safety), not Rich wins. |
| **Honesty / Transparency** | Be Honest: System explains Decision, Person explains Override, Manager explains Approval, Admin explains Policy Change. Do NOT hide Failure, Do NOT mark Quality Passed when Borderline, Do NOT hide Safety Incident to keep Bonus. | Jake marks Quality Passed when Pressure 58 PSI (Borderline) → Jake must note Borderline, Re-check, Log. Manager approves Patch knowing it will fail in 1 week → Manager must be Honest: "Patch will fail, Damage \$10k, I approve Patch because Owner says No \$5k, but I escalate for Fix \$5k, I do NOT hide Patch Risk." |
| **Beneficence** | Do Good, not just Do No Harm. Help Tenant (Elderly, scared) — comfort, check Food / Water / Medicine / Phone, notify Support. | Jake fixes Leak, then asks: "Are you OK? Do you need anything? Do you have Phone? Do you need Evacuation? Can I call someone for you?" |

### Ethics Conflict Resolution

| Conflict | Resolution |
| --- | --- |
| **Life vs Autonomy (Advance Directive: "Do NOT enter, even if I'm in danger")** | Escalate to Admin + Legal + Ethics. Tenant (if Capacity) decides. Guardian decides if Tenant lacks Capacity. If Tenant has Capacity *now*, is Informed (knows Risk of Death), and has Advance Directive + Refuses → **Autonomy wins, Respect Refusal**, even if Tenant may die. If Tenant lacks Capacity (Unconscious, Dementia) → Guardian decides, not Jake/Manager. No Guardian → Admin + Legal decide, with Log, Review, Postmortem. Jake/Manager cannot override Advance Directive on their own. |
| **Safety vs Privacy** | Safety wins, with Minimise + Log + Delete after + Notify. Enter Bathroom only, Fix Leak, Leave, Photo of Leak only (not belongings), Share Phone for Evacuation only (not Marketing), Delete Phone after, Notify Tenant. If Jake enters Bedroom (not Bathroom) or shares Phone with Marketing or does NOT delete, Jake violates Ethics (Minimise/Log/Delete), even though Entry was Ethical. |
| **Cost vs Safety** | Safety wins (above). |
| **Tenant Autonomy vs Other Tenant Safety** | Other's Safety wins. Override Refusal (Emergency, Minimise, Log, Notify). |

---

## 13. Sustainability + Accessibility

### Sustainability

| Domain | Policy | Comply |
| --- | --- | --- |
| **Refrigerant** | Never dump (Forbid, EPA, Fine \$10k, GWP 1000× CO2). Must Recover. | Use Recovery Machine, Log Recovered (kg), Train Techs (EPA Certification). System **Hard Blocks** Dump. |
| **Lead / Hazardous Waste** | Lead Pipes, Batteries, Chemicals → Hazardous Waste, NOT Landfill. | Bag, Label "Lead, Hazardous Waste", Call Hazardous Waste Vendor, Log Disposal (kg, Vendor, Date). System **Hard Blocks** Landfill. |
| **Metal / Recycling** | Metal (Washers, Pipes, Screws) → Recycle, NOT Landfill. | Bin "Metal Recycling", Vendor weekly, Log kg, Bonus \$10 for 10kg (if Quality Passed + Policy Compliant). System **Warns** (not Forbid) for Metal to Landfill. |
| **Water** | Minimise Waste: Test with 1L (not 10L), Reuse if possible. Fixing Leak saves Water: Leak 1L/min = 1,440L/day saved. | Test with 1L, Reuse Test Water, Log Water Saved, Report in Workflow Summary. |
| **Energy / Carbon** | Minimise: Combine Workflows in same Trip (Jake does 2B + 1B, same Building, 0 extra miles), Turn off Lights / Tools when leaving. | BCA includes Carbon: Driving 10 miles = 1 gallon = \$3 Gas + 8kg CO2 × \$50/ton = \$0.40 Carbon Cost, Total Driving Cost \$3.40, not \$3. Route Optimisation: Same Area together. |
| **Waste** | Minimise: Order correct amount (Washers L × 2, not × 10), Reuse if possible. Rework = 2× Waste. | Order correct, Reuse, Log Waste (kg, Recycled vs Landfill), Waste Reduction Bonus. |

**Sustainability in BCA:** Sustainability Gain = Water $14.40 + Carbon $0.40 + Waste $1.00 = **$15.80** (Cash, small). Total Sustainability-related Gain = $15.80 (Sustainability) + $200 (Reputation: Owner chooses Sustainable Org) + $1,000 Expected (Legal Avoided: EPA Fine $10k × P 10%) = **$1,215.80 Expected**. EPA Fine is counted in **Legal only**, not Sustainability — never double-count.

### Accessibility

**Check Accessibility before Assigning / Notifying / Entering.** Target Check must include: Can Person access Location? Can Person receive Notice? Does Person need Accommodation?

| Need | Do | Do NOT Do |
| --- | --- | --- |
| **Deaf / Hard of Hearing** | Notify via Text / Email / Visual (Flashing Light, Visual Fire Alarm / Strobe), Sign Language Interpreter if needed, Confirm via Text Reply ("Yes, I got notice") | Notify via Phone only, Knock only, Fire Alarm only |
| **Blind / Low Vision** | Notify via Phone / Audio / Braille, Describe Photo via Audio ("Photo shows Leak in Bathroom, Pipe under Sink, Water on Floor, no Tenant belongings"), Get Consent via Phone (Recorded), Large Print / High Contrast if Low Vision | Notify via Written only, Show Photo without Audio Description (Consent not Informed) |
| **Mobility / Wheelchair** | Check Location Access before Assigning: Mechanical Room Stairs Only → Do NOT assign Wheelchair Person, Assign Jake (can climb Stairs) or Assign Wheelchair Person to Ground Floor (Elevator, Ramp). Evacuation: Safe Room + Fire Department rescue, not Stairs. | Assign Person to Location Person cannot access, Assume Person can evacuate via Stairs |
| **Cognitive / Intellectual (Dementia)** | Notify Guardian / Advocate (Legal Guardian, not just Family), Get Consent from Guardian (not Tenant, if Tenant lacks Capacity), Use Simple Language + Pictures | Assume Tenant understands, Get Consent from Tenant who lacks Capacity (invalid) |
| **Language (Spanish only)** | Notify in Tenant's Language (Spanish Notice, Spanish Phone, Interpreter), Get Consent in Tenant's Language. Use Phone Interpreter Service (Org pays). If Interpreter unavailable (Night, Emergency, 2am): Use Visual / Pictures / Simple Language + Log, Follow-up with Interpreter in morning, Get Formal Consent in morning. Don't delay Emergency Entry because Interpreter unavailable (Safety wins). | Notify in English only, Assume Tenant understands English, Use Child as Interpreter |

**Principles:**
1. Do NOT Assume, Ask: "How do you want to be notified? Can you access Location? What language?"
2. Disability is Sensitive PII — Redact for Learning, Keep for Workflow Safety only, with Consent, Do NOT share, Access Control (Manager + Lead + Safety only).
3. **Retention:** Accessibility Info (Deaf, Wheelchair, Blind) is **kept for Safety (Evacuation) even after 1y**, with Consent, with Audit, with Access Control. PII (Phone, Name) is deleted after 1y. If Tenant revokes Accessibility Consent, Escalate to Admin + Legal (Safety Law may override Consent for Safety, Manager cannot evacuate safely without knowing Tenant is Deaf/Wheelchair).
4. Reasonable Accommodation at no extra Cost to Person (Text $0, Interpreter $100, Ground Floor $0). If Accommodation Cost is Undue Hardship (Ramp $5,000 for Small Org), provide Alternative (Ground Floor Workflows, not Ramp).

---

## 14. Effect Estimation — Team / Org / Time / Person / Context / Uncertainty / Feedback / Second-Order / Network

### 14.1 Team / Org (N People)

**Per-person (Formula A, × N):** Cash, Time, Safety, Tenant Reputation, Policy, Sustainability.
**Org-level (Formula B, P(at least one)):** Legal (Fine, Lawsuit, Contract Loss), Owner Reputation.

**Example:** N = 10 Techs, each violates once, same 5 violations as §6.4.

| Category | Formula | Org EV |
| --- | --- | --- |
| Cash, Time, Safety, Tenant Rep, Policy, Sustainability | N × Individual | Cash -\$13,400, Time -\$7,400, Safety -\$12,500, Tenant Rep -\$4,800, Policy -\$25,000, Sustainability +\$130 |
| Legal | P(at least one) × Cost | Fine 65%×\$10k=\$6,500, Lawsuit 18%×\$50k=\$9,100, Contract 40%×\$100k=\$40,100 → **Legal -\$55,700** |
| Owner Reputation | P(at least one) × Loss | 97%×\$2,000 = **-\$1,940** |
| **Total Org (Violate)** |  | **-\$119,810** |
| **Total Org (Alternative)** | N × -\$397 | **-\$3,970** |
| **BCA** |  | **Alternative \$115,840 better** |

**Contagion:** Contagion is not a multiplier on Total EV. It's a change in P(Violation) for others.
- First Violator disciplined + trained (Blameless): P(Other Violates) stays 10%.
- First Violator NOT disciplined, or rewarded (Speed Bonus for SOP skip): P(Other Violates) rises to ∼30%.
- Model as Effective N = N × (P_violates / P_base). If P rises 10% → 30%, Effective N = 30 violators-equivalent. Recalculate with N=30, don't multiply Total by 1.2.

### 14.2 Over Time (Cumulative, Erosion, Thresholds)

**Erosion:** P increases over time if not corrected.

$$
P_t = P_0 + (\text{erosion rate}) \times t
$$

$$
\text{Expected Violations in T weeks} = \sum_{t=1}^{T} P_t
$$

Example: P₀ = 10%, erosion = +0.8%/week (No Discipline, Soft Warn only), T = 52.
Expected Violations = Σ (0.10 + 0.008t) = **16.2** (not 5.2, not 52).

**Thresholds dominate erosion.** Track Distance-to-Threshold, not just cumulative totals.
- Complaints = 16.2 × 0.80 = 13.0
- Threshold: 10 complaints → P(Contract Loss) jumps 5% → 90%
- Expected Contract Loss jumps $5,000 → $90,000 at threshold. **One more complaint (9→10) costs $85,000 in expectation. One more complaint (1→2) costs ∼$500.**

**Safety Erosion:** P(Injury) = 10% + 0.4%×t (Chronic Fatigue) → Expected Injuries in 52 weeks = **10.7** → Expected Safety Cost = $107,000.

**Cumulative Total (52 weeks, 1 Person, violates every week, No Discipline):**
Overrun $36,400 + Safety $107,000 + Fine $41,000 (P 82%, Repeat Fine $50k) + Contract Loss $90,000 (Threshold reached) + Tenant Rep $6,500 + Policy $8,100 + Time $12,000 = **-$301,000**.
Alternative (Fix in Week 1): 52 × -$397 = **-$20,644**. Alternative is **$280,356 better**. Fix in Week 1, not Week 52.

**Break condition:** If Discipline + Hard Block + Training, erosion rate ≤ 0. P decreases. That's Vicious (erosion > 0) vs Virtuous (erosion < 0) — same model, sign of one parameter.

### 14.3 Policy Gaps (Missing Policy)

Gap Types: New Pattern (New Vendor, No Policy), Edge Case (Deaf, No Accessibility Policy), Interaction (Cost + Safety, No Policy Safety wins), System/AI (No Autonomy/Data Policy, System Uncontrolled), Cross-Org (No Contract, No Cross-Org Policy).

Gap Effect = Guessing (P Wrong × Cost) + System Uncontrolled (P Wrong × Cost) + No Accountability (Gap persists, Erosion) + Legal/Safety/Privacy Risk.

Example: No Policy for AI Training Data, 1 year if not fixed: Legal $175k (Fine $49.5k + Lawsuit $32.5k + Contract $93k, P(Org) → ∼100% if Gap persists 52 weeks) + Reputation $4.8k + Policy $6k + Time $6k = **$191,800**.
Fix Gap Cost: $1,100 (Admin 5h + Legal 2h + Train 2h). Fix EV: **+$190,700**.

**Decision rule:** If Gap Effect (1 year) > 10 × Fix Cost, fix immediately, don't analyse further. $191,800 > $11,000 → Fix now.

### 14.4 Person + Context — Adjust P's, Then Recalculate

Do NOT multiply Total EV by average multiplier. Adjust P's, recalculate §6.4 from scratch.

| Factor | Adjust P's | Recalculated EV |
| --- | --- | --- |
| **New / Not Trained** | P(Fail) 20%→50%, P(Injury) 10%→25%, P(Violation) 10%→40% | ≈ **-\$18,000**. Org Accountable (Good Faith), Person not disciplined. |
| **Experienced** | P(Fail) 20%→3%, P(Injury) 10%→2%, P(Violation) 10%→2% | ≈ **-\$6,000**. If Experienced violates PII knowingly, Malicious, Discipline \$1,000 not \$500 Train. |
| **Chronically Tired (11h × 3 days)** | P(Fail) 20%→40%, P(Injury) 10%→30%, + P(Burnout) 50% × (\$5k Hiring + \$1k Training) = \$3,000 | ≈ **-\$20,000** |
| **Wheelchair + Stairs-Only** | Not a P adjustment — different outcome. P(Workflow Done)=0, P(Injury)=0, P(Damage)=100% (Blocked). | **-\$6,500** (Damage \$5k + Reputation \$1k + Policy \$500 Manager Accountable). Don't force into Violate model. |
| **Emergency Context** | Use Emergency Policy, not Normal. P(Fine) 10%→2%, P(Complaint) 80%→20%, P(Injury) 10%→20%, P(Damage) 10%→30%, Damage \$5k→\$50k. | Following Emergency Policy: ≈ **-\$5,000**. Following Normal Policy during Emergency: ≈ **-\$100,000** (Normal fails during Disaster). Context changes *which Policy applies*, not just P's. |
| **Night + Winter** | P(Injury) 10%→37.5% (×2.5 Night × ×1.5 Winter, multiplicative), P(Fail) 20%→37.5%, P(Complaint) 80%→95%, + Noise Fine \$500 (P 15%) | ≈ **-\$22,000** |
| **Building K (New, Gap)** | P(Fail) 20%→40%, P(Violation) 10%→30% | ≈ **-\$20,000** (Gap \$191k/year if not fixed) |
| **Scarce Resources** | P(Delay) 10%→90%, P(Fail) 20%→40%, P(Damage) 10%→30% | ≈ **-\$22,000** |

### 14.5 Feedback Loops + Second-Order + Network — One Model: R

**R = Reproduction Number.** Same phenomenon at three scales.

- **Feedback Loop:** R = Extra Violations caused by 1 Violation (via Complaint → Cut Training → More Violations).
- **Second-Order:** R = Extra Violations caused by 1 Fix (via Discipline → Quit → New Person → More Violations).
- **Network:** R₀ = Extra Complaints caused by 1 Complaint (via Tenant tells Tenant).

**If R < 1:** Effect dies out. Total = Initial / (1 − R). Example: R=0.5, Initial 1 → Total 2.
**If R ≥ 1:** Effect goes viral / diverges, capped at System Size (10 Tenants, 10 Techs, 40 Violations/week max). Example: R=2, Network 10 → Total 10 (all).

**Second-Order Examples (Net EV = First-Order + Second-Order):**

| Fix | First-Order | Second-Order | Net | Preventer |
| --- | --- | --- | --- | --- |
| Discipline (Blame) | +\$5k (Violations ↓) | -\$10k (Jake quits P 30% → Hire New Not Trained → Violations ↑, R=1.2) | **-\$5k (Backfires)** | Discipline + Train (Blameless, Jake stays, R=0.05) → Net +\$5k |
| Increase Limit (\$500→\$750) | +\$5k (Approve Faster) | -\$5k (Techs spend more, Interpret as Spend More) | **\$0** | Increase Limit + Communicate ("Approve Faster, NOT Spend More") |
| Hard Block alone | +\$5k (Violations ↓, System Blocks) | -\$8k (People bypass, Shadow System, Violations ↑ off-System, Audit doesn't see, R=0.8) | **-\$3k** | Hard Block + Easy Alternative (Suggest v2, Auto-migrate, Third Way 1 click, R=0.1) |
| Quality Bonus (Friend Checker) | +\$5k (Quality ↑) | -\$7k (People game Check, Befriend Lead, Fake Passed) | **-\$2k** | Quality Check Truly Independent (Other Team Lead / System Sensor / Random Audit) |
| Train Only | +\$5k (Violations ↓) | -\$7k (Trained People leave, P Quit 20%, Hiring \$5k + Training \$1k) | **-\$2k** | Train + Retain (Promote, Pay, Culture, Career Path) |

**Decision rule:** Before any Fix, estimate R. If R ≥ 1, **do not do Fix as-is** — pair with Preventer, Pilot 1 Team / 2 weeks, measure R (Violations Week 2 / Week 1 − 1), rollout only if R < 1.

**Feedback Loop Example (Vicious):**
Violate → Complaint → Trust Loss → Cut Training → More Violations → More Complaints → Cut Training More → Contract Loss → Cut More → Bankruptcy.
Loop Gain +0.8: 1 Violation/week (Week 1) → 40/week (Week 10, Cap, Training=0). Break Cycle in Week 1–2: Increase Training (not Cut) + Fix Policy + Hard Block — Cost $3,500, Benefit $250,000, EV **+$246,500**. Break Early, not Late (Week 10, Org bankrupt, too late). Training is Investment, not Cost — Cutting Training to save $1k causes More Violations, More Fines ($50k), More Injuries ($100k), More Contract Loss ($100k).

**Network Examples:**
- Tenant Network: 1 Complaint (2B), R₀=2.0, Network 10 Tenants → Total 10 Complaints (Viral, ×10), Loss $5,000 (vs Direct $500). Fix in Week 1 (Apologize, Fix, Compensate $500, Prevent Spread).
- Owner Network: 1 Contract Loss (B, $100k), R₀=1.0, Network 10 Owners → Total 10 Contract Losses (Viral, ×10), Loss **$1,000,000** (vs Direct $100k). Fix Owner Complaint in Week 1, Don't let Owner Network go Viral (Viral = Bankruptcy).
- Employee Network: 1 Violator (Jake, Speed Bonus), R₀=2.0, Network 10 Techs → Total 10 Violators, Org Violations 50 (not 5), Org EV -$119,810 (not -$13,897).
- Positive Network: 1 Happy Tenant, R₀=2.0, Network 10 Tenants → Total 10 Happy Tenants, Reputation Gain $2,000 (not $200), Owner Happy, Owner tells other Owners, New Contracts +$200k (Virtuous).

**Early fix is 2,000× cheaper than late fix.** Cost to fix 1 Tenant complaint: $500. Cost if Owner Network goes viral: $1,000,000. This is R₀ math, not metaphor.

---

## 15. Change Loop — Policy Change, Unified

```
Learn → Simulate → Decide (BCA) → Version → Communicate (Prove) → Train → Deploy → Audit → Transparency → Data
```

| Step | What |
| --- | --- |
| **Learn** | Audit / Exceptions / Violations / Conflicts / Gaps / Whistleblowing / Postmortem → Learn (3+ Exceptions → Policy wrong, 3+ Violations → Policy unclear, Gap → No Policy) |
| **Simulate** | Before Changing Policy, Simulate: What happens if Cost \$200 → \$800? EV? Conflicts? R? Second-Order? Network? (§6, §14) |
| **Decide** | BCA: EV(Change) vs EV(No Change), Choose Higher EV, Check Forbid, Check R < 1, Check Irreversibility |
| **Version** | Policy v1 → v2, Version Number, Date, Author, Reason, Evidence, Simulate Results, Rollback Plan (If v2 fails, Rollback to v1 in 1 day) |
| **Communicate** | Notify all affected (Jake, Sarah, Manager, Lead, Admin, Owner, Tenant, Vendor). How? System + Email + Meeting + Training. When? 1 week before Effective Date, not Day Of. What? What changed, Why, Evidence, What to do differently, Ask Button. **Prove Communication:** System Log + Quiz + Sign ("I read Policy"), not just "Manager sent Email". If Org did NOT Communicate, Person NOT accountable for violating New Policy (Good Faith). |
| **Train** | Train People on New Policy (Training + Quiz 80% + Shadowing if needed + Mentor, Gradual Authority) |
| **Deploy** | Deploy Policy (System: Update Rules, Test 100% Pass, Deploy, Monitor) |
| **Audit** | Audit after 1 month: Did Policy Change work? Did Metrics improve? Did Violations decrease? Did Second-Order happen? Did R < 1? |
| **Transparency** | System must Explain Decision: "Why was \$800 Blocked? Because Location \$200 wins over Org \$500, Hierarchy: Location > Org, Evidence: Location Policy \$200, Org Policy \$500." Person can Ask "Why?" (Ask Button, System Explains, Person trusts System, Person does NOT bypass System). |
| **Data** | PII: Redact for Learning, Delete after 1y. Accessibility Info: Keep for Safety (Evacuation) even after 1y, with Consent, Access Control. Audit Log: Never Delete, even Admin cannot Delete. Evidence: Keep for Audit, 1y or 7y for Host Audit Log. |

---

## 16. Rules (30 Total — Canonical)

### Core (10)

```json
[
  {"id": "rule_core_verdict", "when": {"policy.hierarchy": true}, "then": "One Verdict: FORBID / OUTSIDE / WITHIN_WITH_PERMISSION / WITHIN / NO_POLICY (GAP). Hierarchy: Law > Contract > Host > Employer > Team > Location > Project. Limits: Most Specific Stricter wins (Location $200 > Org $500). Forbid: Any Forbid wins. Emergency: Emergency Policy replaces Normal if Declared (Manager/Admin, Log, Expiry)."},
  {"id": "rule_core_permission", "when": {"verdict": "OUTSIDE"}, "then": "OUTSIDE → Permission Path: Approval / Direct / Delegation / Consent / Exception / Override / Third Way / Escalate (8 forms, 1 model: Who grants What to Whom, Scope/Limits/Expiry/Log, Higher Authority, Not override Forbid, Expires, Revocable). Permission granted → WITHIN_WITH_PERMISSION. No Permission → Block."},
  {"id": "rule_core_gates", "when": {"workflow.gate": "fail"}, "then": "Gates: Ack 15m, SOP Read, Safety Check, Consent, Quality Independent, PII Block — Hard Block if Gate fails. Silent Failure: No Ack / No Progress / No Quality → Alert Manager."},
  {"id": "rule_core_evidence", "when": {"decision.evidence": null}, "then": "No Decision without Evidence (Fact + Source + Date + Confidence). No Policy Change without Evidence (3+ Exceptions + P<0.05 + Audit Random Sample). No Discipline without Evidence (Audit Log + Photo / System Log, not Memory only)."},
  {"id": "rule_core_scoring", "when": {"decision.forbid": false}, "then": "Scoring: If Forbid → Block (Gate, not Score). Else EV (Cash+Time+Safety+Legal+Reputation+Policy+Sustainability, No Double-Count, Formula A/B) + Uncertainty (Range + 90% CI + Tornado + Break-Even) + R (<1 required) + Irreversibility (2× in decision). Choose Higher EV (BCA)."},
  {"id": "rule_core_accountability", "when": {"workflow.accountable": null}, "then": "Exactly 1 Accountable per Workflow (System Blocks if null). Accountable ≠ Blame. Good Faith → Train + Fix System, Malicious → Discipline + Fix System. Whistleblowing: Good Faith Protected, Malicious Disciplined."},
  {"id": "rule_core_communicate_prove", "when": {"policy.change.communicated": false}, "then": "If Org did NOT Communicate Policy Change (Prove: System Log + Quiz + Sign, not just Email Sent), Person NOT accountable for violating New Policy (Good Faith), Org accountable, Train + Communicate, Don't Discipline."},
  {"id": "rule_core_cherry_pick", "when": {"person.cherry_pick": true}, "then": "Cherry-Pick (Choose Org $500 to allow $800, Ignore Location $200) is Violation. System must Show Hierarchy (Location $200 wins, Why), not just Block. Good Faith Cherry-Pick (Not Trained, didn't know Hierarchy) → Train, Don't Discipline."},
  {"id": "rule_core_change_loop", "when": {"policy.change": true}, "then": "Policy Change Loop: Learn → Simulate → Decide (BCA) → Version → Communicate (Prove) → Train → Deploy (Test 100% Pass) → Audit (1 month) → Transparency (Explain Why) → Data (PII Delete 1y, Audit Never Delete, Accessibility Keep for Safety)."},
  {"id": "rule_core_health_low", "when": {"core.health": "< 70"}, "then": "Create Flag P1"}
]
```

### Human-System (10)

```json
[
  {"id": "rule_hs_hierarchy", "when": {"policy.hierarchy": true}, "then": "For wf_042: Cost $200 (Location), Overtime 8h (Team), Night No, Template v2. Use these, not $500 / 10h / Average."},
  {"id": "rule_hs_base_rates", "when": {"person.experienced_trained": true}, "then": "Experienced + Trained: P(Fail) 3%, P(Injury) 2%, not Average 20%/10%. New + Not Trained: P(Fail) 50%, P(Injury) 25%. Adjust P's, recalculate EV."},
  {"id": "rule_hs_incentive_headroom", "when": {"incentive.headroom": "< 0.1"}, "then": "Headroom <10% (Experienced, 97% Quality) → Bonus small ($10, not $100). Headroom >20% (New, 50% Fail) → Bonus can be large ($100). Incentive EV = Benefit × Headroom − Bonus − Distortion."},
  {"id": "rule_hs_good_faith", "when": {"person.good_faith": true}, "then": "Good Faith (Not Trained / Policy Unclear / System Wrong): NOT disciplined, Org/Manager/System accountable, Fix System. Malicious (Knew Policy, Chose to Violate): Disciplined + Fix System."},
  {"id": "rule_hs_sunset_ready", "when": {"sunset.replacement_ready": false}, "then": "Do NOT Deprecate v1 if v2 not ready (not tested, Training not ready). Sunset must Remove Incentive for Old + Add Incentive for New."},
  {"id": "rule_hs_router_only", "when": {"agent.direct": "!= null"}, "then": "Direct/Trigger via Router only (L4). Systems Recommend (L2) to Router, Router does BCA, Router Directs. Human Manager can Override Router (Accountable)."},
  {"id": "rule_hs_pdca", "when": {"pdca.loop": true}, "then": "PDCA = Plan (Audit + 5 Whys + R + SPOF + Scale) → Do (Pilot 1 Team / 2 weeks) → Check (Metrics + Postmortem if Fail + Second-Order + R<1?) → Act (Standardize if Improved + R<1, Adjust if Not). Postmortem is Check for Failure, Resilience is Plan (SPOF), Scaling is Plan (Stage)."},
  {"id": "rule_hs_ethics_conflict", "when": {"ethics.conflict": true}, "then": "Ethics Conflict: Advance Directive + Capacity + Informed Refusal → Autonomy wins, Escalate to Admin+Legal+Ethics, Tenant/Guardian decides. Cost vs Safety → Safety wins, Manager must refuse Harmful Patch, Escalate, Document, Protected by Whistleblowing."},
  {"id": "rule_hs_sustainability_no_double", "when": {"sustainability.epa_fine": "!= null"}, "then": "EPA Fine in Legal only, not Sustainability. Sustainability = Water + Carbon + Waste. Refrigerant/Lead: Hard Block (Forbid), not Warn. Metal: Warn (Recycle)."},
  {"id": "rule_hs_accessibility_retention", "when": {"accessibility.info": "!= null"}, "then": "Accessibility Info (Deaf/Wheelchair/Blind): Sensitive PII, Redact for Learning, Keep for Safety (Evacuation) even after 1y, with Consent, Access Control (Manager+Lead+Safety only). PII (Phone/Name): Delete after 1y. If Tenant revokes Accessibility Consent, Escalate to Admin+Legal."}
]
```

### Effect Estimation (10)

```json
[
  {"id": "rule_eff_no_double_count", "when": {"effect.double_count": true}, "then": "Each $ counted once: Fine in Legal only, Damage in Cash only, Injury in Safety only, Contract Loss in Legal only, Reputation per Person (deduped), not per Violation."},
  {"id": "rule_eff_formula_A_B", "when": {"effect.org_level": true}, "then": "Org-level (Fine/Lawsuit/Contract/Owner): P(at least one) = 1 - (1-P)^N, Expected = P × Cost. Per-person (Injury/Rework/Tenant/Policy): Expected = Σ P × Cost (Formula A). Never mix."},
  {"id": "rule_eff_threshold", "when": {"effect.complaints": ">= 10"}, "then": "Threshold: Complaints >=10 → P(Contract Loss) jumps 5% → 90%. Track Distance-to-Threshold (10 - Complaints), 1 more Complaint (9→10) costs $85k, not $500."},
  {"id": "rule_eff_adjust_P_not_EV", "when": {"effect.adjust_person_context": true}, "then": "Person/Context: Adjust P's, then recalculate EV from scratch. Do NOT multiply Total EV by average multiplier."},
  {"id": "rule_eff_no_point_alone", "when": {"effect.ev_point_only": true}, "then": "Never report Point EV alone. Report Most-Likely + Range + 90% CI + Tornado + Break-Even."},
  {"id": "rule_eff_R_lt_1", "when": {"effect.R": ">= 1"}, "then": "R >= 1: Fix backfires / goes Viral. Pair with Preventer (Blameless+Train, Easy Alternative, Independent Check, Retain), Pilot 1 Team / 2 weeks, measure R, rollout only if R < 1."},
  {"id": "rule_eff_fix_gap_10x", "when": {"gap.effect_1y": "> fix_cost_x10"}, "then": "Gap Effect > 10× Fix Cost → Fix immediately, don't analyse further."},
  {"id": "rule_eff_irreversible_2x", "when": {"effect.irreversible": true}, "then": "Irreversible (PII Leak, Injury, Contract Loss, Death): Decision weight 2× (in decision, not in EV math). Reversible (Rework, Delay): 1×."},
  {"id": "rule_eff_discount", "when": {"effect.future": true}, "then": "Discount future effects: PV = Future / (1+r)^t, r=10%/year. Fine $10k in 6m = $9,524 PV. Fix now ($1,100 today) vs Fine in 6m ($9,524 PV) — Fix still 8.6× cheaper."},
  {"id": "rule_eff_break_even_negative", "when": {"effect.break_even_p": "< 0"}, "then": "Break-Even P Negative (Impossible) → Violate never better than Alternative, even if P(Contract Loss)=0%, because Cash+Time+Safety+Reputation+Policy already make Violate worse."}
]
```

---

## 17. Operations (30 Total)

| # | Operation ID | Name | What It Does |
| --- | --- | --- | --- |
| 1 | `op_core_decide` | Core Decision | Verdict + Permission + Gates + Evidence + Scoring + Accountability + Change Loop |
| 2 | `op_core_verdict` | Policy Verdict | FORBID / OUTSIDE / WITHIN_WITH_PERMISSION / WITHIN / NO_POLICY, Hierarchy |
| 3 | `op_core_permission` | Permission | 8 forms, 1 model: Approval / Direct / Delegation / Consent / Exception / Override / Third Way / Escalate |
| 4 | `op_core_gates` | Gates | Ack / SOP / Safety / Consent / Quality / PII, Hard Block, Silent Failure Detection |
| 5 | `op_core_evidence` | Evidence | Fact + Source + Date + Confidence, Test / Statistical / Learning / Audit |
| 6 | `op_core_scoring` | Scoring | EV + Uncertainty + R + Irreversibility, BCA, Forbid Gate |
| 7 | `op_core_accountability` | Accountability | RACI, Exactly 1 Accountable, Accountable ≠ Blame, Whistleblowing |
| 8 | `op_core_context` | Context | Time / Cost / Location / Cross-Org / Emergency / Disaster, Gates + Deadlines + Expiry |
| 9 | `op_core_change` | Change Loop | Learn → Simulate → Version → Communicate (Prove) → Train → Deploy → Audit → Transparency → Data |
| 10 | `op_core_export` | Export Core Report | Core Report |
| 11 | `op_hs_decide` | Human-System Decision | Hierarchy + Base Rates + Incentive + Onboarding + Sunset + Autonomy + PDCA + Ethics + Sustainability + Accessibility |
| 12 | `op_hs_hierarchy` | Resolve Hierarchy | Canonical Limits for wf_042: Cost \$200, Overtime 8h, Night No, Template v2 |
| 13 | `op_hs_incentive` | Incentive EV | Headroom + Conditions + Independent Check + Clawback + Dedup + R |
| 14 | `op_hs_onboarding` | Onboarding | Training + Quiz 80% (Diagnose after 3 fails) + Shadowing + Mentor + Gradual + Ask Button + Culture Survey |
| 15 | `op_hs_sunset` | Sunset | Deprecate only if Replacement ready, Migrate / Grandfather, Retire / Archive, Remove Old Incentive + Add New |
| 16 | `op_hs_autonomy_router` | Autonomy + Multi-Agent | L0–L5, Direct / Trigger via Router only, Human Override |
| 17 | `op_hs_pdca` | PDCA | Plan + Do Pilot + Check Metrics / Postmortem / Second-Order / R + Act Standardize / Adjust |
| 18 | `op_hs_ethics` | Ethics | Life > Do No Harm > Autonomy > Fairness > Honesty > Beneficence, Conflict Resolution |
| 19 | `op_hs_sustainability_accessibility` | Sustainability + Accessibility | Sustainability (Water + Carbon + Waste, EPA Fine in Legal) + Accessibility (Check, Accommodation, Retention for Safety) |
| 20 | `op_hs_export` | Export Human-System Report | Human-System Report |
| 21 | `op_eff_estimate` | Estimate Effects | Unified: Individual → Org → Time → Person → Context → Uncertainty → Feedback → Second-Order → Network |
| 22 | `op_eff_canonical` | Canonical Example | Jake, 5 Violations, EV -\$13,897 vs Alternative -\$397, BCA \$13,500 |
| 23 | `op_eff_org` | Org Effects | Formula A per-person, Formula B Org-level |
| 24 | `op_eff_time` | Time Effects | Erosion, Thresholds, Cumulative |
| 25 | `op_eff_gap` | Gap Effects | Fix if Gap > 10× Fix Cost |
| 26 | `op_eff_person_context` | Person + Context | Adjust P's, Recalculate |
| 27 | `op_eff_uncertainty` | Uncertainty | Range, 90% CI, Tornado, Break-Even |
| 28 | `op_eff_R` | R | Reproduction Number: Feedback / Second-Order / Network, R < 1 required |
| 29 | `op_eff_discount_irreversible` | Discount + Irreversibility | PV, Decision Weight 2× |
| 30 | `op_eff_export` | Export Effect Report | Effect Report |

---

## 18. Engines (3 Files — Implement These)

### 18.1 `engine/core.py`

```python
def core_decision(db, workflow, person, action, circumstance=None):
    """
    1. Verdict: Resolve Hierarchy (Law > Contract > Host > Employer > Team > Location > Project, Most Specific Stricter for Limits, Any Forbid wins, Emergency replaces Normal if Declared) → FORBID / OUTSIDE / WITHIN_WITH_PERMISSION / WITHIN / NO_POLICY
    2. Permission: If OUTSIDE, check Permission (8 forms, Scope/Limits/Expiry/Log, Higher Authority, Not override Forbid, Expires, Revocable). If granted → WITHIN_WITH_PERMISSION. If not → Block + Show Permission Path.
    3. Gates: Ack 15m, SOP Read, Safety Check, Consent, Quality Independent, PII Block — Hard Block if Gate fails. Silent Failure: No Ack / No Progress / No Quality → Alert Manager.
    4. Evidence: Require Evidence (Fact + Source + Date + Confidence). No Decision without Evidence.
    5. Scoring: If Forbid → Block. Else EV (Cash+Time+Safety+Legal+Reputation+Policy+Sustainability, No Double-Count, Formula A/B) + Uncertainty + R + Irreversibility. Choose Higher EV.
    6. Accountability: Exactly 1 Accountable per Workflow (Block if null). Accountable ≠ Blame. Good Faith → Train + Fix System, Malicious → Discipline + Fix System.
    7. Change Loop: Learn → Simulate → Decide → Version → Communicate (Prove) → Train → Deploy → Audit → Transparency → Data.
    """
    pass
```

### 18.2 `engine/human_system.py`

```python
def human_system_decision(db, workflow, person, context, action, circumstance=None):
    """
    1. Hierarchy: Canonical Limits for wf_042 (Cost $200, Overtime 8h, Night No, Template v2)
    2. Base Rates: P(Fail)/P(Injury) from Person (New/Experienced/Tired/Trained) + Context (Emergency/Night/Winter/Building/Resources), not Average
    3. Incentive: EV = Benefit × Headroom − Bonus − Distortion. Conditions + Independent Check + Clawback + Dedup (First Reporter only) + R check.
    4. Onboarding: Training + Quiz 80% (Diagnose after 3 fails) + Shadowing (3 Supervised) + Mentor + Gradual Authority + Ask Button + Culture Survey
    5. Sunset: Deprecate only if Replacement ready, Migrate/Grandfather, Retire/Archive, Remove Old Incentive + Add New
    6. Autonomy: L0-L5, Direct/Trigger via Router only, Human Override (except L5 Forbid Block)
    7. PDCA: Plan (Audit + 5 Whys + R + SPOF + Scale) → Do (Pilot 1 Team / 2 weeks) → Check (Metrics + Postmortem if Fail + Second-Order + R<1?) → Act (Standardize / Adjust)
    8. Ethics: Life > Do No Harm > Autonomy (unless Harm to Others) > Fairness > Honesty > Beneficence, with Conflict Resolution (Advance Directive → Escalate, Cost vs Safety → Safety wins, Manager must refuse Harmful Patch)
    9. Sustainability: Water + Carbon + Waste (Sustainability, not Legal), EPA Fine in Legal only, Refrigerant/Lead Hard Block, Metal Warn
    10. Accessibility: Check before Assign/Notify/Enter, Accommodation (Deaf→Text, Blind→Phone, Wheelchair→Ground Floor, Dementia→Guardian, Spanish→Spanish), Disability Sensitive PII, Kept for Safety (not deleted after 1y), with Consent, Access Control
    """
    pass
```

### 18.3 `engine/effect.py`

```python
def estimate_effects(violations, n_people=1, weeks=1, person=None, context=None, p_ranges=None, discount_rate=0.10):
    """
    1. Start from canonical §6.4 inputs (violations with P and Cost, No Double-Count, §6.2 taxonomy)
    2. Adjust P's for Person (§14.4) and Context (§14.4) — adjust P's, NOT Total EV
    3. If n_people > 1: Per-person × N (Formula A), Org-level via P(at least one) (Formula B)
    4. If weeks > 1: P_t = P0 + erosion × t, Expected = Σ P_t, Check Thresholds (Complaints >=10 → P Contract Loss jumps)
    5. If p_ranges given: Report Most-Likely + Range + 90% CI + Tornado + Break-Even (not Point alone)
    6. If feedback / second-order / network: Estimate R. If R >= 1, Fix backfires / goes Viral — pair with Preventer, Pilot, measure R.
    7. Discount future: PV = Future / (1+r)^t. Irreversibility Premium 2× in decision (not in EV).
    8. Return: Total EV, BCA vs Alternative, Scenarios (Best / Most-Likely / Worst-at-least-one), Sensitivity, Break-Even, R, Distance-to-Threshold
    """
    pass
```

---

## 19. CLI

```bash
# Core Decision — one call, full answer
python -m engine.cli decide --workflow wf_042 --person p_001 --action "approve_800" --actor p_001
# → Verdict: OUTSIDE (Location $200 wins over Org $500, Hierarchy: Location > Org)
# → Permission Path: Get Manager Approval (5m, Mobile) / Request Exception (Admin, 1 day) / Third Way (Vendor via Office, Plumber $800, Jake does Elevator) / Escalate (No Viable Outcome, What Would Make Viable?)
# → Gates: SOP Read? No → Hard Block Work until SOP Read. Consent? No → Hard Block Entry until Consent.
# → Evidence: Cost Estimate $800? No Evidence → Manager cannot Approve without Evidence, Jake must provide Evidence (Template v2, Washers L, SOP Read, Cost Estimate).
# → Scoring: Violate EV -$13,897 vs Alternative EV -$397, BCA: Alternative $13,500 better, 90% CI -$2k to -$50k, Tornado #1 Contract Loss, Break-Even -8.5% (Violate never better), R <1 required.
# → Accountability: Manager Accountable (1), Jake Responsible, Lead Consulted, Owner/Tenant/Finance Informed. System never Accountable.
# → Decision: Block $800, Get Manager Approval with Evidence, Work 8h with Sarah, Daytime Entry, Photo with Consent, Vendor via Office, Template v2, SOP Read, Quality Independent, EV -$397 (Alternative), not -$13,897 (Violate).

# Effect Estimation — canonical
python -m engine.cli effect --estimate --violations '[{"id":"cost_800","cost":800,"damage":5000,"p_damage":0.10,"rework_cash":200,"p_rework":0.20,"delay_h":2,"audit_h":5,"p_audit":0.80},{"id":"overtime_11h","injury":10000,"p_injury":0.10,"trauma":5000,"p_trauma":0.05},{"id":"night_2300","tenant_trust":500},{"id":"photo_no_consent","tenant_trust":500},{"id":"pii_share","fine":10000,"p_fine":0.10,"lawsuit":50000,"p_lawsuit":0.02,"contract":100000,"p_contract":0.05}]' --dedup-reputation --actor p_001
# → Total EV (Violate): -$13,897 (Cash -$1,340, Time -$740, Safety -$1,250, Legal -$7,000, Reputation -$1,080 [deduped], Policy -$2,500, Sustainability +$13)
# → Alternative EV: -$397, BCA: Alternative $13,500 better
# → 90% CI: -$2,000 to -$50,000, Most Sensitive: Contract Loss (Tornado #1, -$1,000 per +1% P), Break-Even P(Contract) -8.5% (Negative → Violate never better)
# → P(at least one major bad): 32%
# → Distance-to-Threshold: Complaints 0.96 / 10 → 9.04 away (Safe for now, but 10 Tenants × 0.96 = 9.6 → 0.4 away, Danger)

# Org + Time + Person + Context + Uncertainty + R — one call
python -m engine.cli effect --estimate --n 10 --weeks 52 --person '{"is_new":true}' --context '{"is_night":true}' --p-ranges --R --actor p_009
# → Recalculates P's (New: P Fail 50%, Night: P Injury 25%, etc.), then Formula A/B, then Erosion, then Thresholds, then CI/Tornado/Break-Even, then R check — One call, one coherent number.

# Human-System — Incentive, Onboarding, Ethics, Sustainability, Accessibility
python -m engine.cli human-system --decide --workflow wf_042 --person p_001 --action "approve_800" --context '{"is_night":false}' --actor p_001
# → Hierarchy: Cost $200, Jake can approve $200, $800 needs Manager approval — Block $800, Get Manager approval
# → Incentive: Speed Bonus $50 (no Conditions) → EV -$990/month — Don't launch without Conditions. Speed Bonus with Conditions → EV +$100/month — Launch with Conditions.
# → Onboarding: Jake Experienced, Onboarding done, no Block.
# → Sunset: Template v1 Deprecated, v2 Ready, Jake must use v2 (System Hard Blocks v1), Incentive for v1 removed, Incentive for v2 added.
# → Autonomy: Approve $800 → L0 (Human Only, System cannot Approve, Manager approves), Direct → L4 via Router only.
# → Ethics: Approve $800 without Manager → Unethical (Dishonest, Policy Violation, Get Approval, Don't Violate).
# → Sustainability: Fix Leak saves Water 1440L/day ($14.40), Carbon 8kg ($0.40), Metal Recycle $1 → Sustainability +$15.80, EPA Fine $0 (No Refrigerant/Lead Dump, Hard Block).
# → Accessibility: Tenant Elderly, lives alone, no Disability disclosed, Notify via Phone + Text (Ask Tenant: "How do you want to be notified?"), Check Tenant is OK (Beneficence: Food/Water/Medicine/Phone?).
# → Decision: Block $800, Get Manager approval (5m, Mobile), Work 8h with Sarah, Daytime Entry, Photo with Consent, Vendor via Office, Template v2, SOP Read, Quality Independent, EV -$397, not -$13,897.
```

---

## 20. Implementation Checklist (Engineer)

- [ ] **Data Model (§1):** Implement `person`, `workflow`, `policy`, `permission` (8 required fields, reject if missing), `audit_log` (Immutable), `evidence` (Fact + Source + Date + Confidence).
- [ ] **Verdict (§2):** Implement 5 verdicts, Hierarchy (Law > Contract > Host > Employer > Team > Location > Project), Most Specific Stricter for Limits, Any Forbid wins, Emergency replaces Normal only if Declared.
- [ ] **Permission (§3):** Implement 8 forms as one table, with Scope / Limits / Expiry / Log, Higher Authority check, No Override Forbid, Auto-revoke expired, Revocable.
- [ ] **Gates (§4):** Implement 6 Gates as Hard Blocks (Ack 15m, SOP Read, Safety, Consent, Quality Independent, PII). Implement Silent Failure Detection (No Ack / No Progress / No Quality → Alert Manager).
- [ ] **Evidence (§5):** Require Evidence for Decision / Policy Change / Discipline / Approval. Implement Test (100% Pass), Statistical (N ≥ 30, P < 0.05), Learning (3+ Exceptions → Policy Change), Audit (Random Sample, Independent Checker).
- [ ] **Scoring (§6):** Implement EV Taxonomy (No Double-Count), Formula A/B, Canonical Calculation (must reproduce -$13,897 vs -$397, BCA $13,500), Scenarios (Best / Most-Likely / Worst-at-least-one, P 32%), Uncertainty (Range + 90% CI + Tornado + Break-Even), Discounting (r=10%), Irreversibility (2× in decision).
- [ ] **Accountability (§7):** Exactly 1 Accountable per Workflow (Block if null), Accountable ≠ Blame, Good Faith Rule, Whistleblowing Protection, Escalation transfers Accountability with Log.
- [ ] **Incentives (§8.1):** Implement EV Formula, Conditions, Independent Check + Audit, Clawback (automatic), Dedup (First Reporter only), Headroom Sizing, Simulate + R check before Launch.
- [ ] **Onboarding (§8.3):** Training (Block until done), Quiz 80% (Different questions on Retake, Diagnose after 3 fails), Shadowing (3 Supervised, Extend or Reassign after 3 fails), Mentor (Block without Mentor, Manager is Mentor if none), Gradual Authority (System Blocks $500 / P0 alone for Intern), Ask Button, Culture Survey (monthly, <80% → Fix Culture).
- [ ] **Sunset (§9):** Deprecate only if Replacement ready, Migrate / Grandfather (Expiry, 1× Extension max), Retire / Archive (Legal Hold → Archive, not Retire), Remove Old Incentive + Add New.
- [ ] **PDCA (§10):** Plan (Audit + 5 Whys + R + SPOF + Scale) → Do (Pilot 1 Team / 2 weeks) → Check (Metrics + Postmortem if Fail + Second-Order + R<1?) → Act (Standardize / Adjust). Postmortem: Timeline Facts, 5 Whys, Action Items = System Fixes (Owner + Deadline), Follow-Up 30d. Resilience: No SPOF, Drill Monthly, Degraded Mode. Scaling: Stage Check, Delegate, Simplify to 3 Policies, Ack Required, Modular System.
- [ ] **Autonomy (§11):** L0–L5, Direct / Trigger via Router only, Human Override (except L5 Forbid Block), Delegation required for L4, Audit Autonomy.
- [ ] **Ethics (§12):** Framework (Life > Do No Harm > Autonomy > Fairness > Honesty > Beneficence), Conflict Resolution (Advance Directive → Escalate, Cost vs Safety → Safety wins, Manager must refuse Harmful Patch).
- [ ] **Sustainability (§13):** Water + Carbon + Waste (Sustainability), EPA Fine in Legal only, Refrigerant / Lead Hard Block (Forbid), Metal Warn (Recycle).
- [ ] **Accessibility (§13):** Check before Assign / Notify / Enter, Accommodation table, Do NOT Assume Ask, Sensitive PII, Keep for Safety (not deleted after 1y), Access Control.
- [ ] **Effect Estimation (§14):** Org (Formula A/B), Time (Erosion + Thresholds), Gaps (Fix if >10× Fix Cost), Person + Context (Adjust P's, Recalculate), Uncertainty (Range + CI + Tornado + Break-Even), Feedback / Second-Order / Network (R < 1 gate, Pilot, measure R).
- [ ] **Change Loop (§15):** Learn → Simulate → Decide → Version → Communicate (Prove: System Log + Quiz + Sign) → Train → Deploy (Test 100% Pass) → Audit (1 month) → Transparency (Explain Why) → Data (PII Delete 1y, Audit Never Delete, Accessibility Keep for Safety).
- [ ] **Tests:** Canonical Example must reproduce: Verdict OUTSIDE for $800, Violate EV -$13,897, Alternative EV -$397, BCA $13,500, 90% CI -$2k to -$50k, Break-Even -8.5%, P(≥1 major) 32%, Org (N=10) EV -$119,810 vs Alternative -$3,970, Cumulative (52w) -$301,000 vs Alternative -$20,644, Gap (AI Training) $191,800 vs Fix $1,100, Speed Bonus (no Conditions) -$990/month, Speed Bonus (with Conditions) +$100/month, Safety Reporting Bonus +$800/month.

---

**End of v4.9.R — Consolidated Specification.**
`

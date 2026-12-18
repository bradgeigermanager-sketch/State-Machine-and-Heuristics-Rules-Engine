```markdown
# ARCHITECTURE.md
# System: Fact-Checked Decision Engine
# Version: 1.0
# Engines: 20 (9 original + FactCheck + 10 new)
# Layers: 6 (0 Intake & Truth → 5 Memory & Learning)
# Last Updated: 2026-12-17
#
# HOW TO USE THIS FILE:
# - This is the single source of truth for the codebase.
# - If code disagrees with this file, code is wrong.
# - Data only flows DOWN. No engine in a lower layer can change
#   a fact from a higher layer. To change a fact, go back to
#   Layer 0 and create a new version.
# - If a packet is missing a field, the next layer MUST refuse to run.

---

## Table of Contents

1. [Overview](#1-overview)
2. [Architecture Diagram](#2-architecture-diagram)
3. [Layer 0 — Intake & Truth](#3-layer-0--intake--truth)
4. [Layer 1 — Knowledge & Context](#4-layer-1--knowledge--context)
5. [Layer 2 — Analysis](#5-layer-2--analysis)
6. [Layer 3 — Decision](#6-layer-3--decision)
7. [Layer 4 — Challenge & Governance](#7-layer-4--challenge--governance)
8. [Layer 5 — Memory & Learning](#8-layer-5--memory--learning)
9. [Complete Engine Inventory](#9-complete-engine-inventory)
10. [Data Contracts](#10-data-contracts)
11. [Hard Rules](#11-hard-rules)
12. [Failure Modes & Which Layer Catches Them](#12-failure-modes--which-layer-catches-them)
13. [Build Order](#13-build-order)
14. [Glossary](#14-glossary)

---

## 1. Overview
```

INPUT (Claim / Case / Document)
  ↓
LAYER 0 — INTAKE & TRUTH
  ↓
LAYER 1 — KNOWLEDGE & CONTEXT
  ↓
LAYER 2 — ANALYSIS (Legal / Risk / Harm)
  ↓
LAYER 3 — DECISION (Probability / Upside / Liability / Contact / Referral)
  ↓
LAYER 4 — CHALLENGE & GOVERNANCE
  ↓
LAYER 5 — MEMORY & LEARNING
  ↓
OUTPUT (Verdict + Action + Audit Log)

````

### Core Principle

> **Never rate a claim. Rate a *checkable proposition* with *evidence you can reproduce*.**

Professional fact-checkers pick claims by reach and public interest,
collect evidence from primary sources, ask the claimant for its evidence,
and have a second person review the work before publication.
The IFCN Code asks signatories to apply the same standard to every claim
and to show evidence that supports and undermines it.

### Design Principles

1. **Truth first.** FactCheck runs before Risk, Liability, or Probability.
   If the input fact is wrong, all downstream calculations are garbage.
2. **Uncertainty is first-class.** Every estimate carries a range + confidence,
   not just a point value.
3. **Time matters.** Facts expire. Norms change. BaseRates decay.
4. **Adversarial by default.** Every conclusion must survive an attempt
   to break it.
5. **Human in the loop for high stakes.** Automation never auto-refers
   a mandatory case on low-confidence facts.
6. **Immutable audit.** Never overwrite. Always append a correction
   that points to the old decision ID.
7. **Explainable.** If you cannot write the decision in one paragraph
   a human can read, the chain is broken.

---

## 2. Architecture Diagram

```mermaid
flowchart TD
    INPUT[Input: Claim / Case / Document] --> FC[FactCheckEngine]

    FC --> UNC[UncertaintyEngine]
    FC --> TEMP[TemporalEngine]
    FC --> SRC[SourceCredibilityEngine]

    UNC --> KNOW[KnowabilityEngine]
    TEMP --> KNOW
    SRC --> KNOW
    KNOW --> LEGAL[LegalEngine]
    KNOW --> HAZ[HazardEngine]

    LEGAL --> COMP[ComplianceEngine]
    HAZ --> RISK[RiskEngine]
    RISK --> PROB[ProbabilityEngine]
    LEGAL --> PROB

    PROB --> UPS[UpsideEngine]
    PROB --> LIAB[LiabilityEngine]
    LIAB --> CONTACT[ContactEngine]
    LIAB --> REF[ReferralEngine]
    UPS --> CONTACT

    CONTACT --> ADV[AdversarialEngine]
    REF --> ADV
    LIAB --> ADV
    RISK --> ADV

    ADV --> BIAS[BiasEngine]
    ADV --> HIL[HumanInLoopEngine]
    BIAS --> EXPL[ExplainabilityEngine]
    HIL --> EXPL

    EXPL --> AUDIT[AuditEngine]
    AUDIT --> PREC[PrecedentEngine]
    PREC --> SCEN[ScenarioEngine]
    SCEN --> OUTPUT[Output: Verdict + Action + Audit Log]

    PREC -.->|BaseRate + Past Cases| PROB
    TEMP -.->|Expiry Check| FC
    AUDIT -.->|Correction| FC
````

### Feedback Loops (Most Important Part)

- `PrecedentEngine` → `ProbabilityEngine`: Real BaseRate from own history,
  not guesses.
- `AuditEngine` → `FactCheckEngine`: When a correction is published,
  old verdict is superseded.
- `TemporalEngine` → `FactCheckEngine`: When evidence expires,
  forces re-check.

---

## 3. Layer 0 — Intake & Truth

**Question:** What is true? How sure are we? Is it still true?
Can we trust the source?

| # | Engine | File | Input | Output | If It Fails |
| --- | --- | --- | --- | --- | --- |
| 0.1 | **FactCheckEngine** | `factcheck_engine.py` | Raw claim | `FactCheckResult` — Verdict (1-5) + Confidence + Evidence For/Against/Missing | Everything downstream is garbage |
| 0.2 | **UncertaintyEngine** | `uncertainty_engine.py` | FactCheck + any estimate | `Estimate` — Value + Range + Confidence + Why Uncertain | System sounds confident when it shouldn't |
| 0.3 | **TemporalEngine** | `temporal_engine.py` | Every Norm, Evidence, BaseRate | `valid_until` + `decay_rate` + `needs_recheck` flag | Old TRUE becomes new FALSE silently |
| 0.4 | **SourceCredibilityEngine** | `source_credibility_engine.py` | Every source | Credibility score + Adjusted Tier | Corrupt primary source treated as trustworthy |

### 3.1 FactCheckEngine — Operations

Do these 8 operations in order. Do not skip.

**OP-1: PRESERVE**
- Save original URL, screenshot, text, timestamp.
- Hash file: SHA-256.
- Save author, platform, date posted.
- If you don't preserve, you can't prove later the claim existed.

**OP-2: DECOMPOSE**
Split paragraph into atomic propositions. One fact, one sentence.
Only checkable propositions go forward.
- `checkable=False` for: opinions, predictions, value judgments.
- Example: "Company broke law and harmed children" →
  `P1`: Company X did action A on date D
  `P2`: Action A is prohibited by Norm N (→ LegalEngine)
  `P3`: Child Y suffered harm H as a result

**OP-3: SOURCE HUNT**
Search in this order:
1. Primary source directly — law database, court site, register, official stats.
2. Claimant's own evidence — ask: "What is your source?"
3. Independent corroboration — 2nd source, different method.
4. Counter-search — search for the opposite.

**OP-4: MEDIA VERIFICATION (if photo / video)**
1. Reverse image — Is this old / from elsewhere?
2. Metadata — When / where was file created? Note: metadata can be faked.
3. Geolocation — Does location match claim? Landmarks, signage, satellite.
4. Chronolocation — Does time match claim? Shadows, weather, clocks.
5. Consistency — Do all elements agree? Language, plates, uniforms, weather.
6. Other recordings — Same event from other angle?

**OP-5: RATE EVIDENCE**
- If `accessible=False` (paywalled, deleted, private), quote exact passage
  and note you could not independently verify access.

**OP-6: VERDICT + CONFIDENCE**
- Verdict = from evidence balance.
- Confidence = from evidence quality:
    - `HIGH`: 2+ primaries, independent, no contradiction
    - `MEDIUM`: 1 primary + 1 secondary, or 2 secondaries
    - `LOW`: Only secondaries, or 1 primary with gaps

**OP-7: SECOND REVIEWER**
- `reviewed_by != checked_by`
- Check: Did we quote correctly? Did we miss counter-evidence?
  Is verdict justified by evidence we *show*?

**OP-8: PUBLISH WITH TRACE**
- Output must be reproducible. See `FactCheckResult` in Data Contracts.

### 3.2 Verdict Scale

Use ClaimReview 1-5 for interoperability.

| Our Verdict | ClaimReview | Meaning | When To Use |
| --- | --- | --- | --- |
| `TRUE` | 5 | Proposition matches primary evidence | 2+ independent primaries agree |
| `MOSTLY_TRUE` | 4 | Core true, minor detail wrong / missing context | Core holds, date / number slightly off |
| `MIXTURE` | 3 | True + false parts, or true but misleading framing | Half proposition holds |
| `MOSTLY_FALSE` | 2 | Core false, small true fragment | Main claim contradicted, detail true |
| `FALSE` | 1 | Contradicted by primary evidence | 2+ independent primaries contradict |
| `UNVERIFIABLE` | — | No primary evidence available | Only Tier 3 sources, or evidence destroyed / sealed |
| `OUTDATED` | — | Was true, now false | Law changed, data superseded → `InfoStatus=OUTDATED` |

Never use `Pants on Fire`, `Misleading` as verdict alone.
Those are labels, not verdicts. Put them in `notes`.

### 3.3 Source Tiers

| Priority | Example | Weight |
| --- | --- | --- |
| **1. Primary** | Law text, court judgment, official register, raw video, original dataset | 1.0 |
| **2. Secondary** | Reputable news with link to primary, expert analysis citing primary | 0.6 |
| **3. Tertiary** | Social post, blog, AI summary, "people say" | 0.2 |
| **4. Anonymous / Unverifiable** | Screenshot with no source, forwarded message | 0.0 — cannot be used alone |

If only source is Tier 3, verdict = `UNVERIFIABLE`, not `FALSE`.

### 3.4 Triangulation Rule

Triangulation = at least 2 (ideally 3) *independent* sources with
different methods, incentives, or vantage points.

Independent means:
- Different author / outlet
- Different method (e.g. document + eyewitness, not two articles
  quoting same press release)
- Different incentive (e.g. government + NGO, not government + government press release)

Two articles copying same wire = **1 source**, not 2.

### 3.5 Counter-Evidence Rule

Output must always have:
- `evidence_for`
- `evidence_against`
- `evidence_missing`

If `evidence_against` is empty, you didn't look hard enough.

### 3.6 SourceCredibilityEngine — Scoring

Score per *source*, not just per *type*.

| Factor | Score |
| --- | --- |
| Track record: Has source been corrected before? | -2 to +2 |
| Incentive: Does source benefit if claim is true? | -2 to 0 |
| Method: Did they show raw data or just conclusion? | 0 to +2 |
| Independence: Independent from claimant? | 0 to +2 |

A primary source with incentive -2 and no raw data
should be treated as Tier 2.

### 3.7 TemporalEngine — Expiry

| Data Type | Default `valid_until` | `decay_rate` |
| --- | --- | --- |
| Law / Norm | Until amended / repealed — check quarterly | Slow |
| Court judgment | Permanent, unless overturned | Slow |
| Official register (license, company) | 30 days — re-check before acting | Medium |
| Official statistics | Until next release | Medium |
| News report | 7 days for fast-moving events | Fast |
| Social post / Screenshot | 24 hours | Very fast |

**Rule:** `TemporalEngine` must set `needs_recheck=True` when
`now > valid_until`. `FactCheckEngine` must re-run OP-3 before
downstream engines use the fact.

### 3.8 UncertaintyEngine — Estimate Format

Every estimate in the system MUST use this shape:

```python
Estimate:
  value: float              # e.g. 0.7
  range: (float, float)     # e.g. (0.4, 0.9) — MUST include value
  confidence: HIGH | MEDIUM | LOW
  why_uncertain: list[str]  # e.g. ["Only 1 source", "BaseRate from different country"]
```

**Rule:** If `FactCheck = UNVERIFIABLE`, then
`range = (0.0, 1.0)` and `confidence = LOW`.
Layer 3 is FORBIDDEN from collapsing that to a point estimate.

---

## 4. Layer 1 — Knowledge & Context

**Question:** What do we know, what don't we know, and what norms apply?

| # | Engine | File | Input | Output |
| --- | --- | --- | --- | --- |
| 1.1 | **KnowabilityEngine** | `knowability_engine.py` | FactCheckResult + Uncertainty | `Known Known` / `Known Unknown` / `Unknown Known` / `Unknown Unknown` + `Emergent` flag |
| 1.2 | **LegalEngine** | `legal_engine.py` | Norms + Jurisdiction | Which norms apply? `RU` / `EU` / `US` / `GLOBAL` |
| 1.3 | **ComplianceEngine** | `compliance_engine.py` | Norms + Evidence | `AnalysisDepth` + `InfoStatus` |

### Data Flow

```
FactCheckResult + Estimate
  → KnowabilityEngine: "Is this Known Unknown? Blind spot?"
  → LegalEngine: "Which jurisdiction? Which norms?"
  → ComplianceEngine: "Is info COMPLETE / MISSING / AMBIGUOUS / OUTDATED?"
  → If InfoStatus = MISSING → STOP, go back to Layer 0, hunt for evidence
  → If COMPLETE → Pass to Layer 2
```

### KnowabilityEngine — Definitions

| Category | Meaning |
| --- | --- |
| `Known Known` | We know we know. Impact verified. |
| `Known Unknown` | We know we don't know. Concrete question, no answer. |
| `Unknown Known` | We don't know we know. Knowledge exists in org, not yet with us. |
| `Unknown Unknown` | We don't know we don't know. Blind spot. |
| `Emergent` | Result from interaction of parts, not predictable from one part. |

Result types: `DIRECT` / `SECOND_ORDER` / `LONG_TERM` / `SYSTEMIC` / `EMERGENT`

### ComplianceEngine — Fields

- `AnalysisDepth`: `AUTO` / `CHECKLIST` / `DEEP_DIVE` / `EXPERT`
  — More uncertainty = deeper analysis.
- `InfoStatus`: `COMPLETE` / `MISSING` / `AMBIGUOUS` / `OUTDATED`

---

## 5. Layer 2 — Analysis

**Question:** How does harm happen? How bad is it?

| # | Engine | File | Input | Output |
| --- | --- | --- | --- | --- |
| 2.1 | **HazardEngine** | `hazard_engine.py` | Fact + Context | `HazardSource` + `HarmChain` + `Breakpoint` + `Cascade` flag |
| 2.2 | **RiskEngine** | `risk_engine.py` | HarmChain + Norms | `Risk` = Likelihood × Severity, `HarmType`, `Mitigation`, `Reversibility` |

### Data Flow

```
Knowability + Legal Norms
  → HazardEngine builds HarmChain
  → RiskEngine scores each link: Severity 1-5, Likelihood, Reversibility
  → RiskEngine asks: "Where is cheapest Breakpoint?"
  → Passes Risk + HarmChain to Layer 3
```

### HazardEngine

- `HazardSource`: Human, Technology, Data, Process, External, Structure, Information
- `HarmChain`: `Source → Trigger → Path → Vulnerability → Harm`
- `Breakpoint`: `source` / `trigger` / `path` / `vulnerability`
  — Breaking at `Source` is almost always cheapest.
- `Exposure`: `DIRECT` / `INDIRECT` / `ACCUMULATIVE` / `CASCADE`

### RiskEngine

- `Risk` = `Likelihood × Severity`
- `HarmType`: `FINANCIAL` / `PRIVACY` / `SAFETY` / `LEGAL` / `REPUTATIONAL`
- `Severity`: `1-5`
- `Likelihood`: Probability / chance
- `Mitigation`: `reduce` / `eliminate` / `transfer` / `detect`
    - `Eliminate` = remove source
    - `Reduce` = lower likelihood / severity
    - `Transfer` = shift risk
    - `Detect` = find early
- `Reversibility`: `FULLY_REVERSIBLE` / `PARTIALLY` / `IRREVERSIBLE`
    - Example: Personal data leak = IRREVERSIBLE.
    Money withheld = PARTIALLY reversible.

**Key rule:** `HazardEngine` MUST use the *range* from `UncertaintyEngine`,
not the point value. If Likelihood range is `(0.2, 0.9)`, Risk must be
reported as a range, not a single number.

---

## 6. Layer 3 — Decision

**Question:** What should we do? What's expected value?
Who is liable? Who do we contact?

| # | Engine | File | Input | Output |
| --- | --- | --- | --- | --- |
| 3.1 | **ProbabilityEngine** | `probability_engine.py` | Risk + FactCheck + BaseRate | `P` (posterior) + `BaseRate` (prior) + `Expected Loss` |
| 3.2 | **UpsideEngine** | `upside_engine.py` | Probability + Benefits | `Expected Value` — Is upside > loss? |
| 3.3 | **LiabilityEngine** | `liability_engine.py` | Legal Norms + Facts + Causation | `Criminal` / `Civil` / `None` + 6 elements |
| 3.4 | **ContactEngine** | `contact_engine.py` | Liability + Risk | `ContactPlan` — MUST / SHOULD / OPTIONAL / DEFER / DO_NOT |
| 3.5 | **ReferralEngine** | `referral_engine.py` | Liability + Risk + Contact | `Referral` — EMERGENCY / URGENT / SOON / ROUTINE + `Mandatory` flag |

### Data Flow

```
Risk + HarmChain
  → ProbabilityEngine: Updates BaseRate with Evidence (Bayes)
  → UpsideEngine: Calculates Expected Value vs Expected Loss
  → LiabilityEngine: Checks all 6 elements
  → IF Liability = CANNOT_ASSESS (FactCheck = UNVERIFIABLE)
      → STOP, do not proceed to Contact / Referral
  → ContactEngine: Who to contact, in what order?
  → ReferralEngine: Do we need to refer? Is it Mandatory?
  → Passes Decision + Referral to Layer 4
```

### ProbabilityEngine + UpsideEngine

- `BaseRate` = Prior probability before evidence. Frequency before evidence.
- `Bayes Theorem`: `P(A|B) = P(B|A) × P(A) / P(B)`
    - `Prior → Evidence → Posterior`
    - Posterior = (Evidence probability × Prior) / Evidence
- `Expected Value` = `P × Value`
- `Expected Loss` = `P × Impact`
- Decision is NOT "P is large". Decision is "Is upside > loss?"
- `Optimism Bias`: Claim owner rates P(success) higher than reality.
  Evidence `N7-optimism-bias` uses `LR=0.7` — optimism calibration.

**BaseRate source priority:**
1. `PrecedentEngine` — real BaseRate from own history (best)
2. Published statistics / official data
3. Expert estimate with wide range + LOW confidence (worst — must flag)

### LiabilityEngine — 6 Elements (All Required)

| # | Element | Code | Question |
| --- | --- | --- | --- |
| 1 | `Duty` / `Obligation` | `V1` | By law, contract, role, was there duty to victim? No duty = no liability for omission. |
| 2 | `Actus Reus` | `C1-act` | Prohibited act / omission? No prohibited act = no criminal liability, even if harm exists. |
| 3 | `Mens Rea` | `C2-mens` | Mental state: `Intentional` / `Negligent` / `Reckless`? Intentional = knew + wanted result. Negligent = failed required care, even if result not wanted. |
| 4 | `Causation` | `C3-cause` | Did my act bring harm? Direct causal link. Without act, harm would not occur. |
| 5 | `Foreseeability` | `V5` | Was harm foreseeable to reasonable person? Unforeseeable harm usually = no liability. |
| 6 | `Harm` | `H` | Concrete harm exists? See RiskEngine HarmType. |

**Liability types:**
- `Criminal Liability` — State vs person, punishment, requires crime elements.
- `Civil Liability` — Victim vs person, compensation / damages.
- `None` — No element set satisfied.
- `CANNOT_ASSESS` — Facts unverified. MUST NOT assign liability.

### ContactEngine

- `ContactPlan`: `MUST` / `SHOULD` / `OPTIONAL` / `DEFER` / `DO_NOT`
- `ContactRole`:
    - `DECISION_MAKER` — Without them, cannot act.
    - `MEDIATOR` — Neutral mediator in dispute. Direct talk in dispute is dangerous.
    - Others as defined in code.

### ReferralEngine

- `Referral`: `EMERGENCY` / `URGENT` / `SOON` / `ROUTINE`
- `Mandatory`: `True` = must refer, cannot solve alone.
  Example: Emergency services, child protection, compliance for emergency / child cases.
- **Hard rule:** `Mandatory=True` CANNOT fire if
  `FactCheck Confidence = LOW` and `Liability = CANNOT_ASSESS`.
  That path MUST go to `HumanInLoopEngine` first.

---

## 7. Layer 4 — Challenge & Governance

**Question:** Are we fooling ourselves? Should a human take over?
Can someone else understand this?

| # | Engine | File | Input | Output |
| --- | --- | --- | --- | --- |
| 4.1 | **AdversarialEngine** | `adversarial_engine.py` | Full decision + Evidence | 3 strongest counter-arguments + "What breaks this?" + Downgraded confidence if needed |
| 4.2 | **BiasEngine** | `bias_engine.py` | Decision history + Current decision | Bias flags |
| 4.3 | **HumanInLoopEngine** | `human_in_loop_engine.py` | Decision + Risk + Confidence | `AUTO` / `HUMAN_REVIEW` / `STOP` |
| 4.4 | **ExplainabilityEngine** | `explainability_engine.py` | All engines' outputs | 1 paragraph human can read + reasoning chain |

### Data Flow

```
Decision + Referral
  → AdversarialEngine: Tries to break it.
      If it breaks, send back to Layer 0 / 2 for re-check.
  → BiasEngine: Checks if decision matches pattern of past bias.
  → HumanInLoopEngine: Checks hard stop rules.
  → ExplainabilityEngine: Writes human paragraph.
  → Passes to Layer 5.
```

### AdversarialEngine — Operation

1. Take final recommendation.
2. Generate 3 strongest counter-arguments.
3. Try to break evidence chain:
      - "What if Source A is wrong?"
      - "What if Norm N doesn't apply in this jurisdiction?"
      - "What if harm is reversible?"
4. If recommendation survives, keep it.
5. If not, downgrade confidence, send back for re-check.

### BiasEngine — What To Track

- Do we rate claims from Source A as `FALSE` more often than Source B?
- Do we require 2 sources for claims we dislike, but 1 for claims we like?
- Does `ReferralEngine` trigger `Mandatory` more for one jurisdiction?
- If yes, log it. Do not hide it.

### HumanInLoopEngine — Hard Stop Rules

| Trigger | Action |
| --- | --- |
| `Liability = CRIMINAL` + `Confidence = LOW` | STOP. Human review required. Do not auto-refer. |
| `Harm = SAFETY` + `Severity = 5` | STOP. Escalate to human + emergency referral, even if unverified. |
| `FactCheck = UNVERIFIABLE` + `Risk = HIGH` | STOP. Do not publish verdict. Publish "We don't know yet." |
| `Referral = MANDATORY` | STOP. Human must confirm before sending. |

**Rule:** Automating a mandatory referral on low-confidence facts
is how you get defamation lawsuits. Never do it.

### ExplainabilityEngine — Required Output

Must produce one paragraph like:

> "We rate this MOSTLY_TRUE with MEDIUM confidence because Law X
> (primary) says A, and Company Register (primary) shows B, but we
> could not find evidence for C. If C is false, risk drops from
> HIGH to MEDIUM."

**Rule:** If you cannot write that paragraph, your chain is broken
somewhere. Do not ship the decision.

---

## 8. Layer 5 — Memory & Learning

**Question:** What do we remember? What happens if we're wrong?
What did we actually do?

| # | Engine | File | Input | Output |
| --- | --- | --- | --- | --- |
| 5.1 | **AuditEngine** | `audit_engine.py` | Everything | Immutable `DecisionLog` |
| 5.2 | **PrecedentEngine** | `precedent_engine.py` | Audit logs + Past cases | Similar cases + Real BaseRate from history |
| 5.3 | **ScenarioEngine** | `scenario_engine.py` | Decision + Risk | 3 scenarios: Act+Right / Act+Wrong / Don't Act+Wrong |

### Data Flow

```
Human-readable decision
  → AuditEngine: Appends immutable log. NEVER overwrites.
      Corrections point to old ID.
  → PrecedentEngine: Stores case for future.
      Updates BaseRate for ProbabilityEngine.
  → ScenarioEngine: Generates 3 scenarios for decision-maker.
  → Final Output: Verdict + Action + Scenarios + Audit ID
```

### AuditEngine — Rules

- Never overwrite. Always append.
- Correction MUST have `correction_of` = old `decision_id`.
- Log MUST include: input hash, engines run, verdict, reasoning chain,
  timestamp, operator, previous decision ID.
- This is what "promptly correcting errors" means:
  show the correction, don't erase the mistake.

### PrecedentEngine — Rules

- "We checked similar claim about Company Y in 2024. Here's what we found."
- "This Norm has been applied 12 times. 10 times verdict was TRUE."
- "This harm chain (Data Leak → Identity Theft) happened 4 times
  with similar breakpoint."
- Turns system from calculator into institution.
- Makes `BaseRate` real — counted from own history, not guessed.

### ScenarioEngine — 3 Scenarios (Always Generate For HIGH Risk)

1. **We act, and we were right** — upside?
2. **We act, and we were wrong** — cost of false positive?
   Reputation, legal liability, wasted resources?
3. **We don't act, and we were wrong** — cost of false negative?
   Harm to victims, missed deadline?

Most systems only do #1. Expensive mistakes are in #2 and #3.
This is where `UpsideEngine` + `LiabilityEngine` meet.

---

## 9. Complete Engine Inventory

| Layer | Engine | One-Line Job |
| --- | --- | --- |
| 0 | FactCheckEngine | Is this proposition true? |
| 0 | UncertaintyEngine | How sure are we about that number? |
| 0 | TemporalEngine | Is this still true? When does it expire? |
| 0 | SourceCredibilityEngine | Can we trust this source? |
| 1 | KnowabilityEngine | What do we know / not know? |
| 1 | LegalEngine | Which norms / jurisdiction apply? |
| 1 | ComplianceEngine | Do we have enough info to decide? |
| 2 | HazardEngine | How does harm happen? Where to break chain? |
| 2 | RiskEngine | How bad × how likely? |
| 3 | ProbabilityEngine | What is P, updated by evidence? |
| 3 | UpsideEngine | Is upside > loss? |
| 3 | LiabilityEngine | Criminal / Civil / None? All 6 elements? |
| 3 | ContactEngine | Who to contact, in what order? |
| 3 | ReferralEngine | Refer? How urgent? Mandatory? |
| 4 | AdversarialEngine | Try to break our own conclusion |
| 4 | BiasEngine | Are we biased in this decision? |
| 4 | HumanInLoopEngine | Should a human take over? |
| 4 | ExplainabilityEngine | Can a human understand this in 1 paragraph? |
| 5 | AuditEngine | Immutable log of what we did |
| 5 | PrecedentEngine | What did we learn from past cases? |
| 5 | ScenarioEngine | What if we're wrong? |

---

## 10. Data Contracts

Each layer passes a SINGLE object to the next layer.
If a packet is missing a field, next layer MUST refuse to run.

```python
# ============================================================
# Layer 0 → Layer 1
# ============================================================
from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, Literal

@dataclass
class Claim:
    id: str
    raw_text: str
    proposition: str  # One fact, one sentence
    claimant: str
    date_claimed: date
    checkable: bool  # False if opinion / prediction / value judgment
    claim_type: Literal["EXISTENCE", "QUANTITY", "DATE", "IDENTITY",
                        "CAUSATION", "QUOTE", "LEGAL"]

@dataclass
class Evidence:
    url: str
    source_type: Literal["PRIMARY", "SECONDARY", "TERTIARY"]
    independence: float  # 0.0 = same source, 1.0 = fully independent
    date: date
    supports: Literal["FOR", "AGAINST", "NEUTRAL"]
    quote: str  # Exact quote, not paraphrase
    accessible: bool  # Can reader open it?
    credibility_score: Optional[float] = None  # From SourceCredibilityEngine

@dataclass
class Estimate:
    value: float  # e.g. 0.7
    range: tuple[float, float]  # e.g. (0.4, 0.9) — MUST include value
    confidence: Literal["HIGH", "MEDIUM", "LOW"]
    why_uncertain: list[str] = field(default_factory=list)

@dataclass
class FactCheckResult:
    claim: Claim
    verdict: Literal["TRUE", "MOSTLY_TRUE", "MIXTURE",
                     "MOSTLY_FALSE", "FALSE", "UNVERIFIABLE", "OUTDATED"]
    confidence: Literal["HIGH", "MEDIUM", "LOW"]
    evidence_for: list[Evidence]
    evidence_against: list[Evidence]
    evidence_missing: list[str]  # What we could NOT find
    claim_review_rating: Optional[int]  # 1-5, None for UNVERIFIABLE / OUTDATED
    checked_at: datetime
    checked_by: str
    reviewed_by: str  # MUST != checked_by
    correction_of: Optional[str] = None  # Old decision ID if correction
    notes: str = ""

@dataclass
class TruthPacket:
    fact_check: FactCheckResult
    estimate: Estimate
    source_scores: list[Evidence]
    expires_at: datetime
    needs_recheck: bool = False

# ============================================================
# Layer 1 → Layer 2
# ============================================================
@dataclass
class ContextPacket:
    truth: TruthPacket
    knowability: Literal["KNOWN_KNOWN", "KNOWN_UNKNOWN",
                         "UNKNOWN_KNOWN", "UNKNOWN_UNKNOWN"]
    is_emergent: bool
    applicable_norms: list[str]  # Norm IDs from LegalEngine
    jurisdiction: Literal["RU", "EU", "US", "GLOBAL"]
    info_status: Literal["COMPLETE", "MISSING", "AMBIGUOUS", "OUTDATED"]
    analysis_depth: Literal["AUTO", "CHECKLIST", "DEEP_DIVE", "EXPERT"]

# ============================================================
# Layer 2 → Layer 3
# ============================================================
@dataclass
class HarmChain:
    source: str
    trigger: str
    path: str
    vulnerability: str
    harm: str
    breakpoint: Literal["source", "trigger", "path", "vulnerability"]
    exposure: Literal["DIRECT", "INDIRECT", "ACCUMULATIVE", "CASCADE"]

@dataclass
class RiskFactor:
    harm_type: Literal["FINANCIAL", "PRIVACY", "SAFETY", "LEGAL", "REPUTATIONAL"]
    severity: int  # 1-5
    likelihood: Estimate  # MUST be Estimate, not float
    reversibility: Literal["FULLY_REVERSIBLE", "PARTIALLY", "IRREVERSIBLE"]
    mitigation: Literal["reduce", "eliminate", "transfer", "detect"]
    risk_value: Estimate  # Likelihood × Severity, as range

@dataclass
class AnalysisPacket:
    context: ContextPacket
    harm_chain: HarmChain
    risk: RiskFactor

# ============================================================
# Layer 3 → Layer 4
# ============================================================
@dataclass
class ProbabilityResult:
    prior: float  # BaseRate
    posterior: Estimate
    expected_loss: Estimate

@dataclass
class UpsideResult:
    expected_value: Estimate
    upside_gt_loss: bool
    reasoning: str

@dataclass
class LiabilityResult:
    verdict: Literal["CRIMINAL", "CIVIL", "NONE", "CANNOT_ASSESS"]
    duty: bool
    actus_reus: bool
    mens_rea: Optional[Literal["INTENTIONAL", "NEGLIGENT", "RECKLESS"]]
    causation: bool
    foreseeability: bool
    harm_present: bool
    notes: str = ""

@dataclass
class ContactPlan:
    must: list[str]
    should: list[str]
    optional: list[str]
    defer: list[str]
    do_not: list[str]
    decision_makers: list[str]
    mediator_required: bool

@dataclass
class Referral:
    level: Literal["EMERGENCY", "URGENT", "SOON", "ROUTINE"]
    mandatory: bool
    target: Optional[str]  # Agency / institution
    what_to_transfer: list[str]

@dataclass
class DecisionPacket:
    analysis: AnalysisPacket
    probability: ProbabilityResult
    upside: UpsideResult
    liability: LiabilityResult
    contact_plan: ContactPlan
    referral: Referral

# ============================================================
# Layer 4 → Layer 5
# ============================================================
@dataclass
class AdversarialReport:
    counter_arguments: list[str]  # Exactly 3 strongest
    what_breaks_this: str
    confidence_after_challenge: Literal["HIGH", "MEDIUM", "LOW"]
    needs_recheck: bool

@dataclass
class BiasFlag:
    type: str  # e.g. "SELECTION_BIAS", "SOURCE_BIAS", "JURISDICTION_BIAS"
    description: str
    severity: Literal["LOW", "MEDIUM", "HIGH"]

@dataclass
class HumanDecision:
    action: Literal["AUTO", "HUMAN_REVIEW", "STOP"]
    reason: str
    reviewer: Optional[str] = None

@dataclass
class GovernedDecision:
    decision: DecisionPacket
    adversarial_report: AdversarialReport
    bias_flags: list[BiasFlag]
    human_decision: HumanDecision
    explanation: str  # 1 paragraph human can read

# ============================================================
# Layer 5 → Output
# ============================================================
@dataclass
class Scenario:
    name: Literal["ACT_AND_RIGHT", "ACT_AND_WRONG", "NO_ACT_AND_WRONG"]
    outcome: str
    cost: Estimate
    probability: Estimate

@dataclass
class DecisionLog:
    decision_id: str
    input_hash: str  # SHA-256 of input claim
    engines_run: list[str]
    verdict: str
    reasoning_chain: list[str]
    timestamp: datetime
    operator: str
    previous_decision_id: Optional[str]  # For corrections

@dataclass
class FinalOutput:
    governed: GovernedDecision
    scenarios: list[Scenario]
    audit_id: str
    precedents_used: list[str]
    output_at: datetime
```

---

## 11. Hard Rules

These are non-negotiable. If code violates them, it is a bug.

### HR-1: Truth Before Decision
`FactCheckEngine` MUST run before `RiskEngine`, `LiabilityEngine`,
or `ProbabilityEngine`. No exceptions.

### HR-2: No Point Estimates On Unverified Facts
If `FactCheck = UNVERIFIABLE`, then `range = (0.0, 1.0)`
and `confidence = LOW`. Layer 3 MUST NOT collapse to point estimate.

### HR-3: No Liability On Unverified Facts
If `FactCheck = UNVERIFIABLE`, then `Liability = CANNOT_ASSESS`.
You cannot assign liability on unverified facts.

### HR-4: No Mandatory Referral On Low Confidence
`ReferralEngine` with `Mandatory=True` CANNOT fire if
`FactCheck Confidence = LOW` and `Liability = CANNOT_ASSESS`.
Must go to `HumanInLoopEngine` first.

### HR-5: Two Independent Sources Minimum
`TRUE` / `FALSE` verdict requires 2+ independent sources.
Two articles copying same wire = 1 source.

### HR-6: Counter-Evidence Required
Every `FactCheckResult` MUST have `evidence_for`,
`evidence_against`, and `evidence_missing`.
Empty `evidence_against` = incomplete check.

### HR-7: Second Reviewer Required
`reviewed_by != checked_by` for every FactCheck.
No self-review.

### HR-8: Never Overwrite, Always Append
`AuditEngine` NEVER overwrites. Corrections MUST set
`correction_of` = old `decision_id`.

### HR-9: Facts Expire
`TemporalEngine` MUST set `needs_recheck=True` when
`now > valid_until`. Downstream engines MUST NOT use expired facts
without re-check.

### HR-10: Human Stop Rules
See Layer 4 Hard Stop table. These override all automation.
- Criminal + LOW confidence → STOP
- Safety Severity 5 → STOP + escalate
- Unverifiable + HIGH risk → STOP, publish "We don't know yet"
- Mandatory referral → Human must confirm

### HR-11: Explainability Gate
If `ExplainabilityEngine` cannot produce 1-paragraph explanation,
decision MUST NOT ship.

### HR-12: Adversarial Gate
Every HIGH-risk decision MUST pass `AdversarialEngine`.
If it fails, send back to Layer 0 / 2 for re-check.

### HR-13: Data Only Flows Down
No engine in Layer 2+ can change a fact from Layer 0.
To change a fact, go back to Layer 0 and create new version.

### HR-14: Missing Field = Refuse To Run
If a packet is missing a required field, next layer MUST refuse
to run and return error, not guess.

### HR-15: AI Output Is Tier 3 By Default
AI output MUST be verified against primary source before use.
AI is never a primary source for itself.

---

## 12. Failure Modes & Which Layer Catches Them

| # | Failure Mode | Example | Caught By |
| --- | --- | --- | --- |
| 1 | Hallucinated fact used as truth | AI invents court case | FactCheckEngine (OP-3: primary required) |
| 2 | Confident but wrong probability | "P = 0.7" with no range | UncertaintyEngine |
| 3 | Old fact treated as current | License revoked in 2025, check from 2023 used | TemporalEngine |
| 4 | Corrupt primary trusted | Government press release with incentive | SourceCredibilityEngine |
| 5 | Blind spot missed | Unknown Unknown not flagged | KnowabilityEngine |
| 6 | Wrong jurisdiction applied | EU law applied to RU case | LegalEngine |
| 7 | Decision on incomplete info | Missing evidence, still decided | ComplianceEngine (InfoStatus) |
| 8 | Wrong breakpoint chosen | Fix symptom, not source | HazardEngine |
| 9 | Risk reported as single number, not range | "Risk = HIGH" with no range | RiskEngine + UncertaintyEngine |
| 10 | BaseRate guessed | No real BaseRate, used 0.5 | PrecedentEngine + ProbabilityEngine |
| 11 | Optimism bias unchecked | Owner says P(success) = 0.9 | UpsideEngine (LR=0.7 calibration) |
| 12 | Liability assigned on unverified facts | "Guilty" with UNVERIFIABLE check | LiabilityEngine (CANNOT_ASSESS) |
| 13 | Auto mandatory referral on weak evidence | Defamation lawsuit | HumanInLoopEngine + HR-4 |
| 14 | Confirmation bias | Only evidence FOR shown | AdversarialEngine + HR-6 |
| 15 | Selection bias | Stricter standard for disliked sources | BiasEngine |
| 16 | Unexplainable decision | No human paragraph | ExplainabilityEngine + HR-11 |
| 17 | Correction erases mistake | Old verdict deleted | AuditEngine + HR-8 |
| 18 | Same mistake repeated | No memory of past case | PrecedentEngine |
| 19 | False positive cost ignored | Act + wrong = reputation damage | ScenarioEngine (Scenario 2) |
| 20 | False negative cost ignored | Don't act + wrong = harm to victims | ScenarioEngine (Scenario 3) |

---

## 13. Build Order

Do NOT build all 20 at once. Build in this order:

### Week 1 — Fix Silent Errors
1. `UncertaintyEngine` + `TemporalEngine`
2. `TruthPacket` + Data Contracts for Layer 0

### Week 2 — Make It Trustworthy
3. `AuditEngine` + `AdversarialEngine`
4. `HumanInLoopEngine` hard stops

### Week 3 — Prevent Catastrophic Errors
5. `SourceCredibilityEngine`
6. `BiasEngine` + `ExplainabilityEngine`

### Later — Make It Smart
7. `PrecedentEngine` + `ScenarioEngine`
8. Backfill: Wire `PrecedentEngine` → `ProbabilityEngine` BaseRate

### If You Only Build One More
Build `UncertaintyEngine`.
Difference between "We think P = 0.7" and
"We think P is somewhere between 0.4 and 0.9, and here's why we don't know."
Second one changes decisions. First one just sounds confident.

---

## 14. Glossary

| Term | Meaning In This System |
| --- | --- |
| `Compliance` | Following applicable law, rules, policy. |
| `Norm` | Law, rule, policy, standard, contract — unit to comply with. |
| `Jurisdiction` | Which country / region's law applies. |
| `Risk` | Effect of uncertainty on objectives. Risk = Likelihood × Severity. |
| `Harm` | Concrete damage: Financial, Privacy, Safety, Legal, Reputational. |
| `Severity` | How bad if harm occurs: 1-5. |
| `Likelihood` | Chance of occurring. |
| `Mitigation` | Reduce / Eliminate / Transfer / Detect risk. |
| `Reversibility` | Can harm be undone? Fully / Partially / Irreversible. |
| `HazardSource` | Thing that can cause harm. |
| `HarmChain` | Source → Trigger → Path → Vulnerability → Harm. |
| `Breakpoint` | Where to break chain cheapest. |
| `Cascade` | One harm pulls another. |
| `Known Known` | We know we know. |
| `Known Unknown` | We know we don't know. |
| `Unknown Known` | We don't know we know. |
| `Unknown Unknown` | We don't know we don't know. |
| `Emergent` | Result from interaction, not predictable from one part. |
| `Referral` | Case sent to agency, urgency, what to transfer. |
| `Mandatory` | Must refer, cannot solve alone. |
| `Criminal Liability` | State vs person, punishment. |
| `Civil Liability` | Victim vs person, compensation. |
| `Actus Reus` | Prohibited act / omission. |
| `Mens Rea` | Mental state: Intentional / Negligent / Reckless. |
| `Causation` | My act brought harm. |
| `Foreseeability` | Was harm foreseeable to reasonable person? |
| `Duty` | By law / contract / role, duty to victim? |
| `ContactPlan` | Who to contact, in what order. |
| `Decision Maker` | Without them, cannot act. |
| `Mediator` | Neutral mediator in dispute. |
| `BaseRate` | Prior probability before evidence. |
| `Bayes Theorem` | Prior → Evidence → Posterior. |
| `Expected Value / Loss` | P × Value / P × Impact. |
| `Optimism Bias` | Owner rates P(success) higher than reality. |

---

## Appendix — File Structure (Suggested)

```
/src
  /layer0
    factcheck_engine.py
    uncertainty_engine.py
    temporal_engine.py
    source_credibility_engine.py
  /layer1
    knowability_engine.py
    legal_engine.py
    compliance_engine.py
  /layer2
    hazard_engine.py
    risk_engine.py
  /layer3
    probability_engine.py
    upside_engine.py
    liability_engine.py
    contact_engine.py
    referral_engine.py
  /layer4
    adversarial_engine.py
    bias_engine.py
    human_in_loop_engine.py
    explainability_engine.py
  /layer5
    audit_engine.py
    precedent_engine.py
    scenario_engine.py
  /contracts
    packets.py  # All dataclasses from Section 10
  /glossary
    glossary_en.py
    glossary_ru.py
    glossary_ja.py
    glossary_jv.py
    glossary_ban.py
    glossary_ms.py
    glossary_mg.py
    glossary_yue.py
ARCHITECTURE.md  # This file
```

---

*End of ARCHITECTURE.md*

```

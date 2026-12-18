---

## What We Built — In One Picture

```
┌─────────────────────────────────────────────────────────────────────┐
│  OBSERVED DATA (truth) — docs, recordings, filings, interactions    │
│  KNOWN DATA (what system believed) — glossary, rules, precedents    │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  1. INTAKE — Case + Known + Observed + Evidence                      │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  1.5 GROUNDING — 15 types, Score 0-100                              │
│  G-TEMP  G-SRC  G-NUM  G-GEO  G-ID  G-CAUS  G-CONS                   │
│  G-SEM   G-PROV G-CTX  G-MOD  G-SCOPE G-REL                         │
│  G-NEG   G-QUANT                                                      │
│  Gate: Score >=90 AND 0 sev-5 FAIL → proceed                        │
│        else → HUMAN_REVIEW with report card                          │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  1.6 PRECEDENT — Pattern-only matching                               │
│  Pattern (fingerprint) + Verbose (records / analyses / recordings)  │
│  Quarantined / Retired = invisible to matcher                        │
│  Base rate ONLY from applicable precedents, else UNKNOWN             │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  2. RULES — R1-R7                                                    │
│  R1 Safety  R2 Mandatory  R3 Irreversible  R4 Info                    │
│  R5 Dispute  R6 Loss  R7 Evidence                                    │
│  Gate: any FAIL → STOP / REFER / HUMAN_REVIEW                        │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  3.5 ADVERSARIAL — R8                                                │
│  CA1-EVIDENCE  CA2-CAUSATION  CA3-BASE_RATE                          │
│  Gate: all 3 refuted with OBSERVED evidence → proceed                │
│        any survives → STOP                                           │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  4. LLM DRAFT — untrusted text                                       │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  4.5 CLAIM EXTRACTION — deterministic, auditable                     │
│  Split → Atomic → Classify (QUOTED / INFERRED / UNSOURCED / OPINION)│
│  Extract: modality, negation, numbers+units, entities, relation, scope│
│  Opinion / Recommendation → skipped, not grounded                    │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  4.6 LLM GROUNDING — L1-L3 + G-SCOPE + G-NEG + G-QUANT + G-MOD      │
│  L1 Unsourced → HALLUCINATED                                         │
│  L2 Quoted → must match source, negation, tier                       │
│  L3 Inferred → must follow from grounded premises                    │
│  Gate: >50% blocked → BLOCK whole output                             │
│        else → FILTER blocked claims, SHOW grounded + warnings        │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  5. VERDICT — only grounded claims shown                            │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  6. AUDIT — append-only log                                          │
│  Grounding report card + Rules + Adversarial + LLM blocked claims    │
│  + Precedents used + Drift status                                    │
└──────────────────────────────┬──────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│  7. LEARNING (async, not in verdict path)                            │
│  Observed → Extract → Ground → Rules → Adversarial → Promote PREC-v1 │
│  Drift Sweep (weekly / law change / new observed)                    │
│    HEALTHY → keep  |  DRIFTED → QUARANTINE → Re-learn → PREC-v2     │
│    FAIL x2 → RETIRE                                                  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Files — What Exists

| Layer | Files | What it does |
| --- | --- | --- |
| **Glossary** | `glossary.py` | 50 keys × 46 langs, canonical definitions |
| **Grounding** | `grounding_types.py` | G-TEMP, G-SRC, G-NUM, G-GEO, G-ID, G-CAUS, G-CONS (7) |
|  | `grounding_types2.py` | G-SEM, G-PROV, G-CTX, G-MOD, G-SCOPE, G-REL (6) |
|  | `grounding_types3.py` | G-NEG, G-QUANT (2) |
|  | `grounding_score.py` | Score 0-100, sev-5 = auto-fail, threshold 90 |
|  | `scope.py` | Scope extraction + grounding + inflation detection |
| **Rules** | `rules.py` | R1-R7, evaluate_rules() |
|  | `adversarial.py` | R8, 3 CAs, must refute all |
| **Precedents** | `precedent_grounding.py` | Match by fingerprint, base rate from applicable only |
|  | `store.py` | Pattern (fast) + Verbose (auditable), SHA256 seal |
|  | `matcher.py` | Pattern-only match, quarantined excluded |
|  | `learner.py` | Extract → Ground → Rules → Adversarial → Promote |
|  | `drift.py` | D-LAW, D-OBS, D-BASE, D-GROUND, D-RULE, D-ADV + quarantine / retire |
|  | `relearn.py` | RL1-RL7, v1 → v2, never overwrite, 2-fail retire |
| **LLM** | `llm_grounding.py` | L1-L3, block / filter |
|  | `claim_extractor.py` | Split → classify → modality / negation / numbers / relation / scope |
|  | `ground_llm_auto.py` | Extractor → Grounding, auto, before user sees output |
| **Pipeline** | `pipeline.py` | Fixed order, audit every step |

**Total: ∼15 files, 15 grounding types, 8 rules (R1-R8), 6 drift types, 7 re-learn rules.**

---

## Gates — What Actually Blocks

| Gate | Threshold | Fail action | Can it be overridden? |
| --- | --- | --- | --- |
| **Grounding Score** | ≥90 + 0 sev-5 | HUMAN_REVIEW | No — must fix evidence |
| **Rules R1-R7** | All pass | STOP / REFER | No — rules are rules |
| **Adversarial R8** | 3/3 refuted | STOP | No — must refute with observed |
| **LLM Grounding** | ≤50% blocked | BLOCK output / FILTER claims | No — blocked claims never shown |
| **Precedent Match** | Score ≥70 + no critical mismatch | DO_NOT_USE | No — inapplicable precedent invisible |
| **Drift** | 0 drift types | QUARANTINE | Only human can clear after review |
| **Re-learn** | All gates + explanation + fresh evidence | REJECT / RETIRE after 2 fails | No — 2 fails = retire |
| **Scope** | Claimed ≤ Allowed | Block claim | No — must provide count + denominator |

**No gate can be skipped by "confidence" or "LLM said so".** Every gate needs evidence.

---

## What the System Guarantees (and Doesn't)

### Guarantees

| Guarantee | How |
| --- | --- |
| **No ungrounded fact reaches verdict** | 15-type grounding, Score ≥90 |
| **No hallucinated LLM claim reaches user** | Claim extractor + L1-L3, >50% = block |
| **No inapplicable precedent influences case** | Fingerprint match, quarantined excluded |
| **No stale precedent influences case** | Drift sweep, quarantined on drift |
| **No scope inflation** | Claimed ≤ Allowed for evidence count |
| **No negation flip** | G-NEG, sev-5, auto-fail |
| **Full audit** | Every gate logs report card, never overwrites |
| **Pattern history preserved** | v1 → v2, never overwrite, retired kept for audit |

### Does NOT Guarantee

| Not guaranteed | Why |
| --- | --- |
| **Correct verdict** | System guarantees *process*, not outcome. A case can pass all gates and still be wrong if observed data is wrong. |
| **Complete evidence** | If observed data is missing, system says UNKNOWN / HUMAN_REVIEW — it doesn't invent evidence. |
| **Fast** | Grounding + adversarial + LLM grounding + drift checks are slower than a single LLM call. That's intentional. |
| **No human needed** | High-stakes / low-confidence / drifted cases *always* go to human. System is a filter, not a replacement. |

---

## The One Principle That Holds It All Together

> **Known ≠ Observed. Observed must prove Known. LLM must prove itself against Observed. Precedent must prove itself against Current. Old precedent must re-prove itself against New law / New observed.**

Every layer is the same idea, applied to a different object:
- Grounding: Known vs Observed
- Rules: Case vs Rules
- Adversarial: Verdict vs Counter-arguments
- LLM Grounding: LLM output vs Observed sources
- Precedent: Current vs Past pattern
- Drift: Old pattern vs New law / New observed
- Re-learn: New pattern vs All gates again

If you remember one sentence, it's that one.

---

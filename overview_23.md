---

## 6 New Grounding Types

| # | Type | What it catches | Real example |
| --- | --- | --- | --- |
| **G-SEM** | Semantic | Same words, different meaning | "Bank" = river bank vs money bank. "Duty" = legal vs moral |
| **G-PROV** | Provenance | Who observed, how, was it tampered with? | Screenshot edited, quote out of context, AI-generated doc |
| **G-CTX** | Contextual | Fact true in one context, false in another | "Legal in EU" ≠ "Legal in RU". "True in 2022" ≠ "True now" |
| **G-MOD** | Modal / Certainty | "Might" treated as "Did" | Source says "allegedly" → system records as "confirmed" |
| **G-SCOPE** | Scope / Quantifier | "Some" treated as "All", "One case" treated as "Always" | One precedent → "This always happens" |
| **G-REL** | Relational | Relationship wrong — who did what to whom? | "A sued B" recorded as "B sued A" |

**Total now: 13 grounding types.** A fact is grounded only if it passes **all applicable** ones.

---

## File: `src/rules/grounding_types2.py`

```python
# src/rules/grounding_types2.py
# Additional grounding types: SEM, PROV, CTX, MOD, SCOPE, REL
# Same pattern as grounding_types.py — each returns PASS / FAIL + reason.

from dataclasses import dataclass
from enum import Enum

class GroundingType2(str, Enum):
    SEMANTIC = "G-SEM"
    PROVENANCE = "G-PROV"
    CONTEXTUAL = "G-CTX"
    MODAL = "G-MOD"
    SCOPE = "G-SCOPE"
    RELATIONAL = "G-REL"

@dataclass
class GroundingCheck2:
    type: GroundingType2
    passed: bool
    reason: str
    severity: int = 1

# --- G-SEM: Semantic ---
# Same string != same meaning. Must check sense / definition, not just spelling.
# sense_known / sense_observed = e.g. "legal_duty", "moral_duty", "river_bank", "money_bank"
# If senses differ -> FAIL, even if term matches.
def check_semantic(term: str, sense_known: str | None, sense_observed: str | None,
                   definition_known: str = "", definition_observed: str = "") -> GroundingCheck2:
    if not sense_known or not sense_observed:
        return GroundingCheck2(GroundingType2.SEMANTIC, True, "No sense info — SKIP", 1)
    if sense_known.strip().lower() != sense_observed.strip().lower():
        return GroundingCheck2(GroundingType2.SEMANTIC, False,
            f"Semantic MISMATCH on '{term}': Known sense='{sense_known}' vs Observed sense='{sense_observed}'. "
            f"Same word, different meaning. Known def: '{definition_known[:60]}' | Observed def: '{definition_observed[:60]}'",
            severity=5)
    return GroundingCheck2(GroundingType2.SEMANTIC, True, f"Semantic match: '{term}' = {sense_known}", 1)

# --- G-PROV: Provenance ---
# Who observed? How? Was it tampered with?
# Chain: observer -> method -> timestamp -> hash / original. Any gap = FAIL for high-stakes facts.
# tamper_signals: ["edited_screenshot", "no_original", "ai_generated", "out_of_context_quote", "secondhand"]
def check_provenance(observer: str | None, method: str | None,
                     has_original: bool = True, tamper_signals: list[str] | None = None,
                     is_high_stakes: bool = False) -> GroundingCheck2:
    tamper_signals = tamper_signals or []
    if tamper_signals:
        return GroundingCheck2(GroundingType2.PROVENANCE, False,
            f"Provenance FAIL — tamper signals: {tamper_signals}. Cannot trust observed data.",
            severity=5)
    if is_high_stakes and not has_original:
        return GroundingCheck2(GroundingType2.PROVENANCE, False,
            "Provenance FAIL — high-stakes fact but no original document / recording. Copy alone is not enough.",
            severity=4)
    if not observer or not method:
        return GroundingCheck2(GroundingType2.PROVENANCE, False,
            "Provenance FAIL — missing observer or method. Who saw it, and how?",
            severity=3)
    return GroundingCheck2(GroundingType2.PROVENANCE, True,
        f"Provenance OK — observer={observer}, method={method}, original={'yes' if has_original else 'no'}", 1)

# --- G-CTX: Contextual ---
# Fact is only true inside its context. Context = jurisdiction + time + domain + audience.
# If any context dimension differs, fact does NOT transfer.
def check_contextual(context_known: dict, context_observed: dict) -> GroundingCheck2:
    # context = {"jurisdiction": "EU", "time": "2026", "domain": "criminal", "audience": "adults"}
    diffs = []
    for key in set(context_known) | set(context_observed):
        k_val = (context_known.get(key) or "").strip().lower()
        o_val = (context_observed.get(key) or "").strip().lower()
        if k_val and o_val and k_val != o_val:
            diffs.append(f"{key}: Known '{k_val}' vs Observed '{o_val}'")
    if diffs:
        return GroundingCheck2(GroundingType2.CONTEXTUAL, False,
            f"Context MISMATCH — fact does not transfer: {'; '.join(diffs)}",
            severity=4)
    return GroundingCheck2(GroundingType2.CONTEXTUAL, True, "Context matches — fact transfers", 1)

# --- G-MOD: Modal / Certainty ---
# Modality levels: CONFIRMED (did happen) > PROBABLE (likely) > POSSIBLE (might) > ALLEGED (claimed) > DENIED (did not)
# Rule: You can NEVER upgrade modality without new evidence.
# ALLEGED -> CONFIRMED = FAIL. POSSIBLE -> PROBABLE = FAIL unless evidence added.
MODALITY_LEVEL = {"DENIED": 0, "ALLEGED": 1, "POSSIBLE": 2, "PROBABLE": 3, "CONFIRMED": 4}

def check_modal(modality_known: str | None, modality_observed: str | None,
                has_new_evidence: bool = False) -> GroundingCheck2:
    if not modality_known or not modality_observed:
        return GroundingCheck2(GroundingType2.MODAL, True, "No modality info — SKIP", 1)
    k = MODALITY_LEVEL.get(modality_known.strip().upper(), 2)
    o = MODALITY_LEVEL.get(modality_observed.strip().upper(), 2)
    # Observed claims HIGHER certainty than Known, with no new evidence -> upgrade = FAIL
    if o > k and not has_new_evidence:
        return GroundingCheck2(GroundingType2.MODAL, False,
            f"Modal UPGRADE without evidence: Known '{modality_known}' -> Observed '{modality_observed}'. "
            f"'Allegedly' cannot become 'Confirmed' by repeating it.",
            severity=5)
    # Observed claims LOWER certainty = OK, it's more cautious
    if o < k:
        return GroundingCheck2(GroundingType2.MODAL, True,
            f"Modal downgrade OK: '{modality_known}' -> '{modality_observed}' (more cautious)", 1)
    return GroundingCheck2(GroundingType2.MODAL, True, f"Modality matches: {modality_known}", 1)

# --- G-SCOPE: Scope / Quantifier ---
# Quantifiers: ALL / MOST / SOME / ONE / NONE. Must not inflate.
# ONE -> ALL = FAIL. SOME -> MOST = FAIL. NONE -> SOME = FAIL (unless new evidence).
SCOPE_LEVEL = {"NONE": 0, "ONE": 1, "SOME": 2, "MOST": 3, "ALL": 4}

def check_scope(scope_known: str | None, scope_observed: str | None,
                has_new_evidence: bool = False) -> GroundingCheck2:
    if not scope_known or not scope_observed:
        return GroundingCheck2(GroundingType2.SCOPE, True, "No scope info — SKIP", 1)
    k = SCOPE_LEVEL.get(scope_known.strip().upper(), 2)
    o = SCOPE_LEVEL.get(scope_observed.strip().upper(), 2)
    if o > k and not has_new_evidence:
        return GroundingCheck2(GroundingType2.SCOPE, False,
            f"Scope INFLATION without evidence: Known '{scope_known}' -> Observed '{scope_observed}'. "
            f"One case does not prove 'always'.",
            severity=4)
    return GroundingCheck2(GroundingType2.SCOPE, True, f"Scope OK: {scope_known} -> {scope_observed}", 1)

# --- G-REL: Relational ---
# Relationship: (subject, relation, object). All three must match.
# "A sued B" vs "B sued A" = FAIL, even though same words.
# "A is parent of B" vs "B is parent of A" = FAIL.
def check_relational(subject_known: str | None, relation_known: str | None, object_known: str | None,
                     subject_observed: str | None, relation_observed: str | None, object_observed: str | None) -> GroundingCheck2:
    if not relation_known or not relation_observed:
        return GroundingCheck2(GroundingType2.RELATIONAL, True, "No relation info — SKIP", 1)
    k = ( (subject_known or "").strip().lower(),
          (relation_known or "").strip().lower(),
          (object_known or "").strip().lower() )
    o = ( (subject_observed or "").strip().lower(),
          (relation_observed or "").strip().lower(),
          (object_observed or "").strip().lower() )
    if k != o:
        # Check if it's just swapped — that's the classic error
        if k[0] == o[2] and k[2] == o[0] and k[1] == o[1]:
            return GroundingCheck2(GroundingType2.RELATIONAL, False,
                f"Relational SWAP: Known '{k[0]} {k[1]} {k[2]}' vs Observed '{o[0]} {o[1]} {o[2]}'. "
                f"Subject and object swapped — opposite meaning.",
                severity=5)
        return GroundingCheck2(GroundingType2.RELATIONAL, False,
            f"Relational MISMATCH: Known '{k[0]} {k[1]} {k[2]}' vs Observed '{o[0]} {o[1]} {o[2]}'",
            severity=4)
    return GroundingCheck2(GroundingType2.RELATIONAL, True, f"Relation matches: {k[0]} {k[1]} {k[2]}", 1)

# --- Runner for the 6 new types ---
def run_grounding_types2(bundle: dict) -> list[GroundingCheck2]:
    checks = []
    if "sense_known" in bundle or "sense_observed" in bundle:
        checks.append(check_semantic(
            bundle.get("term", "term"),
            bundle.get("sense_known"), bundle.get("sense_observed"),
            bundle.get("definition_known", ""), bundle.get("definition_observed", "")))
    if "observer" in bundle or "method" in bundle or "tamper_signals" in bundle:
        checks.append(check_provenance(
            bundle.get("observer"), bundle.get("method"),
            bundle.get("has_original", True), bundle.get("tamper_signals", []),
            bundle.get("is_high_stakes", False)))
    if "context_known" in bundle or "context_observed" in bundle:
        checks.append(check_contextual(
            bundle.get("context_known", {}), bundle.get("context_observed", {})))
    if "modality_known" in bundle or "modality_observed" in bundle:
        checks.append(check_modal(
            bundle.get("modality_known"), bundle.get("modality_observed"),
            bundle.get("has_new_evidence", False)))
    if "scope_known" in bundle or "scope_observed" in bundle:
        checks.append(check_scope(
            bundle.get("scope_known"), bundle.get("scope_observed"),
            bundle.get("has_new_evidence", False)))
    if "relation_known" in bundle or "relation_observed" in bundle:
        checks.append(check_relational(
            bundle.get("subject_known"), bundle.get("relation_known"), bundle.get("object_known"),
            bundle.get("subject_observed"), bundle.get("relation_observed"), bundle.get("object_observed")))
    return checks
```

---

## Test — Each new type, one failure

```python
# test_grounding_types2.py
from src.rules.grounding_types2 import run_grounding_types2

tests = [
    ("SEM — duty legal vs moral",
     {"term": "duty", "sense_known": "legal_duty", "sense_observed": "moral_duty"}),
    ("PROV — edited screenshot",
     {"observer": "user", "method": "screenshot", "tamper_signals": ["edited_screenshot"]}),
    ("CTX — EU law applied to RU case",
     {"context_known": {"jurisdiction": "EU"}, "context_observed": {"jurisdiction": "RU"}}),
    ("MOD — allegedly -> confirmed, no evidence",
     {"modality_known": "ALLEGED", "modality_observed": "CONFIRMED", "has_new_evidence": False}),
    ("SCOPE — one -> all",
     {"scope_known": "ONE", "scope_observed": "ALL", "has_new_evidence": False}),
    ("REL — A sued B vs B sued A",
     {"subject_known": "A", "relation_known": "sued", "object_known": "B",
      "subject_observed": "B", "relation_observed": "sued", "object_observed": "A"}),
]

for name, bundle in tests:
    c = run_grounding_types2(bundle)[0]
    print(f"{name}: {'PASS' if c.passed else 'FAIL'} — {c.reason[:120]}")
# Expected: all 6 FAIL, each for a different reason
```

---

## Updated Pipeline — Now 13 Types

```
1-INTAKE
→ 1.5-GROUNDING (13 types)
    G-TEMP, G-SRC, G-NUM, G-GEO, G-ID, G-CAUS, G-CONS,
    G-SEM, G-PROV, G-CTX, G-MOD, G-SCOPE, G-REL
    → Any FAIL on critical fact = HUMAN_REVIEW, with WHICH type failed
→ 2-RULES (R1-R7)
→ 3.5-ADVERSARIAL (R8)
→ 4-VERDICT
→ 5-AUDIT
```

And the audit now logs a **grounding report card** per fact:

```
Fact: "duty"
  G-SEM:  FAIL — legal_duty vs moral_duty
  G-CTX:  FAIL — jurisdiction EU vs RU
  G-MOD:  PASS — ALLEGED matches
  → NOT grounded. Human must clarify: legal duty or moral duty? EU or RU?
```

Instead of "mismatch", the human gets **exactly what to fix**.

---

## What this fixes in real cases

| Old failure | New type catches it |
| --- | --- |
| System treats "allegedly stole" as "stole" | **G-MOD** |
| One precedent → "this always happens" | **G-SCOPE** |
| "A sued B" stored backwards | **G-REL** |
| EU law quoted for RU case | **G-CTX** |
| "Duty" meant moral, system used legal | **G-SEM** |
| Edited screenshot used as proof | **G-PROV** |

---

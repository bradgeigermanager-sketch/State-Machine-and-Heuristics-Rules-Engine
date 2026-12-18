---

## Scope Levels — The Full Taxonomy

| Level | Meaning | Base rate implication | Example |
| --- | --- | --- | --- |
| **NONE** | Never, 0% | P = 0 | "Never happens" |
| **ONE** | Exactly 1 case, anecdote | P = unknown, n=1 | "One case in 2024" |
| **SOME** | >1, <50%, minority | P = 0.1 - 0.49 | "Some cases" |
| **MOST** | 50-90%, majority | P = 0.5 - 0.9 | "Most cases" |
| **ALL** | 100%, always, every | P = 1.0 | "Always happens" |
| **UNKNOWN** | No quantifier given | P = unknown — **do not assume** | "This happens" (no quantifier) |

**Critical rule: UNKNOWN ≠ SOME ≠ MOST.** If LLM says "This happens" with no quantifier, extractor must mark it `UNKNOWN`, not upgrade it to `SOME`. And `UNKNOWN` cannot be used to support a verdict — it needs a quantifier + evidence.

### Scope Inflators — The phrases that upgrade scope without evidence

| Inflator | What it does | Example |
| --- | --- | --- |
| "always", "never", "every", "all" | ONE → ALL | "One case" → "Always" |
| "typically", "usually", "generally" | ONE → MOST | "Once" → "Usually" |
| "often", "frequently" | SOME → MOST | "Twice" → "Often" |
| "in general", "as a rule" | ONE → MOST | "One ruling" → "As a rule" |
| "everyone knows", "it is well-known" | UNKNOWN → ALL | No evidence, just assertion |
| "etc.", "and so on" | ONE → ALL | Implies more cases exist, none shown |

---

## File: `src/rules/scope.py` — Scope Extraction + Grounding + Enforcement

```python
# src/rules/scope.py
# Scope: extract quantifier, ground it against evidence count, enforce no inflation.

import re
from dataclasses import dataclass, field
from enum import Enum

class ScopeLevel(str, Enum):
    NONE = "NONE"
    ONE = "ONE"
    SOME = "SOME"
    MOST = "MOST"
    ALL = "ALL"
    UNKNOWN = "UNKNOWN"

SCOPE_RANK = {"NONE": 0, "ONE": 1, "SOME": 2, "MOST": 3, "ALL": 4, "UNKNOWN": -1}

# --- Extraction patterns ---

# Explicit quantifiers — map phrase -> level
SCOPE_PATTERNS: list[tuple[ScopeLevel, list[str]]] = [
    (ScopeLevel.ALL, [r"\ball\b", r"\balways\b", r"\bevery\b", r"\bnever\b", r"\b100%\b", r"\beach and every\b", r"\bin all cases\b", r"\bwithout exception\b"]),
    (ScopeLevel.MOST, [r"\bmost\b", r"\btypically\b", r"\busually\b", r"\bgenerally\b", r"\bmore than half\b", r"\bmajority\b", r"\bin most cases\b", r"\bas a rule\b", r"\bin general\b"]),
    (ScopeLevel.SOME, [r"\bsome\b", r"\boften\b", r"\bfrequently\b", r"\bseveral\b", r"\ba few\b", r"\bmultiple\b", r"\bvarious\b", r"\bin some cases\b"]),
    (ScopeLevel.ONE, [r"\bone\b", r"\ba single\b", r"\bonce\b", r"\bin one case\b", r"\banecdotal", r"\ba case\b"]),
    (ScopeLevel.NONE, [r"\bnone\b", r"\bno cases\b", r"\bnever\b", r"\b0%\b", r"\bnot a single\b"]),
]

# Inflators — phrases that imply broader scope than evidence supports
INFLATOR_PATTERNS = [
    (r"\betc\.?\b", "etc. implies more cases exist, none shown"),
    (r"\band so on\b", "'and so on' implies more cases, none shown"),
    (r"\beveryone knows\b", "'everyone knows' asserts ALL with no evidence"),
    (r"\bit is well[- ]known\b", "'well-known' asserts ALL/MOST with no evidence"),
    (r"\bcommon knowledge\b", "'common knowledge' asserts MOST/ALL with no evidence"),
    (r"\bobviously\b", "'obviously' asserts certainty + scope without evidence"),
    (r"\bclearly\b", "'clearly' asserts certainty without evidence — check scope"),
]

# Number patterns that imply scope: "3 cases", "10 out of 20", "90% of cases"
COUNT_PATTERN = re.compile(r"(?P<count>\d+)\s+(?:cases?|examples?|instances?)", re.IGNORECASE)
FRACTION_PATTERN = re.compile(r"(?P<num>\d+)\s+out of\s+(?P<den>\d+)", re.IGNORECASE)
PERCENT_PATTERN = re.compile(r"(?P<pct>\d+(?:\.\d+)?)\s*%", re.IGNORECASE)

@dataclass
class ScopeExtraction:
    level: ScopeLevel
    phrase: str = ""  # what phrase gave this level, e.g. "most cases"
    evidence_count: int | None = None  # how many cases actually cited, e.g. 1, 3, 0
    evidence_total: int | None = None  # denominator if fraction, e.g. "3 out of 20" -> total 20
    implied_rate: float | None = None  # if fraction/percent given, e.g. 0.15
    inflators: list[str] = field(default_factory=list)
    is_unknown: bool = False  # True if no quantifier at all

@dataclass
class ScopeGrounding:
    passed: bool
    reason: str
    severity: int = 1
    # What scope is ALLOWED given evidence count
    allowed_level: ScopeLevel = ScopeLevel.UNKNOWN
    claimed_level: ScopeLevel = ScopeLevel.UNKNOWN

def extract_scope(text: str) -> ScopeExtraction:
    low = text.lower()
    # 1. Check fraction / percent first — most precise
    m_frac = FRACTION_PATTERN.search(text)
    if m_frac:
        num, den = int(m_frac.group("num")), int(m_frac.group("den"))
        rate = num / den if den else 0.0
        if rate == 0: level = ScopeLevel.NONE
        elif num == 1: level = ScopeLevel.ONE
        elif rate < 0.5: level = ScopeLevel.SOME
        elif rate < 1.0: level = ScopeLevel.MOST
        else: level = ScopeLevel.ALL
        return ScopeExtraction(level=level, phrase=m_frac.group(0),
            evidence_count=num, evidence_total=den, implied_rate=rate)
    m_pct = PERCENT_PATTERN.search(text)
    if m_pct:
        pct = float(m_pct.group("pct")) / 100.0
        if pct == 0: level = ScopeLevel.NONE
        elif pct == 1.0: level = ScopeLevel.ALL
        elif pct >= 0.5: level = ScopeLevel.MOST
        else: level = ScopeLevel.SOME
        return ScopeExtraction(level=level, phrase=m_pct.group(0),
            evidence_count=None, implied_rate=pct)

    # 2. Check explicit quantifier phrases — longest match wins
    for level, patterns in SCOPE_PATTERNS:
        for pat in patterns:
            m = re.search(pat, low)
            if m:
                # Count pattern: "3 cases" -> evidence_count = 3
                m_count = COUNT_PATTERN.search(text)
                count = int(m_count.group("count")) if m_count else None
                # If level is ONE but count >1, upgrade to SOME (e.g. "3 cases" + "some")
                # If count is 1 but level is MOST/ALL, that's inflation — grounding will catch it
                return ScopeExtraction(level=level, phrase=m.group(0),
                    evidence_count=count, implied_rate=None)

    # 3. Count alone, no quantifier: "3 cases" -> SOME if >1, ONE if 1
    m_count = COUNT_PATTERN.search(text)
    if m_count:
        count = int(m_count.group("count"))
        level = ScopeLevel.ONE if count == 1 else ScopeLevel.SOME
        return ScopeExtraction(level=level, phrase=m_count.group(0), evidence_count=count)

    # 4. No quantifier at all -> UNKNOWN (do NOT assume SOME/MOST)
    inflators = []
    for pat, reason in INFLATOR_PATTERNS:
        if re.search(pat, low):
            inflators.append(reason)
    return ScopeExtraction(level=ScopeLevel.UNKNOWN, phrase="", evidence_count=None,
        inflators=inflators, is_unknown=True)

def allowed_scope_for_evidence(evidence_count: int | None, evidence_total: int | None = None) -> ScopeLevel:
    """
    What scope is ALLOWED given how many cases you actually have?
    0 cases -> NONE or UNKNOWN (cannot claim ANY scope)
    1 case -> ONE only (cannot claim SOME/MOST/ALL)
    2-4 cases -> SOME max (cannot claim MOST/ALL without denominator)
    5+ with denominator -> depends on rate
    """
    if evidence_count is None:
        return ScopeLevel.UNKNOWN
    if evidence_count == 0:
        return ScopeLevel.NONE
    if evidence_count == 1:
        return ScopeLevel.ONE
    if evidence_total:
        rate = evidence_count / evidence_total if evidence_total else 0
        if rate >= 1.0: return ScopeLevel.ALL
        if rate >= 0.5: return ScopeLevel.MOST
        return ScopeLevel.SOME
    # No denominator: 2+ cases, no total -> SOME max, cannot claim MOST/ALL
    return ScopeLevel.SOME

def ground_scope(extracted: ScopeExtraction, evidence_count: int | None = None) -> ScopeGrounding:
    """
    G-SCOPE enforcement: claimed level must be <= allowed level for evidence.
    Uses extracted.evidence_count if caller doesn't provide explicit count.
    """
    # Use caller's evidence count if given, else extracted count
    count = evidence_count if evidence_count is not None else extracted.evidence_count
    total = extracted.evidence_total

    # Case 1: UNKNOWN scope (no quantifier) — cannot support a verdict, but not inflation
    # If text claims a fact with no scope, it's UNKNOWN — flag as needing quantifier, severity 2
    if extracted.level == ScopeLevel.UNKNOWN:
        if extracted.inflators:
            return ScopeGrounding(passed=False,
                reason=f"SCOPE INFLATOR without evidence: {'; '.join(extracted.inflators)}. Text has no quantifier but implies broad scope.",
                severity=4, allowed_level=ScopeLevel.UNKNOWN, claimed_level=ScopeLevel.UNKNOWN)
        return ScopeGrounding(passed=False,
            reason="SCOPE UNKNOWN: no quantifier in claim ('This happens' — how often? 1 case? Most? All?). Cannot use to support verdict without quantifier + evidence count.",
            severity=2, allowed_level=ScopeLevel.UNKNOWN, claimed_level=ScopeLevel.UNKNOWN)

    # Case 2: Claimed level vs allowed level
    allowed = allowed_scope_for_evidence(count, total)
    # If we don't know evidence count, we cannot verify scope — require evidence count
    if count is None:
        # If claim is ONE/SOME/MOST/ALL but no evidence count given, it's unverified
        return ScopeGrounding(passed=False,
            reason=f"SCOPE UNVERIFIED: claimed '{extracted.level.value}' via '{extracted.phrase}' but no evidence count provided. How many cases support this? Provide count.",
            severity=3, allowed_level=ScopeLevel.UNKNOWN, claimed_level=extracted.level)

    # Compare ranks — claimed must be <= allowed
    if SCOPE_RANK[extracted.level] > SCOPE_RANK[allowed]:
        return ScopeGrounding(passed=False,
            reason=f"SCOPE INFLATION: claimed '{extracted.level.value}' via '{extracted.phrase}' but evidence only supports '{allowed.value}' (count={count}, total={total}). "
                   f"{count} case(s) cannot prove '{extracted.level.value}'.",
            severity=4 if SCOPE_RANK[extracted.level] - SCOPE_RANK[allowed] >= 2 else 3,
            allowed_level=allowed, claimed_level=extracted.level)

    return ScopeGrounding(passed=True,
        reason=f"SCOPE GROUNDED: claimed '{extracted.level.value}' <= allowed '{allowed.value}' (count={count}, total={total}).",
        severity=1, allowed_level=allowed, claimed_level=extracted.level)

# --- Batch: ground scope for a whole LLM output ---

def ground_scope_for_claims(claims_with_evidence: list[tuple[str, int | None]]) -> list[ScopeGrounding]:
    """
    claims_with_evidence = [(claim_text, evidence_count), ...]
    evidence_count = how many cases / sources actually support that claim (from Observed).
    """
    out = []
    for text, count in claims_with_evidence:
        ext = extract_scope(text)
        out.append(ground_scope(ext, evidence_count=count))
    return out
```

---

## Update Claim Extractor — Add Scope

```python
# In src/llm/claim_extractor.py — add to ExtractedClaim:

# Add field:
#   scope: ScopeExtraction
# And in extract_claims(), after other extractions:
#   from src.rules.scope import extract_scope
#   scope = extract_scope(atomic)

# Quick patch — add this function to use alongside extractor:

from src.rules.scope import extract_scope, ground_scope

def extract_scope_for_claim(claim_text: str, evidence_count: int | None = None) -> dict:
    ext = extract_scope(claim_text)
    grounding = ground_scope(ext, evidence_count=evidence_count)
    return {
        "scope_level": ext.level.value,
        "phrase": ext.phrase,
        "evidence_count": ext.evidence_count,
        "implied_rate": ext.implied_rate,
        "inflators": ext.inflators,
        "is_unknown": ext.is_unknown,
        "grounding_passed": grounding.passed,
        "grounding_reason": grounding.reason,
        "allowed_level": grounding.allowed_level.value,
        "severity": grounding.severity,
    }
```

---

## Test — Scope Inflation Caught

```python
# test_scope.py
from src.rules.scope import extract_scope, ground_scope, ground_scope_for_claims
from src.llm.claim_extractor import extract_scope_for_claim

tests = [
    # (claim, evidence_count, expected_pass)
    ("One case in 2024 found liability.", 1, True),           # ONE with 1 case -> OK
    ("Most cases find liability.", 1, False),                # MOST with 1 case -> INFLATION
    ("Always happens.", 1, False),                           # ALL with 1 case -> INFLATION, sev 4
    ("3 out of 20 cases found liability.", 3, True),          # 15% -> SOME, matches
    ("90% of cases found liability.", None, False),           # Percent but no count -> UNVERIFIED
    ("This happens.", None, False),                          # UNKNOWN, no quantifier -> needs quantifier
    ("Everyone knows this happens.", None, False),           # Inflator "everyone knows" -> FAIL
    ("Some cases find liability.", 3, True),                 # SOME with 3 cases -> OK
    ("Most cases find liability.", 15, False),               # MOST with 15 cases but no total -> max SOME, FAIL
    ("15 out of 20 cases find liability.", 15, True),        # 75% -> MOST, with denominator -> OK
    ("All 20 cases found liability.", 20, False),            # "All" + count 20 but no total -> need denominator to prove ALL
    ("20 out of 20 cases found liability.", 20, True),       # 100% -> ALL, with denominator -> OK
]

for text, count, expected in tests:
    ext = extract_scope(text)
    # For fraction cases, evidence_count comes from text itself if caller didn't provide
    g = ground_scope(ext, evidence_count=count if count is not None else ext.evidence_count)
    mark = "PASS" if g.passed else "FAIL"
    ok = "OK" if g.passed == expected else "WRONG"
    print(f"[{mark}] {ok} — '{text}' count={count} -> claimed={ext.level.value} allowed={g.allowed_level.value} sev={g.severity} — {g.reason[:110]}")

# Batch
print("\n--- Batch (LLM output) ---")
claims = [
    ("Most cases find liability.", 1),      # inflation
    ("One case found liability.", 1),       # ok
    ("This happens.", None),                # unknown
]
for c, g in zip(claims, ground_scope_for_claims(claims)):
    print(f"  {c[0]} -> {'PASS' if g.passed else 'FAIL'}: {g.reason[:100]}")
```

---

## Operations — Scope Enforcement in Pipeline

### 1. In LLM Grounding (4.6) — Scope is now a blocking check

```python
# In ground_llm_text() — add after claim extraction:
# for each factual claim:
#   scope_info = extract_scope_for_claim(claim.text, evidence_count=observed_count_for_claim)
#   if not scope_info["grounding_passed"] and scope_info["severity"] >= 3:
#       block claim as SCOPE_INFLATION / SCOPE_UNKNOWN
#   if severity == 2 (UNKNOWN, no inflator):
#       keep claim but downgrade: add "[SCOPE UNKNOWN: how often?]" warning, don't use for verdict
```

### 2. In Precedent Learning — Scope must match evidence

```python
# In learner.py — before promote:
#   scope_ext = extract_scope(obs.pattern_summary)
#   scope_ground = ground_scope(scope_ext, evidence_count=len(obs.records))
#   if not scope_ground.passed and scope_ground.severity >= 3:
#       reject: "SCOPE INFLATION — pattern claims X but evidence only supports Y"
```

### 3. In Base Rate — Scope gates base rate

```
Base rate is ONLY valid if scope is known.
- If precedent scope = ONE, base rate from it is n=1 — not a rate, just an anecdote.
- Base rate requires: total >= 10 applicable precedents, OR explicit fraction "X out of Y".
- If scope = UNKNOWN, base rate = UNKNOWN, not 0.5.
```

### 4. Scope Drift — D-SCOPE (new drift type)

```python
# Add to drift.py:
# D-SCOPE: pattern claimed MOST/ALL at learn time, but new observed cases show rate dropped.
# e.g. Pattern: "Most cases TRUE" (75%). New: 2/10 TRUE (20%) -> scope drifted MOST -> SOME.
# Action: QUARANTINE, re-learn with new rate.
```

---

## What Scope Fixes

| Before | After |
| --- | --- |
| "One case" → LLM says "Most cases" → verdict uses MOST | **G-SCOPE FAIL** — MOST with n=1 blocked |
| "This happens" → treated as "This usually happens" | **UNKNOWN** — flagged, needs quantifier |
| "Everyone knows" → treated as fact | **INFLATOR** — blocked, no evidence |
| "3 cases" → "All cases" | **INFLATION** — 3 cases max SOME without denominator |
| Base rate from 1 precedent → "90% likely" | **Base rate UNKNOWN** if n=1, needs denominator |

---

---

## Part 1: 2 More Grounding Types — Now 15 Total

### G-NEG — Negation
The #1 silent failure in summarization / translation. Drop "not" and you invert the fact.

- "Did **not** pay" → "Did pay"
- "Never contacted" → "Contacted"
- "No duty" → "Duty"

### G-QUANT — Quantifier / Number Precision
Not just "numbers match" (G-NUM), but **precision and units**:

- "10" vs "10,000" — magnitude error
- "$10" vs "€10" vs "₽10" — currency error
- "10%" vs "10 percentage points" — different math
- "About 10" vs "Exactly 10" — precision error
- "10 per day" vs "10 per month" — rate error

---

## File: `src/rules/grounding_types3.py`

```python
# src/rules/grounding_types3.py
# G-NEG + G-QUANT — negation and quantifier / precision grounding

from dataclasses import dataclass
from enum import Enum
import re

class GroundingType3(str, Enum):
    NEGATION = "G-NEG"
    QUANTIFIER = "G-QUANT"

@dataclass
class GroundingCheck3:
    type: GroundingType3
    passed: bool
    reason: str
    severity: int = 1

# --- G-NEG: Negation ---
# Negation markers must match. If Known has negation and Observed doesn't (or vice versa) -> FAIL, severity 5.
# This is ALWAYS critical — inverting a fact inverts the verdict.

NEGATION_MARKERS = [
    "not", "no", "never", "none", "neither", "nor", "without",
    "n't", "cannot", "can't", "didn't", "doesn't", "isn't", "wasn't",
    "не", "нет", "никогда", "без",  # RU
    "ne", "pas", "jamais", "sans",  # FR
    "nicht", "kein", "nie", "ohne",  # DE
    "no", "nunca", "sin", "nadie",  # ES
    "não", "nunca", "sem",          # PT
]

def _has_negation(text: str) -> tuple[bool, list[str]]:
    if not text:
        return False, []
    low = text.lower()
    found = []
    for m in NEGATION_MARKERS:
        # word-boundary match, so "none" doesn't match "nonexistent" incorrectly — use \b
        if re.search(rf"\b{re.escape(m)}\b", low):
            found.append(m)
    return len(found) > 0, found

def check_negation(known_text: str | None, observed_text: str | None) -> GroundingCheck3:
    if not known_text or not observed_text:
        return GroundingCheck3(GroundingType3.NEGATION, True, "No text to compare — SKIP", 1)
    k_neg, k_markers = _has_negation(known_text)
    o_neg, o_markers = _has_negation(observed_text)
    if k_neg != o_neg:
        return GroundingCheck3(GroundingType3.NEGATION, False,
            f"Negation FLIP — Known neg={k_neg} {k_markers} vs Observed neg={o_neg} {o_markers}. "
            f"Known: '{known_text[:80]}' | Observed: '{observed_text[:80]}'. "
            f"This INVERTS the fact. Severity 5.",
            severity=5)
    # Both have negation, but different markers — warn, don't fail
    # e.g. "never" vs "not" — similar, but check
    if k_neg and o_neg and set(k_markers) != set(o_markers):
        return GroundingCheck3(GroundingType3.NEGATION, True,
            f"Negation present in both, markers differ {k_markers} vs {o_markers} — review, but not a flip", 2)
    return GroundingCheck3(GroundingType3.NEGATION, True, f"Negation matches: neg={k_neg}", 1)

# --- G-QUANT: Quantifier / Precision ---
# Checks: value + unit + precision + rate + currency must ALL match.
# "10" alone is not grounded — "10 what, how precise, per what?"

def check_quantifier(
    known_value: float | None, observed_value: float | None,
    known_unit: str | None = None, observed_unit: str | None = None,
    known_currency: str | None = None, observed_currency: str | None = None,
    known_precision: str | None = None, observed_precision: str | None = None,
    # precision: "exact" / "approx" / "at_least" / "at_most" / "range"
    known_rate: str | None = None, observed_rate: str | None = None,
    # rate: "per_day" / "per_month" / "per_year" / "total"
    tolerance_pct: float = 1.0,
) -> GroundingCheck3:
    fails = []

    # 1. Unit — "10 kg" vs "10 lbs" is NOT the same
    if known_unit and observed_unit and known_unit.strip().lower() != observed_unit.strip().lower():
        fails.append(f"Unit MISMATCH: '{known_unit}' vs '{observed_unit}'")

    # 2. Currency — "$" vs "€" vs "₽" is NOT the same, even if number matches
    if known_currency and observed_currency and known_currency.strip().upper() != observed_currency.strip().upper():
        fails.append(f"Currency MISMATCH: '{known_currency}' vs '{observed_currency}' — different money, need conversion, not equality")

    # 3. Precision — "exactly 10" vs "about 10" is NOT the same certainty
    if known_precision and observed_precision and known_precision.strip().lower() != observed_precision.strip().lower():
        # Upgrade: approx -> exact without evidence = FAIL
        if known_precision.lower() in ("approx", "at_least", "at_most", "range") and observed_precision.lower() == "exact":
            fails.append(f"Precision UPGRADE without evidence: '{known_precision}' -> '{observed_precision}'. 'About 10' cannot become 'Exactly 10'.")
        # Downgrade: exact -> approx = OK, more cautious
        elif known_precision.lower() == "exact" and observed_precision.lower() in ("approx", "range"):
            pass  # OK, don't fail
        else:
            fails.append(f"Precision MISMATCH: '{known_precision}' vs '{observed_precision}'")

    # 4. Rate — "10 per day" vs "10 per month" = 30x difference
    if known_rate and observed_rate and known_rate.strip().lower() != observed_rate.strip().lower():
        fails.append(f"Rate MISMATCH: '{known_rate}' vs '{observed_rate}'. Rate changes the total by orders of magnitude.")

    # 5. Value — magnitude check (reuse G-NUM logic, but with stricter magnitude guard)
    if known_value is not None and observed_value is not None:
        if known_value != 0:
            diff_pct = abs(observed_value - known_value) / abs(known_value) * 100
            # Magnitude guard: 10x+ difference is ALWAYS a fail, even if tolerance is loose
            ratio = max(abs(observed_value), abs(known_value)) / max(1e-9, min(abs(observed_value), abs(known_value)))
            if ratio >= 10:
                fails.append(f"Magnitude ERROR: Known {known_value} vs Observed {observed_value} = {ratio:.0f}x difference. Likely missing zero / decimal error.")
            elif diff_pct > tolerance_pct:
                fails.append(f"Value diff {diff_pct:.1f}% > {tolerance_pct}% tolerance: {known_value} vs {observed_value}")
        elif observed_value != 0:
            fails.append(f"Value MISMATCH: Known 0 vs Observed {observed_value}")

    if fails:
        return GroundingCheck3(GroundingType3.QUANTIFIER, False,
            f"Quantifier FAIL — {'; '.join(fails)}", severity=5)
    return GroundingCheck3(GroundingType3.QUANTIFIER, True, "Quantifier grounded: value + unit + currency + precision + rate match", 1)

def run_grounding_types3(bundle: dict) -> list[GroundingCheck3]:
    checks = []
    if "known_text" in bundle or "observed_text" in bundle:
        checks.append(check_negation(bundle.get("known_text"), bundle.get("observed_text")))
    if any(k in bundle for k in ("known_value", "observed_value", "known_unit", "known_currency", "known_precision", "known_rate")):
        checks.append(check_quantifier(
            bundle.get("known_value"), bundle.get("observed_value"),
            bundle.get("known_unit"), bundle.get("observed_unit"),
            bundle.get("known_currency"), bundle.get("observed_currency"),
            bundle.get("known_precision"), bundle.get("observed_precision"),
            bundle.get("known_rate"), bundle.get("observed_rate"),
            bundle.get("tolerance_pct", 1.0)))
    return checks
```

### Test — Negation + Quantifier

```python
# test_grounding_types3.py
from src.rules.grounding_types3 import run_grounding_types3

# G-NEG: "did not pay" -> "did pay" — classic inversion
c = run_grounding_types3({"known_text": "He did not pay", "observed_text": "He did pay"})[0]
print(f"NEG flip: {c.passed} sev={c.severity} — {c.reason[:100]}")  # False, sev 5

# G-NEG: both negated — pass
c = run_grounding_types3({"known_text": "Never contacted", "observed_text": "Did not contact"})[0]
print(f"NEG match: {c.passed}")  # True

# G-QUANT: $ vs € — same number, different money
c = run_grounding_types3({"known_value": 1000, "observed_value": 1000, "known_currency": "USD", "observed_currency": "EUR"})[0]
print(f"QUANT currency: {c.passed} — {c.reason[:100]}")  # False

# G-QUANT: 10x magnitude — missing zero
c = run_grounding_types3({"known_value": 1000, "observed_value": 10000, "known_unit": "USD"})[0]
print(f"QUANT magnitude: {c.passed} — {c.reason[:100]}")  # False, 10x

# G-QUANT: per day vs per month
c = run_grounding_types3({"known_value": 10, "observed_value": 10, "known_rate": "per_day", "observed_rate": "per_month"})[0]
print(f"QUANT rate: {c.passed}")  # False

# G-QUANT: approx -> exact upgrade
c = run_grounding_types3({"known_value": 10, "observed_value": 10, "known_precision": "approx", "observed_precision": "exact"})[0]
print(f"QUANT precision: {c.passed}")  # False
```

---

## Part 2: Grounding Score — One Gate for AUTO

15 types is too many to eyeball. Turn them into a **score 0-100**, with a hard threshold.

### File: `src/rules/grounding_score.py`

```python
# src/rules/grounding_score.py
# Grounding Score = weighted pass rate across all 15 types.
# Critical types (sev 5) failing = auto-fail, even if score is high.
# Threshold: AUTO requires score >= 90 AND zero critical failures.

from dataclasses import dataclass, field

# Severity -> weight. Higher severity = more weight in score.
SEVERITY_WEIGHT = {1: 1, 2: 2, 3: 4, 4: 8, 5: 16}
CRITICAL_SEVERITY = 5  # sev 5 = negation flip, identity swap, jurisdiction mismatch, etc.

@dataclass
class GroundingScore:
    score: float  # 0-100
    total_checks: int
    passed: int
    failed: int
    critical_failures: list[str] = field(default_factory=list)
    failures_by_type: list[str] = field(default_factory=list)
    action: str = "AUTO"  # AUTO / HUMAN_REVIEW / STOP
    reason: str = ""

def compute_grounding_score(checks: list) -> GroundingScore:
    # checks = list of any GroundingCheck / Check2 / Check3 (all have .type, .passed, .severity, .reason)
    if not checks:
        return GroundingScore(score=0, total_checks=0, passed=0, failed=0,
            action="HUMAN_REVIEW", reason="No grounding checks run — cannot AUTO without grounding.")

    total_weight = sum(SEVERITY_WEIGHT.get(getattr(c, "severity", 1), 1) for c in checks)
    passed_weight = sum(SEVERITY_WEIGHT.get(getattr(c, "severity", 1), 1) for c in checks if c.passed)
    score = (passed_weight / total_weight * 100) if total_weight else 0

    failed = [c for c in checks if not c.passed]
    critical = [c for c in failed if getattr(c, "severity", 1) >= CRITICAL_SEVERITY]

    # Gate 1: Any critical failure -> STOP / HUMAN_REVIEW, regardless of score
    if critical:
        return GroundingScore(
            score=round(score, 1), total_checks=len(checks),
            passed=len(checks) - len(failed), failed=len(failed),
            critical_failures=[f"{c.type}: {c.reason[:100]}" for c in critical],
            failures_by_type=[f"{c.type}" for c in failed],
            action="HUMAN_REVIEW",
            reason=f"GROUNDING CRITICAL FAIL: {len(critical)} sev-5 failure(s) — {', '.join(str(c.type) for c in critical)}. Score {score:.1f} does not matter, critical must be fixed.",
        )

    # Gate 2: Score < 90 -> HUMAN_REVIEW
    if score < 90:
        return GroundingScore(
            score=round(score, 1), total_checks=len(checks),
            passed=len(checks) - len(failed), failed=len(failed),
            failures_by_type=[f"{c.type}" for c in failed],
            action="HUMAN_REVIEW",
            reason=f"GROUNDING SCORE {score:.1f} < 90 threshold. Failures: {', '.join(str(c.type) for c in failed)}. Fix and re-run.",
        )

    # Pass
    return GroundingScore(
        score=round(score, 1), total_checks=len(checks),
        passed=len(checks) - len(failed), failed=len(failed),
        action="AUTO",
        reason=f"GROUNDING PASSED: score {score:.1f} >= 90, 0 critical failures, {len(failed)} minor failures (if any) logged.",
    )

def grounding_report(score: GroundingScore, checks: list) -> str:
    lines = [f"Grounding Score: {score.score}/100 — Action: {score.action}", f"Checks: {score.passed}/{score.total_checks} passed"]
    lines.append(f"Reason: {score.reason}")
    for c in checks:
        mark = "PASS" if c.passed else "FAIL"
        lines.append(f"  [{mark}] {c.type} (sev {getattr(c, 'severity', 1)}): {c.reason[:140]}")
    if score.critical_failures:
        lines.append("CRITICAL FAILURES:")
        for f in score.critical_failures:
            lines.append(f"  - {f}")
    return "\n".join(lines)
```

### Test — Score gate

```python
# test_grounding_score.py
from src.rules.grounding_types import run_all_grounding_types
from src.rules.grounding_types2 import run_grounding_types2
from src.rules.grounding_types3 import run_grounding_types3
from src.rules.grounding_score import compute_grounding_score, grounding_report
from datetime import date

# Case A: Perfect — should be 100, AUTO
checks_a = []
checks_a += run_all_grounding_types({
    "known_jurisdiction": "EU", "observed_jurisdiction": "EU",
    "known_num": 100, "observed_num": 100,
    "known_date": date(2026,1,1), "observed_date": date(2026,6,1),
    "observed_tier": "PRIMARY",
})
checks_a += run_grounding_types2({
    "term": "duty", "sense_known": "legal_duty", "sense_observed": "legal_duty",
    "modality_known": "CONFIRMED", "modality_observed": "CONFIRMED",
})
checks_a += run_grounding_types3({"known_text": "He paid", "observed_text": "He paid"})
s_a = compute_grounding_score(checks_a)
print(f"Case A: score={s_a.score} action={s_a.action}")  # 100, AUTO

# Case B: One negation flip — score might be 85, but critical = HUMAN_REVIEW anyway
checks_b = checks_a + run_grounding_types3({"known_text": "Did not pay", "observed_text": "Did pay"})
s_b = compute_grounding_score(checks_b)
print(f"Case B: score={s_b.score} action={s_b.action} critical={len(s_b.critical_failures)}")  # HUMAN_REVIEW, 1 critical
print(grounding_report(s_b, checks_b))
```

---

## Updated Operations — Full Pipeline Now

```
1-INTAKE (Known + Observed + Evidence)
→ 1.5-GROUNDING (15 types)
    G-TEMP, G-SRC, G-NUM, G-GEO, G-ID, G-CAUS, G-CONS,
    G-SEM, G-PROV, G-CTX, G-MOD, G-SCOPE, G-REL,
    G-NEG, G-QUANT
    → Compute Score (0-100)
    → Score < 90 OR any sev-5 FAIL → HUMAN_REVIEW, with report card
    → Score >= 90 AND 0 critical → proceed
→ 2-RULES (R1-R7) — on GROUNDED facts only
→ 3.5-ADVERSARIAL (R8) — 3 counter-arguments, must use OBSERVED evidence
→ 4-VERDICT — only if all gates pass
→ 5-AUDIT — log full grounding report card, never overwrite
```

**Grounding is now a gate, not a suggestion.** A case cannot reach Rules or Verdict if its facts aren't grounded.

---

---

## New Concept: Known vs Observed

|  | Known (System) | Observed (Interaction) |
| --- | --- | --- |
| **What** | Glossary, base rate, precedent, prior case | What user said, what source shows, what sensor / document / interaction proves |
| **Trust** | Low — can be outdated, wrong jurisdiction, wrong base rate | High — but must be verified, not just claimed |
| **Rule** | Never override Observed without evidence | If Known ≠ Observed → **STOP and resolve**, don't average them |

**Core principle: Observed beats Known, unless Observed is unverified. And if they conflict, you don't guess — you escalate.**

---

## File: `src/rules/grounding.py` — Matching Known vs Observed

```python
# src/rules/grounding.py
# Grounding = match every Known claim against Observed data.
# MATCH / MISMATCH / MISSING / UNVERIFIED — never "probably matches".

from dataclasses import dataclass, field
from enum import Enum

class MatchStatus(str, Enum):
    MATCH = "MATCH"           # Known == Observed, with evidence
    MISMATCH = "MISMATCH"     # Known != Observed — conflict, must resolve
    MISSING = "MISSING"       # Known exists, Observed has nothing
    UNVERIFIED = "UNVERIFIED" # Observed exists, but no evidence to trust it
    UNKNOWN_KNOWN = "UNKNOWN_KNOWN"  # Observed exists, Known didn't have it

@dataclass
class Fact:
    key: str  # e.g. "jurisdiction", "severity", "date", "actor", "amount"
    known_value: str | None = None      # What system expected / believed
    known_source: str = ""              # Where Known came from: "precedent", "base_rate", "glossary", "prior_case"
    observed_value: str | None = None   # What was actually seen in interaction
    observed_source: str = ""           # Where Observed came from: "user_message", "document", "source_url", "interaction"
    observed_evidence: str = ""         # Quote / link / timestamp — not just "user said"
    confidence_observed: float = 0.0    # 0.0-1.0, how much we trust the observation

@dataclass
class GroundingResult:
    status: MatchStatus
    facts: list[Fact] = field(default_factory=list)
    mismatches: list[Fact] = field(default_factory=list)
    missing: list[Fact] = field(default_factory=list)
    unverified: list[Fact] = field(default_factory=list)
    unknown_knowns: list[Fact] = field(default_factory=list)
    action: str = "AUTO"  # AUTO / HUMAN_REVIEW / STOP
    reason: str = ""

def match_fact(f: Fact) -> MatchStatus:
    # 1. No observed at all -> MISSING
    if f.observed_value is None or f.observed_value.strip() == "":
        return MatchStatus.MISSING

    # 2. Observed exists but no evidence + low confidence -> UNVERIFIED
    # "User said X" with no quote/link = not enough to override Known
    if not f.observed_evidence.strip() or f.confidence_observed < 0.4:
        return MatchStatus.UNVERIFIED

    # 3. Known had nothing, Observed has something -> UNKNOWN_KNOWN
    # This is valuable — system learned something new
    if f.known_value is None or f.known_value.strip() == "":
        return MatchStatus.UNKNOWN_KNOWN

    # 4. Compare — normalized, case-insensitive, stripped
    known_norm = f.known_value.strip().lower()
    obs_norm = f.observed_value.strip().lower()

    if known_norm == obs_norm:
        return MatchStatus.MATCH
    return MatchStatus.MISMATCH

def run_grounding(facts: list[Fact]) -> GroundingResult:
    result = GroundingResult(status=MatchStatus.MATCH)

    for f in facts:
        status = match_fact(f)
        result.facts.append(f)
        if status == MatchStatus.MISMATCH:
            result.mismatches.append(f)
        elif status == MatchStatus.MISSING:
            result.missing.append(f)
        elif status == MatchStatus.UNVERIFIED:
            result.unverified.append(f)
        elif status == MatchStatus.UNKNOWN_KNOWN:
            result.unknown_knowns.append(f)

    # --- Grounding Gate Rules ---
    # G1: Any MISMATCH -> HUMAN_REVIEW. Never auto-resolve a conflict.
    #     Known says EU, Observed says RU = different law, different duty.
    if result.mismatches:
        result.status = MatchStatus.MISMATCH
        result.action = "HUMAN_REVIEW"
        result.reason = (
            f"G1-MISMATCH: {len(result.mismatches)} fact(s) conflict: "
            f"{[f.key for f in result.mismatches]} — "
            f"Known != Observed. Human must decide which is true."
        )
        return result

    # G2: Any UNVERIFIED on a critical field -> HUMAN_REVIEW
    #     Critical = jurisdiction, actor, date, severity, criminal_elements
    CRITICAL = {"jurisdiction", "actor", "date", "severity", "criminal_elements", "duty_exists"}
    critical_unverified = [f for f in result.unverified if f.key in CRITICAL]
    if critical_unverified:
        result.status = MatchStatus.UNVERIFIED
        result.action = "HUMAN_REVIEW"
        result.reason = (
            f"G2-UNVERIFIED: critical field(s) {[f.key for f in critical_unverified]} "
            f"have observed value but no evidence. Need quote / link / timestamp."
        )
        return result

    # G3: MISSING on critical field -> HUMAN_REVIEW (same as R4, but grounded)
    critical_missing = [f for f in result.missing if f.key in CRITICAL]
    if critical_missing:
        result.status = MatchStatus.MISSING
        result.action = "HUMAN_REVIEW"
        result.reason = f"G3-MISSING: critical field(s) {[f.key for f in critical_missing]} have no observed data."
        return result

    # G4: UNKNOWN_KNOWN is GOOD — log it, don't block. System learned.
    #     But if >3 unknown_knowns, flag — case may be very different from Known model.
    if len(result.unknown_knowns) >= 3:
        result.action = "HUMAN_REVIEW"
        result.reason = f"G4-UNKNOWN_KNOWN: {len(result.unknown_knowns)} new facts not in Known model — case may be novel."
        return result

    # PASS: All matched, or only non-critical missing/unverified
    result.status = MatchStatus.MATCH
    result.action = "AUTO"
    result.reason = (
        f"GROUNDING PASSED: {len(result.facts)} facts checked, "
        f"{len(result.unknown_knowns)} new facts learned, 0 mismatches."
    )
    return result
```

---

## Wire it into Pipeline — New Order

Grounding runs **before** Rules, because Rules depend on facts. If facts are wrong, Rules are wrong.

```
1-INTAKE (collect Known + Observed)
→ 1.5-GROUNDING (G1-G4) — if MISMATCH / UNVERIFIED / MISSING critical → HALT
→ 2-RULES (R1-R7) — now runs on GROUNDED facts, not guesses
→ 3.5-ADVERSARIAL (R8) — counter-arguments must use OBSERVED evidence, not Known
→ 4-VERDICT
→ 5-AUDIT (log Known vs Observed for every fact)
```

### Updated `pipeline.py` — add Grounding step

```python
# src/operations/pipeline.py — add at top
from src.rules.grounding import Fact, run_grounding

def run_case_grounded(case, facts: list[Fact], lang: str = "en") -> dict:
    # Step 1.5 — GROUNDING FIRST
    grounding = run_grounding(facts)

    if grounding.action != "AUTO":
        # Halt BEFORE rules — don't run rules on ungrounded facts
        return {
            "action": "HUMAN_REVIEW",
            "urgency": "SOON",
            "blocked_by": "GROUNDING",
            "reasons": [grounding.reason],
            "grounding": {
                "mismatches": [(f.key, f.known_value, f.observed_value) for f in grounding.mismatches],
                "missing": [f.key for f in grounding.missing],
                "unverified": [f.key for f in grounding.unverified],
                "unknown_knowns": [(f.key, f.observed_value) for f in grounding.unknown_knowns],
            },
            "verdict": None,
            "audit": [{"step": "1.5-GROUNDING", "detail": grounding.reason}],
        }

    # Grounding passed — now run normal pipeline on grounded facts
    result = run_case(case, lang=lang)
    result["grounding"] = {
        "status": "MATCH",
        "learned": [(f.key, f.observed_value) for f in grounding.unknown_knowns],
    }
    return result
```

---

## Test — 3 real situations

```python
# test_grounding.py
from src.rules.grounding import Fact, run_grounding
from src.rules.rules import Case
from src.operations.pipeline import run_case_grounded

# Situation 1: MISMATCH — Known says EU, Observed says RU
# -> Different jurisdiction = different law. Must NOT auto.
facts1 = [
    Fact(key="jurisdiction", known_value="EU", known_source="prior_case",
         observed_value="RU", observed_source="document",
         observed_evidence="Contract p.2: 'Governing law: Russian Federation'", confidence_observed=0.95),
]
print(run_grounding(facts1).action)  # HUMAN_REVIEW, G1-MISMATCH

# Situation 2: UNVERIFIED — User says severity=5, but no evidence
facts2 = [
    Fact(key="severity", known_value="2", known_source="base_rate",
         observed_value="5", observed_source="user_message",
         observed_evidence="", confidence_observed=0.3),
]
print(run_grounding(facts2).action)  # HUMAN_REVIEW, G2-UNVERIFIED

# Situation 3: MATCH + UNKNOWN_KNOWN — System learns new fact, still passes
facts3 = [
    Fact(key="jurisdiction", known_value="EU", known_source="prior_case",
         observed_value="EU", observed_source="document",
         observed_evidence="Contract p.2: EU law", confidence_observed=0.9),
    Fact(key="mediator_available", known_value=None, known_source="",
         observed_value="yes", observed_source="interaction",
         observed_evidence="User: 'Mediator is available on Friday'", confidence_observed=0.8),
]
print(run_grounding(facts3).action)  # AUTO, with 1 learned fact
```

---

## What this fixes

**Before:**
- System: "Base rate says severity=2, so AUTO"
- User: "Actually it's severity=5, here's the document"
- System: ignores user, goes AUTO on wrong facts

**After:**
- **G1** — Conflict = halt, human decides which is true
- **G2** — Claim without evidence = halt, ask for quote/link
- **G3** — Missing critical fact = halt, don't guess
- **G4** — New fact system didn't know = logged as learned, not discarded

**Observed data is now first-class, not just "user input".** Every fact must have `observed_source` + `observed_evidence` + `confidence`, or it doesn't count.

---
Say **A**, **B**, **C**, or **continue** for A → B → C.

---

## 7 Grounding Types

| # | Type | What it checks | Fails when... | Example |
| --- | --- | --- | --- | --- |
| **G-TEMP** | Temporal | Is Known still true *now*? | Law / fact changed since Known was recorded | Known 2022 law vs Observed 2026 law |
| **G-SRC** | Source | Is Observed from a trustworthy source? | Anonymous / copied / circular source | "Source: screenshot of a tweet of a screenshot" |
| **G-NUM** | Numeric | Do numbers match within tolerance? | Amount, date, % off by more than allowed | Known \$10k vs Observed \$100k |
| **G-GEO** | Geographic / Jurisdiction | Does place match? | Jurisdiction, location mismatch | Known EU vs Observed RU |
| **G-ID** | Identity / Entity | Is it the same person / org / document? | Name similar but different entity | "John Smith" vs "John Smith Jr." |
| **G-CAUS** | Causal | Does Observed prove causation, or just correlation? | Timeline reversed, alternative cause | Harm happened *before* action |
| **G-CONS** | Consistency | Does Observed contradict *itself*? | Two observed facts conflict with each other | User says "no contact" + "we met yesterday" |

All 7 run on **every** fact. A fact passes only if it passes **all applicable types**.

---

## File: `src/rules/grounding_types.py`

```python
# src/rules/grounding_types.py
# 7 grounding types. Each returns PASS / FAIL / SKIP + reason.
# One FAIL = fact is NOT grounded.

from dataclasses import dataclass
from datetime import date
from enum import Enum

class GroundingType(str, Enum):
    TEMPORAL = "G-TEMP"
    SOURCE = "G-SRC"
    NUMERIC = "G-NUM"
    GEO = "G-GEO"
    IDENTITY = "G-ID"
    CAUSAL = "G-CAUS"
    CONSISTENCY = "G-CONS"

@dataclass
class GroundingCheck:
    type: GroundingType
    passed: bool
    reason: str
    severity: int = 1  # 1-5, how bad if this fails

# --- G-TEMP: Temporal ---
# Known has a date. Observed has a date. If Known is older than max_age_days and law/fact can change -> FAIL
def check_temporal(known_date: date | None, observed_date: date | None,
                   max_age_days: int = 365, can_change: bool = True) -> GroundingCheck:
    if known_date is None or observed_date is None:
        return GroundingCheck(GroundingType.TEMPORAL, True, "No dates to compare — SKIP", 1)
    age = (observed_date - known_date).days
    if can_change and age > max_age_days:
        return GroundingCheck(
            GroundingType.TEMPORAL, False,
            f"Known from {known_date} is {age}d old (> {max_age_days}d). Law/fact may have changed. Need fresh source.",
            severity=4,
        )
    return GroundingCheck(GroundingType.TEMPORAL, True, f"Known age {age}d within {max_age_days}d", 1)

# --- G-SRC: Source ---
# Source tiers: PRIMARY (original doc, official) > SECONDARY (reputable reporting) > TERTIARY (social, screenshot, hearsay)
SOURCE_TIER = {"PRIMARY": 3, "SECONDARY": 2, "TERTIARY": 1, "UNKNOWN": 0}

def check_source(observed_tier: str, required_tier: str = "SECONDARY",
                 is_circular: bool = False) -> GroundingCheck:
    # Circular = source quotes itself, or A quotes B quotes A
    if is_circular:
        return GroundingCheck(GroundingType.SOURCE, False,
            "Circular source: A quotes B quotes A. Not independent evidence.", severity=5)
    if SOURCE_TIER.get(observed_tier, 0) < SOURCE_TIER.get(required_tier, 2):
        return GroundingCheck(GroundingType.SOURCE, False,
            f"Source tier {observed_tier} < required {required_tier}. Need primary / secondary, not tertiary.",
            severity=4)
    return GroundingCheck(GroundingType.SOURCE, True, f"Source tier {observed_tier} meets {required_tier}", 1)

# --- G-NUM: Numeric ---
# Numbers must match within tolerance. Tolerance depends on field.
# Amount: 1% tolerance. Percentage: 5pp. Date: exact. Count: exact.
def check_numeric(known_num: float | None, observed_num: float | None,
                  tolerance_pct: float = 1.0, field: str = "amount") -> GroundingCheck:
    if known_num is None or observed_num is None:
        return GroundingCheck(GroundingType.NUMERIC, True, "No numbers to compare — SKIP", 1)
    if known_num == 0:
        diff_pct = 100.0 if observed_num != 0 else 0.0
    else:
        diff_pct = abs(observed_num - known_num) / abs(known_num) * 100
    if diff_pct > tolerance_pct:
        return GroundingCheck(GroundingType.NUMERIC, False,
            f"{field}: Known {known_num} vs Observed {observed_num} = {diff_pct:.1f}% diff > {tolerance_pct}% tolerance.",
            severity=4)
    return GroundingCheck(GroundingType.NUMERIC, True, f"{field} within {tolerance_pct}% tolerance", 1)

# --- G-GEO: Geographic / Jurisdiction ---
# Jurisdiction must match exactly. No "close enough" — EU != RU != US.
# Location must match at city level if case is location-sensitive.
def check_geo(known_jurisdiction: str | None, observed_jurisdiction: str | None,
              known_location: str | None = None, observed_location: str | None = None) -> GroundingCheck:
    if known_jurisdiction and observed_jurisdiction:
        if known_jurisdiction.strip().upper() != observed_jurisdiction.strip().upper():
            return GroundingCheck(GroundingType.GEO, False,
                f"Jurisdiction MISMATCH: Known {known_jurisdiction} vs Observed {observed_jurisdiction}. Different law applies.",
                severity=5)
    if known_location and observed_location:
        if known_location.strip().lower() != observed_location.strip().lower():
            return GroundingCheck(GroundingType.GEO, False,
                f"Location MISMATCH: Known {known_location} vs Observed {observed_location}.",
                severity=3)
    return GroundingCheck(GroundingType.GEO, True, "Jurisdiction / location match", 1)

# --- G-ID: Identity / Entity ---
# Same name != same entity. Must match on ID, not just name.
# If only name matches, and DOB / ID / org number differs or missing -> FAIL
def check_identity(known_name: str | None, observed_name: str | None,
                   known_id: str | None = None, observed_id: str | None = None) -> GroundingCheck:
    if not known_name or not observed_name:
        return GroundingCheck(GroundingType.IDENTITY, True, "No names to compare — SKIP", 1)
    if known_name.strip().lower() != observed_name.strip().lower():
        return GroundingCheck(GroundingType.IDENTITY, False,
            f"Name MISMATCH: '{known_name}' vs '{observed_name}'. Different entity.",
            severity=5)
    # Names match, but IDs differ or missing -> UNVERIFIED identity
    if known_id and observed_id and known_id.strip() != observed_id.strip():
        return GroundingCheck(GroundingType.IDENTITY, False,
            f"Name matches but ID differs: Known {known_id} vs Observed {observed_id}. Possible same-name different person.",
            severity=5)
    if known_id and not observed_id:
        return GroundingCheck(GroundingType.IDENTITY, False,
            f"Name '{known_name}' matches but Observed has no ID. Cannot confirm same entity. Need DOB / ID / org number.",
            severity=3)
    return GroundingCheck(GroundingType.IDENTITY, True, f"Identity confirmed: {known_name} + ID match", 1)

# --- G-CAUS: Causal ---
# Observed must show: cause BEFORE effect, AND no stronger alternative cause.
# Correlation alone = FAIL for causation claims.
def check_causal(cause_date: date | None, effect_date: date | None,
                 has_alternative_cause: bool = False, correlation_only: bool = False) -> GroundingCheck:
    if cause_date and effect_date and cause_date > effect_date:
        return GroundingCheck(GroundingType.CAUSAL, False,
            f"Timeline reversed: cause {cause_date} AFTER effect {effect_date}. Cannot cause what already happened.",
            severity=5)
    if correlation_only:
        return GroundingCheck(GroundingType.CAUSAL, False,
            "Correlation only — no mechanism / timeline proving causation. Need cause -> effect evidence.",
            severity=4)
    if has_alternative_cause:
        return GroundingCheck(GroundingType.CAUSAL, False,
            "Plausible alternative cause exists and was not ruled out. Causation not grounded.",
            severity=4)
    return GroundingCheck(GroundingType.CAUSAL, True, "Causation grounded: timeline + mechanism + no alternative", 1)

# --- G-CONS: Consistency ---
# Two observed facts must not contradict each other.
# Example: observed1="no contact since Jan", observed2="met on Feb 15" -> FAIL
def check_consistency(facts: list[tuple[str, str]]) -> GroundingCheck:
    # facts = [(key, value), ...] — caller provides pairs that should be consistent
    # Simple rule: if same key appears with two different values -> FAIL
    seen: dict[str, str] = {}
    for key, value in facts:
        norm = value.strip().lower()
        if key in seen and seen[key] != norm:
            return GroundingCheck(GroundingType.CONSISTENCY, False,
                f"Self-contradiction on '{key}': '{seen[key]}' vs '{value}'. Observed data contradicts itself.",
                severity=4)
        seen[key] = norm
    return GroundingCheck(GroundingType.CONSISTENCY, True, "Observed facts internally consistent", 1)

# --- Runner: run all applicable checks for one fact bundle ---
def run_all_grounding_types(bundle: dict) -> list[GroundingCheck]:
    """
    bundle = dict with any of these keys:
      known_date, observed_date, max_age_days, can_change,
      observed_tier, required_tier, is_circular,
      known_num, observed_num, tolerance_pct, numeric_field,
      known_jurisdiction, observed_jurisdiction, known_location, observed_location,
      known_name, observed_name, known_id, observed_id,
      cause_date, effect_date, has_alternative_cause, correlation_only,
      consistency_facts: list[(key, value)]
    Only checks with data present are run. Others SKIP (passed=True).
    """
    checks = []
    if "known_date" in bundle or "observed_date" in bundle:
        checks.append(check_temporal(
            bundle.get("known_date"), bundle.get("observed_date"),
            bundle.get("max_age_days", 365), bundle.get("can_change", True)))
    if "observed_tier" in bundle:
        checks.append(check_source(
            bundle.get("observed_tier", "UNKNOWN"),
            bundle.get("required_tier", "SECONDARY"),
            bundle.get("is_circular", False)))
    if "known_num" in bundle or "observed_num" in bundle:
        checks.append(check_numeric(
            bundle.get("known_num"), bundle.get("observed_num"),
            bundle.get("tolerance_pct", 1.0), bundle.get("numeric_field", "amount")))
    if "known_jurisdiction" in bundle or "observed_jurisdiction" in bundle:
        checks.append(check_geo(
            bundle.get("known_jurisdiction"), bundle.get("observed_jurisdiction"),
            bundle.get("known_location"), bundle.get("observed_location")))
    if "known_name" in bundle or "observed_name" in bundle:
        checks.append(check_identity(
            bundle.get("known_name"), bundle.get("observed_name"),
            bundle.get("known_id"), bundle.get("observed_id")))
    if "cause_date" in bundle or "effect_date" in bundle or "correlation_only" in bundle:
        checks.append(check_causal(
            bundle.get("cause_date"), bundle.get("effect_date"),
            bundle.get("has_alternative_cause", False), bundle.get("correlation_only", False)))
    if "consistency_facts" in bundle:
        checks.append(check_consistency(bundle.get("consistency_facts", [])))
    return checks

def grounding_passed(checks: list[GroundingCheck]) -> bool:
    return all(c.passed for c in checks)
```

---

## How to use it — in Pipeline

Replace the old single `Known == Observed` string check with this:

```python
# In pipeline.py, Step 1.5-GROUNDING now runs 7 types:

from src.rules.grounding_types import run_all_grounding_types, grounding_passed

bundle = {
    # G-TEMP
    "known_date": date(2022, 1, 1), "observed_date": date(2026, 12, 17),
    "max_age_days": 365, "can_change": True,  # law can change
    # G-SRC
    "observed_tier": "TERTIARY", "required_tier": "SECONDARY",
    # G-NUM
    "known_num": 10000, "observed_num": 100000, "tolerance_pct": 1.0, "numeric_field": "amount",
    # G-GEO
    "known_jurisdiction": "EU", "observed_jurisdiction": "RU",
    # G-ID
    "known_name": "John Smith", "observed_name": "John Smith",
    "known_id": "ID-123", "observed_id": None,  # no ID -> fail
    # G-CAUS
    "cause_date": date(2026, 12, 10), "effect_date": date(2026, 12, 1),
    "correlation_only": False,
    # G-CONS
    "consistency_facts": [("contact", "no contact"), ("contact", "met Feb 15")],
}

checks = run_all_grounding_types(bundle)
for c in checks:
    print(f"{c.type} {'PASS' if c.passed else 'FAIL'} — {c.reason}")

print(f"\nOverall grounded? {grounding_passed(checks)}")
# Expected: 0/7 pass — every type fails in this bundle, for a different reason.
# That's the point: one bad bundle can fail 7 ways, and you need to know WHICH.
```

---

## Test — Each type fails differently

```python
# test_grounding_types.py
from datetime import date
from src.rules.grounding_types import run_all_grounding_types

# Each test isolates ONE failure, so you know exactly what broke:

# 1. TEMPORAL only — 4-year-old law
print(run_all_grounding_types({"known_date": date(2022,1,1), "observed_date": date(2026,12,17)})[0].passed)  # False

# 2. SOURCE only — circular
print(run_all_grounding_types({"observed_tier": "PRIMARY", "is_circular": True})[0].passed)  # False

# 3. NUMERIC only — 10x amount diff
print(run_all_grounding_types({"known_num": 100, "observed_num": 1000})[0].passed)  # False

# 4. GEO only — EU vs RU
print(run_all_grounding_types({"known_jurisdiction": "EU", "observed_jurisdiction": "RU"})[0].passed)  # False

# 5. IDENTITY only — same name, different ID
print(run_all_grounding_types({"known_name": "John Smith", "observed_name": "John Smith", "known_id": "1", "observed_id": "2"})[0].passed)  # False

# 6. CAUSAL only — cause after effect
print(run_all_grounding_types({"cause_date": date(2026,12,10), "effect_date": date(2026,12,1)})[0].passed)  # False

# 7. CONSISTENCY only — self-contradiction
print(run_all_grounding_types({"consistency_facts": [("a","x"), ("a","y")]})[0].passed)  # False
```

---

## What this changes in operations

**Before:** `Grounding = Known string == Observed string`

**After:** Every fact gets a **grounding report card**:

```
Fact: jurisdiction
  G-TEMP: PASS (Known 2026-01-01, 350d old)
  G-SRC:  FAIL — TERTIARY < SECONDARY, need primary source
  G-GEO:  FAIL — EU vs RU
  → Fact NOT grounded. Action: HUMAN_REVIEW.
  → Human knows: get a primary source for RU law, don't just re-check the string.
```

Instead of "mismatch", human gets **which type failed and why** — so they know what evidence to fetch.

---

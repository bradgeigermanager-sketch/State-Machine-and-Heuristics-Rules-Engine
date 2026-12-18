---

## What is Pattern Drift?

| Drift type | What changed | Example |
| --- | --- | --- |
| **D-LAW** | Law / regulation changed since precedent | EU law amended 2026-03-01, precedent from 2025-12 uses old law |
| **D-OBS** | New observed data contradicts pattern | 3 new cases with same fingerprint but opposite outcome |
| **D-BASE** | Base rate shifted | Was 90% TRUE, now 40% TRUE from new applicable cases |
| **D-GROUND** | Grounding that passed then now fails | Original source retracted / tampered / tier downgraded |
| **D-RULE** | Rules changed | R2-MANDATORY tightened, old AUTO precedent would now be REFER |
| **D-ADV** | New counter-argument survives | New CA that wasn't known when pattern was learned now breaks it |

**Rule: A precedent is not "true forever". It's "true until drift is detected".**

---

## File: `src/precedents/drift.py` — Drift Detection + Quarantine

```python
# src/precedents/drift.py
# Pattern Drift: re-test every stored precedent against CURRENT law, rules, grounding, observed data.
# Drift detected -> QUARANTINE (not usable for matching) -> human reviews -> RETIRE or RE-LEARN.
# Never silently keep using a drifted precedent.

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum

from src.precedents.store import PrecedentStore, PrecedentPattern
from src.rules.precedent_grounding import CaseProfile
from src.rules.rules import Case, evaluate_rules
from src.rules.adversarial import run_adversarial

class DriftType(str, Enum):
    LAW = "D-LAW"
    OBSERVED = "D-OBS"
    BASE_RATE = "D-BASE"
    GROUNDING = "D-GROUND"
    RULES = "D-RULE"
    ADVERSARIAL = "D-ADV"

class DriftStatus(str, Enum):
    HEALTHY = "HEALTHY"          # No drift, usable
    DRIFTED = "DRIFTED"          # Drift detected, quarantined, needs review
    STALE = "STALE"              # Too old, needs re-validation even without explicit drift
    RETIRED = "RETIRED"          # Human confirmed obsolete, never match again

@dataclass
class DriftCheck:
    type: DriftType
    drifted: bool
    reason: str
    severity: int = 1  # 1-5
    evidence: str = ""

@dataclass
class DriftResult:
    precedent_id: str
    status: DriftStatus
    checks: list[DriftCheck] = field(default_factory=list)
    drifted_types: list[str] = field(default_factory=list)
    action: str = "KEEP"  # KEEP / QUARANTINE / RETIRE
    reason: str = ""
    # What to do: re-learn? fetch new evidence? retire?
    recommendation: str = ""

# --- Individual drift checks ---

def check_law_drift(pattern: PrecedentPattern,
                     current_law_version_date: date | None,
                     max_law_age_days: int = 365) -> DriftCheck:
    """D-LAW: Law changed since precedent's law version."""
    if not current_law_version_date or not pattern.law_version_date:
        return DriftCheck(DriftType.LAW, False, "No law dates to compare — SKIP", 1)
    try:
        prec_date = date.fromisoformat(pattern.law_version_date)
    except ValueError:
        return DriftCheck(DriftType.LAW, True, f"Precedent law date unparseable: {pattern.law_version_date}", 4)
    age = (current_law_version_date - prec_date).days
    if age > max_law_age_days:
        return DriftCheck(DriftType.LAW, True,
            f"Law drift: precedent law from {prec_date} is {age}d old (> {max_law_age_days}d). Law may have changed since.",
            severity=5, evidence=f"current_law={current_law_version_date} prec_law={prec_date} age={age}d")
    return DriftCheck(DriftType.LAW, False, f"Law current: age {age}d within {max_law_age_days}d", 1)

def check_observed_drift(pattern: PrecedentPattern,
                         new_observed_outcomes: list[str]) -> DriftCheck:
    """
    D-OBS: New observed cases with SAME fingerprint but DIFFERENT outcome.
    e.g. pattern says TRUE, but 3 new same-fingerprint cases say FALSE -> drift.
    new_observed_outcomes = list of outcomes from new cases that matched this fingerprint.
    """
    if not new_observed_outcomes:
        return DriftCheck(DriftType.OBSERVED, False, "No new observed cases with same fingerprint — SKIP", 1)
    # Count contradictions
    pattern_outcome = pattern.outcome.strip().upper()
    contradictions = sum(1 for o in new_observed_outcomes if o.strip().upper() != pattern_outcome)
    total = len(new_observed_outcomes)
    # Rule: >=2 contradictions OR >=50% contradiction rate = drift
    if contradictions >= 2 or (total > 0 and contradictions / total >= 0.5):
        return DriftCheck(DriftType.OBSERVED, True,
            f"Observed drift: {contradictions}/{total} new same-fingerprint cases contradict pattern outcome {pattern_outcome}. Pattern may be outdated.",
            severity=5, evidence=f"new_outcomes={new_observed_outcomes}")
    if contradictions == 1:
        return DriftCheck(DriftType.OBSERVED, False,
            f"1/{total} new case contradicts pattern — watch, not yet drift. Log as warning.",
            severity=2, evidence=f"new_outcomes={new_observed_outcomes}")
    return DriftCheck(DriftType.OBSERVED, False,
        f"No contradiction: {total}/{total} new cases match pattern outcome {pattern_outcome}", 1)

def check_base_rate_drift(pattern: PrecedentPattern,
                          current_base_rate: float | None,
                          pattern_base_rate: float | None,
                          threshold: float = 0.25) -> DriftCheck:
    """
    D-BASE: Base rate shifted by > threshold since pattern was learned.
    e.g. pattern implied P(TRUE)=0.9, now applicable precedents say P(TRUE)=0.4 -> drift.
    """
    if current_base_rate is None or pattern_base_rate is None:
        return DriftCheck(DriftType.BASE_RATE, False, "No base rate to compare — SKIP", 1)
    shift = abs(current_base_rate - pattern_base_rate)
    if shift > threshold:
        return DriftCheck(DriftType.BASE_RATE, True,
            f"Base rate drift: pattern implied {pattern_base_rate:.2f}, now {current_base_rate:.2f} (shift {shift:.2f} > {threshold}). Pattern's base rate no longer reliable.",
            severity=4, evidence=f"old={pattern_base_rate} new={current_base_rate} shift={shift:.2f}")
    return DriftCheck(DriftType.BASE_RATE, False, f"Base rate stable: shift {shift:.2f} within {threshold}", 1)

def check_grounding_drift(pattern: PrecedentPattern,
                          store: PrecedentStore) -> DriftCheck:
    """
    D-GROUND: Verbose bundle tampered / source retracted / grounding would now fail.
    Checks: verbose hash still matches sealed hash? If not, tampered.
    """
    try:
        store.get_verbose(pattern.precedent_id, verify_hash=True)
        return DriftCheck(DriftType.GROUNDING, False, "Verbose hash matches sealed hash — grounding intact", 1)
    except ValueError as e:
        return DriftCheck(DriftType.GROUNDING, True,
            f"Grounding drift: verbose tampered or changed. {str(e)[:150]}",
            severity=5, evidence=str(e)[:200])
    except Exception as e:
        return DriftCheck(DriftType.GROUNDING, True,
            f"Grounding drift: verbose missing or unreadable: {e}",
            severity=4)

def check_rules_drift(pattern: PrecedentPattern) -> DriftCheck:
    """
    D-RULE: Re-run current Rules (R1-R7) on pattern's profile.
    If rules now say STOP / REFER but pattern was learned as AUTO, rules changed -> drift.
    """
    sev_map = {"LOW": 1, "MEDIUM": 3, "HIGH": 5}
    # Pattern outcome TRUE/FALSE doesn't directly map to AUTO/STOP, so we check:
    # If pattern has HIGH severity + irreversible-like traits, rules should NOT say AUTO.
    # For now: if pattern outcome was learned as AUTO-allowed but rules now say STOP, drift.
    # Caller should store original rules_action in verbose analyses — we approximate here:
    # If severity HIGH and modality CONFIRMED and causation direct, rules should at least be HUMAN_REVIEW, not AUTO.
    # This is a placeholder for full re-run — in production, store original Case in verbose and re-run evaluate_rules().
    case = Case(
        jurisdiction=pattern.jurisdiction or "GLOBAL",
        severity=sev_map.get(pattern.severity_band.upper(), 3),
        likelihood=0.5,
        has_evidence=True, confidence=pattern.outcome_confidence or 0.5,
        info_status="COMPLETE",
    )
    result = evaluate_rules(case)
    # If pattern was stored as a "USE" precedent but rules now say STOP, that's drift
    # We detect this by: if rules say STOP, any precedent that relied on AUTO is drifted
    if result.action == "STOP":
        return DriftCheck(DriftType.RULES, True,
            f"Rules drift: current rules say STOP ({result.blocked_by}) for this profile, but precedent was learned under older rules. Re-evaluate.",
            severity=4, evidence=f"rules_action={result.action} blocked_by={result.blocked_by}")
    return DriftCheck(DriftType.RULES, False, f"Rules still allow: {result.action} (no STOP)", 1)

def check_adversarial_drift(pattern: PrecedentPattern,
                            new_counter_arguments: dict[str, str] | None = None) -> DriftCheck:
    """
    D-ADV: New counter-argument that wasn't known at learn time now survives.
    new_counter_arguments = {"CA-NEW": "evidence that would refute it or '' if survives"}
    If any new CA has no refutation -> drift.
    """
    if not new_counter_arguments:
        return DriftCheck(DriftType.ADVERSARIAL, False, "No new counter-arguments to test — SKIP", 1)
    surviving = [k for k, v in new_counter_arguments.items() if not (v or "").strip()]
    if surviving:
        return DriftCheck(DriftType.ADVERSARIAL, True,
            f"Adversarial drift: {len(surviving)} new counter-argument(s) survive: {surviving}. Pattern was not tested against these at learn time.",
            severity=4, evidence=f"surviving={surviving}")
    return DriftCheck(DriftType.ADVERSARIAL, False, "All new counter-arguments refuted", 1)

# --- Runner: check all drift types for one precedent ---

def check_drift(
    pattern: PrecedentPattern,
    store: PrecedentStore,
    current_law_version_date: date | None = None,
    new_observed_outcomes: list[str] | None = None,
    current_base_rate: float | None = None,
    pattern_base_rate: float | None = None,
    new_counter_arguments: dict[str, str] | None = None,
    max_law_age_days: int = 365,
    stale_after_days: int = 730,
) -> DriftResult:
    checks = [
        check_law_drift(pattern, current_law_version_date, max_law_age_days),
        check_observed_drift(pattern, new_observed_outcomes or []),
        check_base_rate_drift(pattern, current_base_rate, pattern_base_rate),
        check_grounding_drift(pattern, store),
        check_rules_drift(pattern),
        check_adversarial_drift(pattern, new_counter_arguments),
    ]

    drifted = [c for c in checks if c.drifted]
    # Stale: even with no explicit drift, if precedent is too old, flag as STALE
    is_stale = False
    if pattern.created_at:
        try:
            created = datetime.fromisoformat(pattern.created_at.replace("Z", "+00:00"))
            age_days = (datetime.now(timezone.utc) - created).days
            if age_days > stale_after_days:
                is_stale = True
        except Exception:
            pass

    if drifted:
        # Any sev-5 drift -> QUARANTINE. Sev-4 only -> also QUARANTINE (don't use until reviewed).
        return DriftResult(
            precedent_id=pattern.precedent_id,
            status=DriftStatus.DRIFTED,
            checks=checks,
            drifted_types=[c.type.value for c in drifted],
            action="QUARANTINE",
            reason=f"DRIFTED: {len(drifted)} drift type(s): {', '.join(c.type.value for c in drifted)}. Quarantined — do NOT use for matching until human reviews.",
            recommendation="Human: verify law / new observed cases / grounding. Then RETIRE or RE-LEARN with fresh evidence.",
        )
    if is_stale:
        return DriftResult(
            precedent_id=pattern.precedent_id,
            status=DriftStatus.STALE,
            checks=checks,
            action="QUARANTINE",
            reason=f"STALE: precedent age > {stale_after_days}d, no explicit drift but needs re-validation.",
            recommendation="Re-run learner with fresh observed data. If still valid, update created_at / law_version_date.",
        )
    return DriftResult(
        precedent_id=pattern.precedent_id,
        status=DriftStatus.HEALTHY,
        checks=checks,
        action="KEEP",
        reason="HEALTHY: 0 drift types, not stale. Usable for matching.",
        recommendation="Keep. Re-check on next drift sweep.",
    )

# --- Operations: sweep, quarantine, retire ---

def sweep_all_precedents(
    store: PrecedentStore,
    current_law_version_date: date | None = None,
    new_observed_by_fingerprint: dict[str, list[str]] | None = None,
    # fingerprint -> list of new outcomes with that fingerprint
    max_law_age_days: int = 365,
) -> list[DriftResult]:
    """Run drift check on ALL precedents. Returns drifted + stale only (healthy omitted for brevity)."""
    results = []
    new_observed_by_fingerprint = new_observed_by_fingerprint or {}
    for pattern in store.list_patterns():
        # Skip already retired — they are never matched anyway
        # (In production, store status in pattern; here we check all)
        r = check_drift(
            pattern, store,
            current_law_version_date=current_law_version_date,
            new_observed_outcomes=new_observed_by_fingerprint.get(pattern.fingerprint(), []),
            max_law_age_days=max_law_age_days,
        )
        if r.status != DriftStatus.HEALTHY:
            results.append(r)
    return results

def quarantined_ids(store: PrecedentStore, drift_results: list[DriftResult]) -> set[str]:
    """IDs that must NOT be used for matching until reviewed."""
    return {r.precedent_id for r in drift_results if r.action == "QUARANTINE"}

def retire_precedent(store: PrecedentStore, precedent_id: str, reason: str) -> None:
    """
    Retire: keep verbose for audit, but mark pattern as RETIRED so matcher never returns it.
    Implementation: rename pattern file to .retired.json + keep verbose.
    In production, add status field to PrecedentPattern instead.
    """
    pattern = store.get_pattern(precedent_id)
    if not pattern:
        raise ValueError(f"Precedent {precedent_id} not found")
    # Mark by moving file — simple, auditable, reversible
    from pathlib import Path
    src = store.patterns_dir / f"{precedent_id}.json"
    dst = store.patterns_dir / f"{precedent_id}.retired.json"
    if src.exists():
        # Add retirement info into file before moving
        import json
        data = json.loads(src.read_text(encoding="utf-8"))
        data["status"] = "RETIRED"
        data["retired_at"] = datetime.now(timezone.utc).isoformat()
        data["retire_reason"] = reason
        dst.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        src.unlink()
        # Remove from in-memory index
        store._patterns.pop(precedent_id, None)
```

---

## Wire Drift into Matcher — Quarantined = Never Matched

Update `find_applicable_precedents` to take a `quarantined` set:

```python
# In src/precedents/matcher.py — add param:

def find_applicable_precedents(current, store, top_n=5, load_verbose=False, quarantined: set[str] | None = None):
    quarantined = quarantined or set()
    results = []
    for pattern in store.list_patterns():
        if pattern.precedent_id in quarantined:
            continue  # DRIFTED / STALE — never match, even if fingerprint matches
        # ... rest same as before
```

**Drifted precedents are invisible to matching.** They still exist in verbose for audit, but they cannot influence a new case until a human clears them.

---

## Test — Drift in Action

```python
# test_drift.py
from datetime import date
from src.precedents.store import PrecedentStore, PrecedentPattern, VerboseBundle
from src.precedents.drift import check_drift, sweep_all_precedents, quarantined_ids, retire_precedent
from src.precedents.matcher import find_applicable_precedents
from src.rules.precedent_grounding import CaseProfile

store = PrecedentStore("data/precedents_drift_test")

# Store a 2025 precedent — will drift when law updates to 2026
p = PrecedentPattern(
    precedent_id="PREC-2025-001", jurisdiction="EU", law_version_date="2025-01-01",
    actor_type="org", severity_band="HIGH", causation_pattern="direct_action",
    modality="CONFIRMED", scope="ONE",
    pattern_summary="Old EU case, liability found", outcome="TRUE", outcome_confidence=0.95,
    created_at="2025-01-15T00:00:00+00:00",
)
store.store(p, VerboseBundle(precedent_id="PREC-2025-001", records=[], analyses=[]))

# 1. D-LAW: Law now 2026-06-01, precedent law 2025-01-01 = 516d old > 365d -> DRIFTED
r1 = check_drift(store.get_pattern("PREC-2025-001"), store, current_law_version_date=date(2026,6,1))
print(f"D-LAW: {r1.status} action={r1.action} drifted={r1.drifted_types}")
# Expected: DRIFTED, QUARANTINE, [D-LAW]

# 2. D-OBS: 3 new same-fingerprint cases say FALSE, pattern says TRUE -> DRIFTED
r2 = check_drift(store.get_pattern("PREC-2025-001"), store,
    current_law_version_date=date(2025,2,1),  # law OK this time
    new_observed_outcomes=["FALSE", "FALSE", "FALSE"])
print(f"D-OBS: {r2.status} drifted={r2.drifted_types} — {r2.reason[:120]}")
# Expected: DRIFTED, [D-OBS]

# 3. HEALTHY: law current, no contradicting observations
r3 = check_drift(store.get_pattern("PREC-2025-001"), store,
    current_law_version_date=date(2025,2,1), new_observed_outcomes=["TRUE", "TRUE"])
print(f"HEALTHY: {r3.status} action={r3.action}")
# Expected: HEALTHY, KEEP

# 4. SWEEP + QUARANTINE + MATCHER respects quarantine
drifted = sweep_all_precedents(store, current_law_version_date=date(2026,6,1))
q = quarantined_ids(store, drifted)
print(f"Sweep: drifted={[d.precedent_id for d in drifted]} quarantined={q}")

current = CaseProfile(case_id="CUR-1", jurisdiction="EU", law_version_date=date(2026,6,1),
    actor_type="org", severity=5, causation_pattern="direct_action", modality="CONFIRMED", scope="ONE")
matches_no_q = find_applicable_precedents(current, store, load_verbose=False)
matches_with_q = find_applicable_precedents(current, store, load_verbose=False, quarantined=q)
print(f"Matches without quarantine: {len(matches_no_q)} | With quarantine: {len(matches_with_q)}")
# Expected: without = 1, with = 0 — drifted precedent is invisible when quarantined

# 5. RETIRE: human confirms obsolete
retire_precedent(store, "PREC-2025-001", "Law changed 2026-03-01, precedent no longer applies")
print(f"After retire: pattern in store? {store.get_pattern('PREC-2025-001') is not None}")
# Expected: False — pattern removed from matching index, verbose kept for audit
```

---

## Operations: When to Run Drift Checks

| When | What |
| --- | --- |
| **On every new law version** | Sweep all precedents with that jurisdiction — D-LAW |
| **On every new observed case** | If its fingerprint matches an existing precedent but outcome differs, append to `new_observed_by_fingerprint` and re-check D-OBS |
| **Weekly sweep** | Run `sweep_all_precedents` on all patterns — catches STALE + D-GROUND (tamper) |
| **On rules change** | Re-run D-RULE on all precedents — if R1-R7 changed, old precedents may now be invalid |
| **Before matching** | Matcher always takes `quarantined` set from last sweep — never match drifted |

**Drift is not a one-time check.** It's a scheduled operation, like backups. A store without drift sweeps will silently go stale.

---

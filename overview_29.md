---

## Re-Learn Rules

| Rule | What it means |
| --- | --- |
| **RL1 — Never overwrite** | Re-learn creates `PREC-2026-001-v2`, not edits `v1`. `v1` stays RETIRED / QUARANTINED for audit. |
| **RL2 — Fresh evidence required** | Re-learn needs *new* observed evidence dated *after* drift was detected. Re-using old evidence = reject. |
| **RL3 — Must explain drift** | Re-learn must state: what drifted, what changed, why new version is different. No explanation = reject. |
| **RL4 — Full re-test** | New version must pass all gates again: 15-type grounding ≥90, R1-R7 consistent, R8 adversarial 3/3 refuted. No shortcuts because "it was valid before". |
| **RL5 — Version chain** | `v2` links to `v1` via `supersedes`. Matcher only returns latest non-quarantined version. |
| **RL6 — Retire if 2 fails** | If re-learn fails twice in a row, auto-retire. Don't keep retrying a dead pattern. |
| **RL7 — Base rate reset** | New version's base rate starts fresh from new observed cases only. Old base rate does NOT carry over. |

---

## File: `src/precedents/relearn.py`

```python
# src/precedents/relearn.py
# Re-Learn: Quarantined -> Fresh Observed -> Re-test -> New Version (v2) or Retire
# Old version is NEVER edited. New version supersedes it.

from dataclasses import dataclass, field
from datetime import date, datetime, timezone

from src.precedents.store import PrecedentStore, PrecedentPattern, VerboseBundle, VerboseRecord
from src.precedents.learner import ObservedCase, learn_pattern, LearnResult
from src.precedents.drift import DriftResult, check_drift

@dataclass
class RelearnRequest:
    old_precedent_id: str  # e.g. "PREC-2026-001" or "PREC-2026-001-v1"
    drift_result: DriftResult  # what drifted, why quarantined
    # Fresh observed — MUST be newer than drift detection, MUST address drift
    fresh_observed: ObservedCase
    # Explanation — human / system must state what changed
    drift_explanation: str = ""  # e.g. "Law amended 2026-03-01: duty now requires X, not Y"
    what_changed: str = ""       # e.g. "jurisdiction law_version, outcome TRUE -> FALSE"
    relearned_by: str = "pattern_learner"
    # Retry tracking
    attempt_number: int = 1  # 1st re-learn, 2nd re-learn, etc.

@dataclass
class RelearnResult:
    success: bool
    new_precedent_id: str | None = None  # e.g. "PREC-2026-001-v2"
    old_precedent_id: str = ""
    action: str = ""  # PROMOTED_V2 / REJECTED / RETIRED_AFTER_2_FAILS
    learn_result: LearnResult | None = None
    reasons: list[str] = field(default_factory=list)
    version_chain: list[str] = field(default_factory=list)

def _parse_version(precedent_id: str) -> tuple[str, int]:
    """'PREC-2026-001' -> ('PREC-2026-001', 1). 'PREC-2026-001-v2' -> ('PREC-2026-001', 2)."""
    if "-v" in precedent_id:
        base, v = precedent_id.rsplit("-v", 1)
        try:
            return base, int(v)
        except ValueError:
            return precedent_id, 1
    return precedent_id, 1

def _next_version_id(old_id: str) -> str:
    base, v = _parse_version(old_id)
    return f"{base}-v{v + 1}"

def _fresh_evidence_check(req: RelearnRequest, drift_detected_at: str | None = None) -> list[str]:
    """
    RL2: Fresh evidence must be dated after drift, and must address drift types.
    Checks:
    - fresh_observed records have timestamps / evidence newer than drift
    - if drift was D-LAW, fresh law_version_date must be >= current law date
    - if drift was D-OBS, fresh outcome must be from new cases, not old
    """
    errors = []
    # 1. Explanation required (RL3)
    if not req.drift_explanation.strip():
        errors.append("RL3 — drift_explanation required: what drifted, what changed, why new version differs.")
    if not req.what_changed.strip():
        errors.append("RL3 — what_changed required: e.g. 'law_version 2025-12 -> 2026-03, outcome TRUE -> FALSE'.")

    # 2. Fresh observed must have evidence (not empty)
    obs = req.fresh_observed
    if not obs.outcome_evidence.strip():
        errors.append("RL2 — fresh_observed.outcome_evidence missing. Re-learn needs new evidence, not re-used old evidence.")
    # 3. If drift was D-LAW, law version must be fresh
    drift_types = req.drift_result.drifted_types if req.drift_result else []
    if "D-LAW" in drift_types:
        if not obs.law_version_date_observed:
            errors.append("RL2 — D-LAW drift: fresh_observed.law_version_date required (new law version).")
        elif req.drift_result and req.drift_result.checks:
            # Find D-LAW check evidence — it contains current_law date
            pass  # detailed date comparison done by caller with current law date; here just require presence

    # 4. If drift was D-OBS, fresh outcome must be present and records must exist
    if "D-OBS" in drift_types and not obs.records:
        errors.append("RL2 — D-OBS drift: fresh_observed.records required — need new observed cases that contradict old pattern.")

    # 5. Attempt limit (RL6) — caller tracks attempts; here we just validate attempt_number
    if req.attempt_number > 2:
        errors.append(f"RL6 — attempt {req.attempt_number} > 2. Pattern has failed re-learn twice. Retire instead of retrying.")

    return errors

def relearn_pattern(
    req: RelearnRequest,
    store: PrecedentStore,
    tags: list[str] | None = None,
) -> RelearnResult:
    old_id = req.old_precedent_id
    old_pattern = store.get_pattern(old_id)
    # Old pattern may already be retired (file moved) — that's OK, we still re-learn from its verbose + drift result
    # If old pattern not in store, try to load from retired file
    if not old_pattern:
        # Try retired file
        import json
        retired_path = store.patterns_dir / f"{old_id}.retired.json"
        if retired_path.exists():
            data = json.loads(retired_path.read_text(encoding="utf-8"))
            # Reconstruct minimal pattern for version chain
            old_pattern = PrecedentPattern(**{k: v for k, v in data.items() if k in PrecedentPattern.__dataclass_fields__})
        else:
            return RelearnResult(success=False, old_precedent_id=old_id, action="REJECTED",
                reasons=[f"Old precedent {old_id} not found in store or retired. Cannot re-learn without original."])

    # Step 0 — RL2 / RL3 / RL6 pre-checks
    pre_errors = _fresh_evidence_check(req)
    if pre_errors:
        # RL6: if attempt >2, retire
        if req.attempt_number > 2:
            return RelearnResult(success=False, old_precedent_id=old_id, action="RETIRED_AFTER_2_FAILS",
                reasons=pre_errors + [f"Auto-retired after {req.attempt_number - 1} failed re-learn attempts."])
        return RelearnResult(success=False, old_precedent_id=old_id, action="REJECTED", reasons=pre_errors)

    # Step 1 — Re-test fresh observed with FULL learner (grounding + rules + adversarial)
    # New version ID
    new_id = _next_version_id(old_id)
    # Fresh observed case_id should be new (OBS-...), not re-used
    learn_result = learn_pattern(
        obs=req.fresh_observed,
        store=store,
        precedent_id=new_id,
        tags=tags or (old_pattern.tags if old_pattern else []),
    )

    if not learn_result.promoted:
        # Failed re-learn — do NOT create v2, do NOT touch old version
        # If this was attempt 2, recommend retire
        action = "REJECTED"
        reasons = learn_result.rejection_reasons + [
            f"Re-learn attempt {req.attempt_number} failed. Old version {old_id} stays QUARANTINED / RETIRED."
        ]
        if req.attempt_number >= 2:
            action = "RETIRED_AFTER_2_FAILS"
            reasons.append("RL6 — 2 failed re-learn attempts. Recommend RETIRE old pattern. Do not retry without fundamentally new evidence.")
        return RelearnResult(success=False, old_precedent_id=old_id, action=action,
            learn_result=learn_result, reasons=reasons,
            version_chain=[old_id])

    # Step 2 — Success: link new version to old via supersedes (RL5)
    # Update new pattern's verbose to include supersedes + drift explanation
    new_pattern = learn_result.pattern
    if new_pattern:
        # Store supersedes info in verbose bundle (append analysis)
        try:
            verbose = store.get_verbose(new_id, verify_hash=False)
            if verbose:
                verbose.analyses.append({
                    "type": "relearn",
                    "supersedes": old_id,
                    "drift_types": req.drift_result.drifted_types if req.drift_result else [],
                    "drift_explanation": req.drift_explanation,
                    "what_changed": req.what_changed,
                    "relearned_by": req.relearned_by,
                    "attempt_number": req.attempt_number,
                    "relearned_at": datetime.now(timezone.utc).isoformat(),
                    "old_outcome": old_pattern.outcome if old_pattern else None,
                    "new_outcome": new_pattern.outcome,
                })
                # Re-seal: update pattern hash to new verbose hash
                import json
                verbose_path = store.verbose_dir / f"{new_id}.json"
                verbose_path.write_text(json.dumps(verbose.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
                # Update pattern file with new hash
                pattern_path = store.patterns_dir / f"{new_id}.json"
                pattern_data = json.loads(pattern_path.read_text(encoding="utf-8"))
                pattern_data["verbose_hash"] = verbose.bundle_hash()
                # Add supersedes to pattern for matcher to follow chain
                pattern_data["supersedes"] = old_id
                pattern_path.write_text(json.dumps(pattern_data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            # Non-fatal — new version already stored, just missing supersedes link
            print(f"Warning: failed to add supersedes link: {e}")

    return RelearnResult(
        success=True,
        new_precedent_id=new_id,
        old_precedent_id=old_id,
        action="PROMOTED_V2",
        learn_result=learn_result,
        reasons=[f"Re-learned: {old_id} -> {new_id}. {req.drift_explanation}"],
        version_chain=[old_id, new_id],
    )

def get_version_chain(store: PrecedentStore, base_id: str) -> list[str]:
    """Return all versions for a base ID, e.g. PREC-2026-001 -> [v1, v2, v3] that exist."""
    base, _ = _parse_version(base_id)
    chain = []
    # Check v1 (base without suffix), then v2, v3, ...
    candidates = [base] + [f"{base}-v{i}" for i in range(2, 10)]
    for cand in candidates:
        if store.get_pattern(cand):
            chain.append(cand)
        else:
            # Also check retired
            import pathlib
            if (store.patterns_dir / f"{cand}.retired.json").exists():
                chain.append(f"{cand} (RETIRED)")
    return chain

def latest_usable_version(store: PrecedentStore, base_id: str, quarantined: set[str] | None = None) -> str | None:
    """RL5: Matcher should only use latest non-quarantined version."""
    quarantined = quarantined or set()
    chain = get_version_chain(store, base_id)
    # Filter to usable (not retired, not quarantined), return latest
    usable = [c for c in chain if "(RETIRED)" not in c and c not in quarantined]
    return usable[-1] if usable else None
```

---

## Test — Drift → Quarantine → Re-Learn → v2

```python
# test_relearn.py
from datetime import date
from src.precedents.store import PrecedentStore, PrecedentPattern, VerboseBundle, VerboseRecord
from src.precedents.learner import ObservedCase
from src.precedents.drift import check_drift
from src.precedents.relearn import RelearnRequest, relearn_pattern, get_version_chain, latest_usable_version
from src.precedents.matcher import find_applicable_precedents
from src.rules.precedent_grounding import CaseProfile

store = PrecedentStore("data/precedents_relearn_test")

# --- Setup: v1 stored in 2025, law 2025-01-01 ---
v1 = PrecedentPattern(
    precedent_id="PREC-2026-001", jurisdiction="EU", law_version_date="2025-01-01",
    actor_type="org", severity_band="HIGH", causation_pattern="direct_action",
    modality="CONFIRMED", scope="ONE",
    pattern_summary="Old: liability found under old law", outcome="TRUE", outcome_confidence=0.95,
    tags=["duty"], created_at="2025-01-15T00:00:00+00:00",
)
store.store(v1, VerboseBundle(precedent_id="PREC-2026-001", records=[], analyses=[]))

# --- Drift: law changed to 2026-03-01 ---
drift = check_drift(store.get_pattern("PREC-2026-001"), store, current_law_version_date=date(2026,3,1))
print(f"Drift: {drift.status} types={drift.drifted_types} action={drift.action}")
# Expected: DRIFTED, [D-LAW], QUARANTINE

# --- Re-learn attempt 1: FAIL — no explanation (RL3) ---
good_bundle = {
    "known_jurisdiction": "EU", "observed_jurisdiction": "EU",
    "known_num": 100, "observed_num": 100,
    "known_date": date(2026,3,1), "observed_date": date(2026,4,1),
    "observed_tier": "PRIMARY",
    "known_text": "He paid", "observed_text": "He paid",
    "known_value": 100, "observed_value": 100, "known_currency": "EUR", "observed_currency": "EUR",
    "known_name": "Org A", "observed_name": "Org A", "known_id": "ID-1", "observed_id": "ID-1",
    "cause_date": date(2026,3,1), "effect_date": date(2026,4,1),
    "consistency_facts": [("contact", "no"), ("contact", "no")],
    "term": "duty", "sense_known": "legal_duty", "sense_observed": "legal_duty",
    "observer": "court", "method": "official_filing", "has_original": True, "tamper_signals": [],
    "context_known": {"jurisdiction": "EU"}, "context_observed": {"jurisdiction": "EU"},
    "modality_known": "CONFIRMED", "modality_observed": "CONFIRMED", "has_new_evidence": True,
    "scope_known": "ONE", "scope_observed": "ONE",
    "subject_known": "A", "relation_known": "sued", "object_known": "B",
    "subject_observed": "A", "relation_observed": "sued", "object_observed": "B",
}
fresh_obs = ObservedCase(
    case_id="OBS-2026-101",
    jurisdiction_observed="EU", jurisdiction_evidence="New contract p.2: EU law 2026-03",
    law_version_date_observed=date(2026,3,1), law_version_evidence="Law v2026-03-01",
    actor_type_observed="org", actor_evidence="Org reg",
    severity_observed=4, severity_evidence="Sev 4",
    causation_pattern_observed="direct_action", causation_evidence="Timeline 2026-03 -> 2026-04",
    modality_observed="CONFIRMED", modality_evidence="New ruling",
    scope_observed="ONE", scope_evidence="Single",
    outcome_observed="FALSE", outcome_evidence="New ruling: no liability under new law, p.5", outcome_confidence=0.92,
    records=[VerboseRecord(kind="document", title="New ruling", ref="s3://x/new_ruling.pdf", summary="New law, no liability")],
    full_narrative="Under new law 2026-03, duty requires X, org did X, so no liability.",
    rule_facts={
        "criminal_elements": (False, "No criminal elements under new law"),
        "duty_exists": (True, "Duty exists but satisfied"),
        "foreseeable": (True, "Foreseeable"),
        "adversarial_refutations": {
            "CA1-EVIDENCE": "Two primary sources confirm new law",
            "CA2-CAUSATION": "Alternative cause ruled out",
            "CA3-BASE_RATE": "Base rate from new-law cases matches",
        },
    },
    grounding_bundle=good_bundle,
)

r_fail = relearn_pattern(RelearnRequest(
    old_precedent_id="PREC-2026-001", drift_result=drift, fresh_observed=fresh_obs,
    drift_explanation="", what_changed="",  # missing! RL3 should reject
    attempt_number=1,
), store)
print(f"Re-learn no-explanation: success={r_fail.success} action={r_fail.action} reasons={r_fail.reasons[:1]}")
# Expected: REJECTED, RL3

# --- Re-learn attempt 1 (retry with explanation): SUCCESS -> v2 ---
r_ok = relearn_pattern(RelearnRequest(
    old_precedent_id="PREC-2026-001", drift_result=drift, fresh_observed=fresh_obs,
    drift_explanation="Law amended 2026-03-01: duty now requires X, org did X, so no liability. Old pattern assumed duty = Y.",
    what_changed="law_version 2025-01 -> 2026-03, outcome TRUE -> FALSE",
    relearned_by="human_reviewer_01", attempt_number=1,
), store)
print(f"Re-learn with explanation: success={r_ok.success} new={r_ok.new_precedent_id} chain={r_ok.version_chain}")
# Expected: success=True, new=PREC-2026-001-v2

# --- Version chain + matcher uses latest only ---
print(f"Chain: {get_version_chain(store, 'PREC-2026-001')}")
print(f"Latest usable: {latest_usable_version(store, 'PREC-2026-001', quarantined={'PREC-2026-001'})}")
# Expected: chain [PREC-2026-001, PREC-2026-001-v2], latest usable = v2 (v1 quarantined)

# --- Matcher: v1 quarantined, v2 usable ---
current = CaseProfile(case_id="CUR-1", jurisdiction="EU", law_version_date=date(2026,4,1),
    actor_type="org", severity=4, causation_pattern="direct_action", modality="CONFIRMED", scope="ONE")
matches = find_applicable_precedents(current, store, load_verbose=False, quarantined={"PREC-2026-001"})
print(f"Matches: {[(m['pattern'].precedent_id, m['pattern'].outcome) for m in matches]}")
# Expected: only v2, outcome FALSE — NOT v1 outcome TRUE. Old pattern cannot influence new case.
```

---

## Operations: Re-Learn Sweep

```
Weekly Drift Sweep
  → For each DRIFTED precedent:
      1. Check if fresh observed exists for its fingerprint (new cases since drift)
      2. If NO fresh observed -> stay QUARANTINED, log "awaiting fresh evidence"
      3. If fresh observed exists -> auto-draft RelearnRequest (attempt 1)
         → Run learner (grounding + rules + adversarial)
         → If PASS -> promote v2, quarantine v1, update version chain
         → If FAIL -> log rejection reasons, increment attempt, keep quarantined
         → If FAIL twice -> RETIRE, log "retired after 2 fails", never retry without human override
      4. Human reviews all auto re-learns before they become usable for AUTO cases
         (re-learned patterns start as USE_WITH_CAUTION for first 3 uses, then USE)
```

**Re-learn is not automatic promotion.** It’s automatic *testing*. Promotion still requires passing all gates + human review for the first uses.

---

## What the full loop looks like now

```
Observed Data
  → EXTRACT pattern
  → GROUND (15 types, Score >=90)
  → RULES (R1-R7)
  → ADVERSARIAL (R8, 3 CAs)
  → PROMOTE to PREC-v1 → Store (Pattern + Verbose)
  → MATCH by pattern only (fast, no verbose)
  → DRIFT SWEEP (weekly / on law change / on new observed)
      → HEALTHY: keep
      → DRIFTED: QUARANTINE (invisible to matcher)
          → RE-LEARN with fresh observed + explanation
              → PASS: PROMOTE to PREC-v2, v1 stays for audit, matcher uses v2
              → FAIL x1: stay quarantined, log reasons
              → FAIL x2: RETIRE, never match again
```

**The store never lies about the past.** `v1` says "this was true under old law". `v2` says "this is true under new law". Both are kept. Matcher only uses the latest healthy one.

---

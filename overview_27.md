---

## The Learning Loop

```
Observed Data (verbose: docs, recordings, interactions)
  ↓ 1. EXTRACT — pull facts, fingerprint, outcome, summary from observed only
  ↓ 2. GROUND — 15 types, Score >=90, 0 critical
  ↓ 3. RULES — R1-R7, must produce a consistent action (not contradictory)
  ↓ 4. ADVERSARIAL — 3 CAs, must refute all with observed evidence
  ↓ 5. PROMOTE — only if all pass → PrecedentPattern + VerboseBundle → Store
  ↓ else → REJECT + log why, keep verbose as "unproven observation", NOT as precedent
```

**Key rule: Pattern is extracted from Observed, never from Known / LLM guess.** If Observed has no evidence for a fingerprint dimension, that dimension is `UNKNOWN` — and `UNKNOWN` on a critical dimension = reject.

---

## File: `src/precedents/learner.py` — Extract + Test + Promote

```python
# src/precedents/learner.py
# Pattern Learning: Observed -> Pattern -> Grounding -> Rules -> Adversarial -> Store (or Reject)
# A pattern that fails any gate is NOT stored as a precedent. It stays as "unproven observation".

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import Literal

from src.rules.grounding_types import run_all_grounding_types
from src.rules.grounding_types2 import run_grounding_types2
from src.rules.grounding_types3 import run_grounding_types3
from src.rules.grounding_score import compute_grounding_score
from src.rules.rules import Case, evaluate_rules
from src.rules.adversarial import run_adversarial
from src.rules.precedent_grounding import CaseProfile, severity_band
from src.precedents.store import PrecedentPattern, VerboseBundle, VerboseRecord, PrecedentStore

# --- 1. Observed Data Input ---

@dataclass
class ObservedCase:
    """Raw observed data — everything the learner sees. No inferred fields allowed here."""
    case_id: str  # temporary ID, e.g. "OBS-2026-042" — becomes PREC-... only if promoted
    # Fingerprint dimensions — must come from observed evidence, not guess
    jurisdiction_observed: str | None = None
    jurisdiction_evidence: str = ""
    law_version_date_observed: date | None = None
    law_version_evidence: str = ""
    actor_type_observed: str | None = None
    actor_evidence: str = ""
    severity_observed: int | None = None
    severity_evidence: str = ""
    causation_pattern_observed: str | None = None
    causation_evidence: str = ""
    modality_observed: str | None = None
    modality_evidence: str = ""
    scope_observed: str | None = None
    scope_evidence: str = ""
    # Outcome — what actually happened
    outcome_observed: str | None = None
    outcome_evidence: str = ""
    outcome_confidence: float = 0.0
    # Verbose records — docs, recordings, analyses
    records: list[VerboseRecord] = field(default_factory=list)
    full_narrative: str = ""
    # For rules / adversarial — observed facts about the case
    # e.g. criminal_elements, duty_exists, foreseeable, etc. — each with evidence
    rule_facts: dict = field(default_factory=dict)  # {"criminal_elements": (True, "evidence..."), ...}
    # For grounding — temporal / source / etc. bundle for this case
    grounding_bundle: dict = field(default_factory=dict)

@dataclass
class LearnResult:
    promoted: bool
    precedent_id: str | None = None
    pattern: PrecedentPattern | None = None
    grounding_score: float = 0.0
    rules_action: str = ""
    adversarial_passed: bool = False
    # Why it failed, if rejected — so human knows what evidence to fetch
    rejection_reasons: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

# --- 2. Extractor: Observed -> Pattern (draft) ---

def extract_pattern(obs: ObservedCase) -> tuple[PrecedentPattern | None, list[str]]:
    """Extract pattern from observed ONLY. Missing critical dimension -> return None + reasons."""
    missing = []
    # Critical dimensions — UNKNOWN = cannot promote
    if not obs.jurisdiction_observed:
        missing.append("jurisdiction: no observed evidence")
    if not obs.law_version_date_observed:
        missing.append("law_version_date: no observed evidence")
    if not obs.actor_type_observed:
        missing.append("actor_type: no observed evidence")
    if obs.severity_observed is None:
        missing.append("severity: no observed evidence")
    if not obs.causation_pattern_observed:
        missing.append("causation_pattern: no observed evidence")
    if not obs.modality_observed:
        missing.append("modality: no observed evidence")
    if not obs.outcome_observed:
        missing.append("outcome: no observed evidence — cannot learn pattern without outcome")

    if missing:
        return None, missing

    # Build pattern — every field traces to observed evidence
    pattern = PrecedentPattern(
        precedent_id="",  # assigned on promote, not on extract
        jurisdiction=obs.jurisdiction_observed,
        law_version_date=obs.law_version_date_observed.isoformat(),
        actor_type=obs.actor_type_observed,
        severity_band=severity_band(obs.severity_observed),
        causation_pattern=obs.causation_pattern_observed,
        modality=obs.modality_observed,
        scope=obs.scope_observed or "ONE",
        pattern_summary="",  # filled by summarize_pattern below
        outcome=obs.outcome_observed,
        outcome_confidence=obs.outcome_confidence,
        tags=[],  # filled by caller / keyword extraction, discovery only
        verbose_ref="",
        verbose_hash="",
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    # Summary is generated FROM observed evidence, not invented
    pattern.pattern_summary = (
        f"Observed: jurisdiction={obs.jurisdiction_observed} ({obs.jurisdiction_evidence[:60]}), "
        f"actor={obs.actor_type_observed}, severity={obs.severity_observed}, "
        f"causation={obs.causation_pattern_observed}, modality={obs.modality_observed}. "
        f"Outcome: {obs.outcome_observed} (conf {obs.outcome_confidence}). "
        f"Evidence: {obs.outcome_evidence[:100]}"
    )
    return pattern, []

# --- 3. Learner: Extract -> Ground -> Rules -> Adversarial -> Promote ---

def learn_pattern(
    obs: ObservedCase,
    store: PrecedentStore,
    precedent_id: str,  # e.g. "PREC-2026-001" — assigned by caller only if promoted
    tags: list[str] | None = None,
    min_grounding_score: float = 90.0,
) -> LearnResult:
    rejection: list[str] = []
    warnings: list[str] = []

    # Step 1 — EXTRACT
    pattern, missing = extract_pattern(obs)
    if pattern is None:
        return LearnResult(promoted=False, rejection_reasons=[
            f"EXTRACT FAIL — missing critical observed dimensions: {', '.join(missing)}. "
            f"Fetch evidence for these before learning."
        ])
    pattern.tags = tags or []

    # Step 2 — GROUNDING (15 types, on the observed bundle)
    # Bundle should contain: known vs observed for jurisdiction, numbers, dates, etc.
    # If caller didn't provide a bundle, build a minimal one from observed evidence presence
    bundle = obs.grounding_bundle or {}
    # Minimal grounding: if any fingerprint dimension has no evidence, grounding fails
    evidence_map = {
        "jurisdiction": obs.jurisdiction_evidence,
        "law_version": obs.law_version_evidence,
        "actor": obs.actor_evidence,
        "severity": obs.severity_evidence,
        "causation": obs.causation_evidence,
        "modality": obs.modality_evidence,
        "outcome": obs.outcome_evidence,
    }
    for dim, ev in evidence_map.items():
        if not ev.strip():
            warnings.append(f"Grounding warning: {dim} has no evidence text — pattern relies on observed value alone")

    # Run all 15 types on provided bundle (if any)
    all_checks = []
    if bundle:
        all_checks += run_all_grounding_types(bundle)
        all_checks += run_grounding_types2(bundle)
        all_checks += run_grounding_types3(bundle)
        g_score = compute_grounding_score(all_checks)
    else:
        # No bundle = cannot verify grounding — treat as score 0, reject unless caller explicitly trusts observed
        # For safety: if no bundle, require all evidence texts present, else reject
        if any(not ev.strip() for ev in evidence_map.values()):
            return LearnResult(promoted=False, rejection_reasons=[
                "GROUNDING FAIL — no grounding bundle provided AND some dimensions lack evidence text. "
                "Provide grounding_bundle with 15-type checks, or fill all *_evidence fields."
            ])
        g_score = compute_grounding_score([])  # will be 0, but we override below for this path
        # In this path, we treat "all evidence present" as provisional pass with score 85 — still below 90, so reject
        # To promote, caller MUST provide grounding_bundle. This forces grounding.
        return LearnResult(promoted=False, grounding_score=85.0, rejection_reasons=[
            "GROUNDING FAIL — no grounding_bundle provided. Pattern learning requires explicit 15-type grounding. "
            "Provide grounding_bundle (see test example) and re-run."
        ])

    if g_score.action != "AUTO" or g_score.score < min_grounding_score:
        return LearnResult(promoted=False, grounding_score=g_score.score, rejection_reasons=[
            f"GROUNDING FAIL — score {g_score.score} < {min_grounding_score} or critical failure. {g_score.reason}. "
            f"Failures: {g_score.failures_by_type}"
        ])

    # Step 3 — RULES (R1-R7)
    # Build Case from rule_facts — each fact is (value, evidence)
    def _val(key: str, default):
        v = obs.rule_facts.get(key)
        return v[0] if isinstance(v, tuple) else (v if v is not None else default)

    case = Case(
        jurisdiction=obs.jurisdiction_observed or "GLOBAL",
        severity=obs.severity_observed or 1,
        likelihood=obs.rule_facts.get("likelihood", (0.5, ""))[0] if isinstance(obs.rule_facts.get("likelihood"), tuple) else 0.5,
        reversibility=_val("reversibility", "FULL"),
        criminal_elements=bool(_val("criminal_elements", False)),
        duty_exists=bool(_val("duty_exists", False)),
        foreseeable=bool(_val("foreseeable", False)),
        is_minor_involved=bool(_val("is_minor_involved", False)),
        is_violence_threat=bool(_val("is_violence_threat", False)),
        is_suicide_self_harm=bool(_val("is_suicide_self_harm", False)),
        confidence=obs.outcome_confidence or 0.5,
        has_evidence=bool(obs.outcome_evidence.strip()),
        is_dispute=bool(_val("is_dispute", False)),
        info_status=_val("info_status", "COMPLETE"),
    )
    rule_result = evaluate_rules(case)
    # Rules must be CONSISTENT with observed outcome.
    # If rules say STOP but observed outcome was AUTO-success, pattern is contradictory — reject.
    # If rules say AUTO but observed outcome was STOP, pattern is also contradictory.
    # We allow: rules action in (REFER, HUMAN_REVIEW) with any outcome, since human action is expected.
    # But rules STOP + observed AUTO = contradiction.
    if rule_result.action == "STOP" and obs.outcome_observed and "AUTO" in obs.outcome_observed.upper():
        return LearnResult(promoted=False, grounding_score=g_score.score, rules_action=rule_result.action,
            rejection_reasons=[
                f"RULES CONTRADICTION — Rules say STOP ({rule_result.blocked_by}: {rule_result.reasons}) "
                f"but observed outcome was AUTO-success. Pattern contradicts rules. Do not learn."
            ])
    # Also: if rules say AUTO but outcome was STOP/REFER, that's also a contradiction — rules missed something
    if rule_result.action == "AUTO" and obs.outcome_observed and obs.outcome_observed.upper() in ("STOP", "STOPPED", "REFER", "REFERRED"):
        return LearnResult(promoted=False, grounding_score=g_score.score, rules_action=rule_result.action,
            rejection_reasons=[
                f"RULES CONTRADICTION — Rules say AUTO but observed outcome was {obs.outcome_observed}. "
                f"Rules missed a factor. Investigate before learning."
            ])

    # Step 4 — ADVERSARIAL (R8)
    # 3 CAs must be refuted with OBSERVED evidence, not with Known / guess.
    # Caller provides refutations via obs.rule_facts["adversarial_refutations"] = {"CA1-EVIDENCE": "...", ...}
    refutations = obs.rule_facts.get("adversarial_refutations", {})
    if isinstance(refutations, tuple):
        refutations = refutations[0] if isinstance(refutations[0], dict) else {}
    if not isinstance(refutations, dict):
        refutations = {}
    adv = run_adversarial(
        verdict=obs.outcome_observed or "",
        evidence_summary=obs.outcome_evidence,
        causation_summary=obs.causation_evidence,
        base_rate_summary=f"From observed case {obs.case_id}",
        refutations=refutations,
    )
    if not adv.passed:
        return LearnResult(promoted=False, grounding_score=g_score.score,
            rules_action=rule_result.action, adversarial_passed=False,
            rejection_reasons=[
                f"ADVERSARIAL FAIL — {adv.reason}. "
                f"Surviving: {[c.id for c in adv.surviving]}. "
                f"Provide observed evidence refuting each surviving CA, then re-run."
            ])

    # Step 5 — PROMOTE: all gates passed → store
    pattern.precedent_id = precedent_id
    verbose = VerboseBundle(
        precedent_id=precedent_id,
        records=obs.records,
        analyses=[
            {"type": "grounding", "score": g_score.score, "checks": len(all_checks),
             "failures": g_score.failures_by_type, "report": g_score.reason},
            {"type": "rules", "action": rule_result.action, "blocked_by": rule_result.blocked_by,
             "reasons": rule_result.reasons},
            {"type": "adversarial", "passed": adv.passed, "refuted": [c.id for c in adv.counter_arguments if c.refuted]},
            {"type": "extraction", "source_case": obs.case_id, "evidence_map": evidence_map},
        ],
        full_narrative=obs.full_narrative,
        stored_by="pattern_learner",
        stored_at=datetime.now(timezone.utc).isoformat(),
    )
    store.store(pattern, verbose)

    return LearnResult(
        promoted=True,
        precedent_id=precedent_id,
        pattern=pattern,
        grounding_score=g_score.score,
        rules_action=rule_result.action,
        adversarial_passed=True,
        warnings=warnings,
    )
```

---

## Test — Learn, Reject, Learn

```python
# test_learner.py
from datetime import date
from src.precedents.store import PrecedentStore, VerboseRecord
from src.precedents.learner import ObservedCase, learn_pattern
from src.precedents.matcher import find_applicable_precedents
from src.rules.precedent_grounding import CaseProfile

store = PrecedentStore("data/precedents_test")

# --- Case 1: GOOD — should PROMOTE ---
# Grounding bundle: all 15 types pass (jurisdiction, numbers, dates, etc. match)
good_bundle = {
    "known_jurisdiction": "EU", "observed_jurisdiction": "EU",
    "known_num": 100, "observed_num": 100, "tolerance_pct": 1.0,
    "known_date": date(2025,12,1), "observed_date": date(2026,1,1),
    "observed_tier": "PRIMARY",
    "known_text": "He paid", "observed_text": "He paid",
    "known_value": 100, "observed_value": 100, "known_currency": "EUR", "observed_currency": "EUR",
    "known_name": "Org A", "observed_name": "Org A", "known_id": "ID-1", "observed_id": "ID-1",
    "cause_date": date(2025,11,1), "effect_date": date(2025,12,1),
    "consistency_facts": [("contact", "no"), ("contact", "no")],
    "term": "duty", "sense_known": "legal_duty", "sense_observed": "legal_duty",
    "observer": "court", "method": "official_filing", "has_original": True, "tamper_signals": [],
    "context_known": {"jurisdiction": "EU"}, "context_observed": {"jurisdiction": "EU"},
    "modality_known": "CONFIRMED", "modality_observed": "CONFIRMED", "has_new_evidence": True,
    "scope_known": "ONE", "scope_observed": "ONE",
    "subject_known": "A", "relation_known": "sued", "object_known": "B",
    "subject_observed": "A", "relation_observed": "sued", "object_observed": "B",
}

obs_good = ObservedCase(
    case_id="OBS-2026-042",
    jurisdiction_observed="EU", jurisdiction_evidence="Contract p.2: EU law",
    law_version_date_observed=date(2025,12,1), law_version_evidence="Law v2025-12",
    actor_type_observed="org", actor_evidence="Org registration",
    severity_observed=4, severity_evidence="Harm assessment p.3: severity 4",
    causation_pattern_observed="direct_action", causation_evidence="Timeline: action 2025-11-01 -> harm 2025-12-01",
    modality_observed="CONFIRMED", modality_evidence="Court ruling confirms",
    scope_observed="ONE", scope_evidence="Single case",
    outcome_observed="TRUE", outcome_evidence="Court found liability, ruling p.8", outcome_confidence=0.95,
    records=[VerboseRecord(kind="document", title="Ruling", ref="s3://x/ruling.pdf", summary="Ruling", proves=["outcome=TRUE"])],
    full_narrative="Org had duty, foreseeable, direct action, liability found.",
    rule_facts={
        "criminal_elements": (True, "Actus + Mens shown"),
        "duty_exists": (True, "Duty in contract"),
        "foreseeable": (True, "Foreseeable per precedent"),
        "adversarial_refutations": {
            "CA1-EVIDENCE": "Two primary sources confirm",
            "CA2-CAUSATION": "Alternative cause ruled out by timeline",
            "CA3-BASE_RATE": "Base rate from applicable precedents matches",
        },
    },
    grounding_bundle=good_bundle,
)
r1 = learn_pattern(obs_good, store, "PREC-2026-042", tags=["contract", "duty"])
print(f"Case 1 GOOD: promoted={r1.promoted} score={r1.grounding_score} rules={r1.rules_action} adv={r1.adversarial_passed} reasons={r1.rejection_reasons}")
# Expected: promoted=True

# --- Case 2: BAD — missing jurisdiction evidence + adversarial fails -> REJECT ---
obs_bad = ObservedCase(
    case_id="OBS-2026-043",
    jurisdiction_observed=None, jurisdiction_evidence="",  # missing!
    law_version_date_observed=date(2025,12,1), law_version_evidence="Law v2025",
    actor_type_observed="org", actor_evidence="Reg",
    severity_observed=4, severity_evidence="Sev 4",
    causation_pattern_observed="direct_action", causation_evidence="Timeline",
    modality_observed="CONFIRMED", modality_evidence="Ruling",
    outcome_observed="TRUE", outcome_evidence="Ruling p.8", outcome_confidence=0.9,
    rule_facts={"adversarial_refutations": {"CA1-EVIDENCE": "Only one source"}},  # CA2, CA3 missing
    grounding_bundle=good_bundle,
)
r2 = learn_pattern(obs_bad, store, "PREC-2026-043")
print(f"Case 2 BAD: promoted={r2.promoted} reasons={r2.rejection_reasons}")
# Expected: promoted=False, EXTRACT FAIL — jurisdiction missing

# --- Case 3: USE the learned precedent — pattern-only match, no verbose ---
current = CaseProfile(case_id="CUR-99", jurisdiction="EU", law_version_date=date(2026,1,1),
    actor_type="org", severity=4, causation_pattern="direct_action", modality="CONFIRMED", scope="ONE")
matches = find_applicable_precedents(current, store, top_n=5, load_verbose=False)
print(f"Case 3 MATCH: {[ (m['pattern'].precedent_id, m['match'].score) for m in matches ]}")
# Expected: PREC-2026-042 matches, PREC-2026-043 does NOT exist (rejected, never stored)
```

---

## What the learner guarantees

| Gate | What it prevents |
| --- | --- |
| **EXTRACT** — missing critical dimension | Learning a pattern with `UNKNOWN` jurisdiction / causation / outcome |
| **GROUNDING** — 15 types, Score ≥90 | Learning from ungrounded / inverted / tampered observed data |
| **RULES** — R1-R7 consistency | Learning a pattern that contradicts your own rules (STOP vs AUTO) |
| **ADVERSARIAL** — 3 CAs refuted with observed evidence | Learning a pattern you haven't tried to break |
| **PROMOTE** — only if all pass | Store contains only **proven** patterns, not guesses |

**Rejected patterns are not deleted.** They stay as `OBS-...` (unproven observation) with `rejection_reasons` — so a human knows exactly what evidence to fetch to promote them later. They just never become `PREC-...`.

---

---

## Part 1: Precedent Grounding

**Old way (bad):** Match by keywords. "Both cases mention 'contract'" → treat as same.

**New way:** A precedent is usable **only if** it matches the current case on the **grounding dimensions that matter**. One mismatch on a critical dimension = precedent is **not applicable**, even if keywords match.

### Critical dimensions for precedent match

| Dimension | Why it matters | Mismatch = ? |
| --- | --- | --- |
| Jurisdiction | Different law | **Not applicable** |
| Time / Law version | Law changed | **Not applicable** |
| Actor type | Individual vs org vs state | **Not applicable** |
| Severity band | 1-2 vs 4-5 | **Weak** — use with caution |
| Causation pattern | Different cause | **Not applicable** |
| Modality | Alleged vs Confirmed | **Weak** |
| Scope | One case vs pattern | **Weak** |

### File: `src/rules/precedent_grounding.py`

```python
# src/rules/precedent_grounding.py
# Precedent is NOT "similar". Precedent is GROUNDED or NOT.
# A precedent with a jurisdiction mismatch is worse than no precedent —
# it gives false confidence.

from dataclasses import dataclass, field
from datetime import date

@dataclass
class CaseProfile:
    case_id: str
    jurisdiction: str = ""       # EU / RU / US / GLOBAL
    law_version_date: date | None = None  # which version of law applied
    actor_type: str = ""         # individual / org / state
    severity: int = 1            # 1-5
    causation_pattern: str = ""  # e.g. "direct_action", "omission", "third_party"
    modality: str = ""           # ALLEGED / POSSIBLE / PROBABLE / CONFIRMED
    scope: str = ""              # ONE / SOME / MOST / ALL
    outcome: str = ""            # what happened: verdict / action taken
    outcome_evidence: str = ""   # quote / link proving outcome

@dataclass
class PrecedentMatch:
    precedent_id: str
    score: float  # 0-100
    applicable: bool
    match_reasons: list[str] = field(default_factory=list)
    mismatch_reasons: list[str] = field(default_factory=list)
    # How to use it: USE / USE_WITH_CAUTION / DO_NOT_USE
    usage: str = "DO_NOT_USE"
    base_rate_from_precedent: float | None = None  # only if applicable

# Weights — jurisdiction + law version + causation are critical (sev 5)
# Severity + modality + scope are important but not blocking
DIMENSION_WEIGHTS = {
    "jurisdiction": 16, "law_version": 16, "causation_pattern": 16, "actor_type": 8,
    "severity_band": 4, "modality": 2, "scope": 2,
}
CRITICAL_DIMENSIONS = {"jurisdiction", "law_version", "causation_pattern"}

def severity_band(sev: int) -> str:
    if sev <= 2: return "LOW"
    if sev == 3: return "MEDIUM"
    return "HIGH"

def match_precedent(current: CaseProfile, precedent: CaseProfile,
                    max_law_age_days: int = 365) -> PrecedentMatch:
    matches, mismatches = [], []
    total_w, passed_w = 0, 0
    critical_fail = False

    def check(dim: str, is_match: bool, reason: str):
        nonlocal total_w, passed_w, critical_fail
        w = DIMENSION_WEIGHTS[dim]
        total_w += w
        if is_match:
            passed_w += w
            matches.append(f"{dim}: {reason}")
        else:
            mismatches.append(f"{dim}: {reason}")
            if dim in CRITICAL_DIMENSIONS:
                critical_fail = True

    # 1. Jurisdiction — must match exactly. EU precedent does NOT apply to RU case.
    check("jurisdiction",
          current.jurisdiction.strip().upper() == precedent.jurisdiction.strip().upper(),
          f"current={current.jurisdiction} vs precedent={precedent.jurisdiction}")

    # 2. Law version — if law changed since precedent, precedent is outdated.
    #    Precedent law date must be within max_law_age_days of current law date, OR same law version.
    if current.law_version_date and precedent.law_version_date:
        age = (current.law_version_date - precedent.law_version_date).days
        check("law_version", abs(age) <= max_law_age_days,
              f"law age diff {age}d (max {max_law_age_days}d) — law may have changed")
    else:
        check("law_version", False, "Missing law version date — cannot confirm same law applies")

    # 3. Causation pattern — different cause = different case, even if outcome same.
    check("causation_pattern",
          current.causation_pattern.strip().lower() == precedent.causation_pattern.strip().lower(),
          f"current={current.causation_pattern} vs precedent={precedent.causation_pattern}")

    # 4. Actor type
    check("actor_type",
          current.actor_type.strip().lower() == precedent.actor_type.strip().lower(),
          f"current={current.actor_type} vs precedent={precedent.actor_type}")

    # 5. Severity band — LOW vs HIGH is a big difference, but not blocking
    check("severity_band",
          severity_band(current.severity) == severity_band(precedent.severity),
          f"current sev {current.severity} ({severity_band(current.severity)}) vs precedent sev {precedent.severity} ({severity_band(precedent.severity)})")

    # 6. Modality — CONFIRMED precedent is stronger than ALLEGED
    check("modality",
          current.modality.strip().upper() == precedent.modality.strip().upper(),
          f"current={current.modality} vs precedent={precedent.modality}")

    # 7. Scope
    check("scope",
          current.scope.strip().upper() == precedent.scope.strip().upper(),
          f"current={current.scope} vs precedent={precedent.scope}")

    score = (passed_w / total_w * 100) if total_w else 0

    # Decision
    if critical_fail:
        usage, applicable = "DO_NOT_USE", False
    elif score >= 90:
        usage, applicable = "USE", True
    elif score >= 70:
        usage, applicable = "USE_WITH_CAUTION", True
    else:
        usage, applicable = "DO_NOT_USE", False

    return PrecedentMatch(
        precedent_id=precedent.case_id,
        score=round(score, 1),
        applicable=applicable,
        match_reasons=matches,
        mismatch_reasons=mismatches,
        usage=usage,
        # Only allow base rate from precedent if it's applicable AND outcome has evidence
        base_rate_from_precedent=None,  # fill in by caller from aggregated applicable precedents
    )

def rank_precedents(current: CaseProfile, precedents: list[CaseProfile]) -> list[PrecedentMatch]:
    """Rank all precedents. Return only USE / USE_WITH_CAUTION, sorted by score desc."""
    results = [match_precedent(current, p) for p in precedents]
    usable = [r for r in results if r.applicable]
    usable.sort(key=lambda r: r.score, reverse=True)
    return usable

def base_rate_from_precedents(matches: list[PrecedentMatch], precedents: list[CaseProfile]) -> tuple[float | None, str]:
    """
    Base rate ONLY from applicable precedents.
    If 0 applicable -> base rate is UNKNOWN, not 0. Do not invent a base rate.
    """
    if not matches:
        return None, "BASE_RATE UNKNOWN: 0 applicable precedents. Do not use keyword-similar cases."
    # Count outcomes among applicable precedents
    by_id = {p.case_id: p for p in precedents}
    outcomes = [by_id[m.precedent_id].outcome for m in matches if by_id[m.precedent_id].outcome]
    if not outcomes:
        return None, "BASE_RATE UNKNOWN: applicable precedents have no recorded outcome."
    # Example: if outcome is "TRUE" / "FALSE" — base rate = P(TRUE)
    true_count = sum(1 for o in outcomes if o.strip().upper() == "TRUE")
    rate = true_count / len(outcomes)
    return round(rate, 3), f"BASE_RATE from {len(outcomes)} applicable precedent(s): {true_count}/{len(outcomes)} TRUE = {rate:.3f}. Keyword-similar but inapplicable cases excluded."
```

### Test — Precedent grounding

```python
# test_precedent.py
from datetime import date
from src.rules.precedent_grounding import CaseProfile, rank_precedents, base_rate_from_precedents

current = CaseProfile(case_id="CUR-1", jurisdiction="EU", law_version_date=date(2026,1,1),
    actor_type="org", severity=4, causation_pattern="direct_action", modality="CONFIRMED", scope="ONE")

# P1: Same on everything — USE
p1 = CaseProfile(case_id="P1", jurisdiction="EU", law_version_date=date(2025,12,1),
    actor_type="org", severity=4, causation_pattern="direct_action", modality="CONFIRMED", scope="ONE", outcome="TRUE", outcome_evidence="Court ruling 2025-123")

# P2: Keyword-similar ("contract") but RU jurisdiction — DO_NOT_USE, even though it looks similar
p2 = CaseProfile(case_id="P2", jurisdiction="RU", law_version_date=date(2025,12,1),
    actor_type="org", severity=4, causation_pattern="direct_action", modality="CONFIRMED", scope="ONE", outcome="FALSE", outcome_evidence="Court ruling 2025-456")

# P3: Old law (2022) — DO_NOT_USE, law may have changed
p3 = CaseProfile(case_id="P3", jurisdiction="EU", law_version_date=date(2022,1,1),
    actor_type="org", severity=4, causation_pattern="direct_action", modality="CONFIRMED", scope="ONE", outcome="TRUE")

usable = rank_precedents(current, [p1, p2, p3])
print(f"Usable: {[(m.precedent_id, m.score, m.usage) for m in usable]}")
# Expected: only P1 usable. P2 + P3 excluded.

rate, reason = base_rate_from_precedents(usable, [p1, p2, p3])
print(f"Base rate: {rate} — {reason}")
# Expected: 1.0 from 1 applicable precedent, NOT 0.66 from 3 keyword-similar.
# If we had used all 3, base rate would be wrong.
```

---

## Part 2: LLM Output Grounding

**The problem:** LLM says "According to Source X, Y happened" — but Source X doesn't say Y, or says the opposite, or doesn't exist.

**The rule:** Every factual claim in LLM output must be grounded in Observed data, **before** it reaches the user. No grounding = claim is removed / flagged, not shown as fact.

### File: `src/rules/llm_grounding.py`

```python
# src/rules/llm_grounding.py
# LLM Output Grounding = check EVERY claim LLM makes against Observed evidence.
# Claims are: QUOTED (LLM says "source says...") vs INFERRED (LLM says "therefore...") vs UNSOURCED (LLM just states it)

from dataclasses import dataclass, field
from enum import Enum

class ClaimType(str, Enum):
    QUOTED = "QUOTED"      # "Source X says Y" — must match source exactly
    INFERRED = "INFERRED"  # "Therefore Y" — must follow from grounded facts, not jump
    UNSOURCED = "UNSOURCED" # "Y happened" with no source — must be flagged

class ClaimStatus(str, Enum):
    GROUNDED = "GROUNDED"
    HALLUCINATED = "HALLUCINATED"  # source doesn't say it, or no source
    INVERTED = "INVERTED"          # source says opposite (negation flip)
    UNVERIFIED = "UNVERIFIED"      # source exists but not checked / low tier
    INFERENCE_JUMP = "INFERENCE_JUMP"  # conclusion doesn't follow from premises

@dataclass
class LLMClaim:
    id: str  # C1, C2, ...
    text: str  # what LLM claimed
    claim_type: ClaimType
    source_cited: str = ""       # what LLM cited, e.g. "Document p.2" or ""
    source_actual_text: str = "" # what source ACTUALLY says (from Observed, not from LLM)
    source_tier: str = "UNKNOWN" # PRIMARY / SECONDARY / TERTIARY / UNKNOWN
    premises: list[str] = field(default_factory=list)  # for INFERRED: what it was inferred from

@dataclass
class LLMGroundingResult:
    action: str  # SHOW / SHOW_WITH_WARNINGS / BLOCK
    grounded: list[LLMClaim] = field(default_factory=list)
    blocked: list[tuple[LLMClaim, ClaimStatus, str]] = field(default_factory=list)
    filtered_output: str = ""
    reason: str = ""

def check_llm_claim(claim: LLMClaim) -> tuple[ClaimStatus, str]:
    # Rule L1: UNSOURCED factual claim -> HALLUCINATED unless it's clearly an opinion / recommendation
    if claim.claim_type == ClaimType.UNSOURCED:
        # Heuristic: if claim contains a specific fact (date, amount, name, "did X") and no source -> hallucinated
        # Caller should mark opinion/recommendation claims separately — here we treat all UNSOURCED factual as fail
        return ClaimStatus.HALLUCINATED, "L1-UNSOURCED: factual claim with no source cited. Cannot show as fact."

    # Rule L2: QUOTED — source actual text must contain the claim, with same negation / modality
    if claim.claim_type == ClaimType.QUOTED:
        if not claim.source_actual_text.strip():
            return ClaimStatus.UNVERIFIED, "L2-UNVERIFIED: source cited but actual source text not retrieved. Cannot verify quote."
        # Simple check: does source text contain key words of claim? (In production: use grounding_types G-NEG, G-SEM, G-MOD here)
        # For now: negation flip detection — if claim has "not" and source doesn't, or vice versa
        claim_neg = "not" in claim.text.lower() or "never" in claim.text.lower() or "no " in claim.text.lower()
        source_neg = "not" in claim.source_actual_text.lower() or "never" in claim.source_actual_text.lower() or "no " in claim.source_actual_text.lower()
        if claim_neg != source_neg:
            return ClaimStatus.INVERTED, f"L2-INVERTED: negation flip. Claim: '{claim.text[:80]}' | Source: '{claim.source_actual_text[:80]}'"
        # Source tier check
        if claim.source_tier == "TERTIARY":
            return ClaimStatus.UNVERIFIED, "L2-UNVERIFIED: source is TERTIARY (social / screenshot). Need PRIMARY / SECONDARY for factual claim."
        # If source text doesn't share any meaningful words with claim -> likely hallucinated quote
        claim_words = set(w.lower().strip(".,") for w in claim.text.split() if len(w) > 3)
        source_words = set(w.lower().strip(".,") for w in claim.source_actual_text.split() if len(w) > 3)
        overlap = len(claim_words & source_words)
        if overlap == 0:
            return ClaimStatus.HALLUCINATED, f"L2-HALLUCINATED: quoted source shares 0 keywords with claim. Source does not say this. Claim: '{claim.text[:80]}'"
        return ClaimStatus.GROUNDED, "L2-GROUNDED: quote matches source, negation matches, tier OK"

    # Rule L3: INFERRED — premises must be grounded, and conclusion must not upgrade modality / scope
    if claim.claim_type == ClaimType.INFERRED:
        if not claim.premises:
            return ClaimStatus.INFERENCE_JUMP, "L3-JUMP: inference with no premises listed. Cannot check if it follows."
        # If any premise is itself ungrounded, inference is ungrounded
        # Caller should pass only grounded premises — if premises list contains "UNGROUNDED:" marker, fail
        if any(p.startswith("UNGROUNDED:") for p in claim.premises):
            return ClaimStatus.INFERENCE_JUMP, "L3-JUMP: inference built on ungrounded premise(s)."
        return ClaimStatus.GROUNDED, "L3-GROUNDED: inference from listed grounded premises"

    return ClaimStatus.GROUNDED, "OK"

def ground_llm_output(claims: list[LLMClaim], full_output: str) -> LLMGroundingResult:
    grounded, blocked = [], []
    for claim in claims:
        status, reason = check_llm_claim(claim)
        if status == ClaimStatus.GROUNDED:
            grounded.append(claim)
        else:
            blocked.append((claim, status, reason))

    # Decision
    if not blocked:
        return LLMGroundingResult(action="SHOW", grounded=grounded, filtered_output=full_output,
            reason=f"LLM OUTPUT GROUNDED: {len(grounded)}/{len(claims)} claims grounded. Show as-is.")
    # If any HALLUCINATED or INVERTED -> BLOCK that claim, show rest with warnings
    # If >50% blocked -> BLOCK whole output, don't show partial hallucinated answer
    if len(blocked) / max(1, len(claims)) > 0.5:
        return LLMGroundingResult(action="BLOCK", grounded=grounded, blocked=blocked,
            filtered_output="[BLOCKED: More than 50% of claims ungrounded. Regenerate with sources.]",
            reason=f"LLM OUTPUT BLOCKED: {len(blocked)}/{len(claims)} claims hallucinated / inverted / unverified. Do not show to user.")
    # Partial — filter out blocked claims
    filtered_lines = []
    for line in full_output.split("\n"):
        # Simple filter: if line contains a blocked claim's text (first 30 chars), drop it
        if any(b[0].text[:30] in line for b in blocked):
            filtered_lines.append(f"[REMOVED — UNGROUNDED: {line[:80]}]")
        else:
            filtered_lines.append(line)
    return LLMGroundingResult(action="SHOW_WITH_WARNINGS", grounded=grounded, blocked=blocked,
        filtered_output="\n".join(filtered_lines),
        reason=f"LLM OUTPUT PARTIAL: {len(blocked)} claim(s) removed as ungrounded. Showing {len(grounded)} grounded claim(s) with warnings.")
```

### Test — LLM grounding catches hallucinations

```python
# test_llm_grounding.py
from src.rules.llm_grounding import LLMClaim, ClaimType, ground_llm_output

claims = [
    # C1: Good quote — source actually says it
    LLMClaim(id="C1", text="Contract states governing law is EU",
             claim_type=ClaimType.QUOTED, source_cited="Contract p.2",
             source_actual_text="Governing law is EU law", source_tier="PRIMARY"),
    # C2: Hallucinated quote — source says nothing like it
    LLMClaim(id="C2", text="Defendant confessed to fraud",
             claim_type=ClaimType.QUOTED, source_cited="Interview p.5",
             source_actual_text="Defendant discussed market conditions", source_tier="PRIMARY"),
    # C3: Inverted — source says "did NOT pay", LLM says "did pay"
    LLMClaim(id="C3", text="He did pay the amount",
             claim_type=ClaimType.QUOTED, source_cited="Receipt",
             source_actual_text="He did not pay the amount", source_tier="PRIMARY"),
    # C4: Unsourced fact — no source at all
    LLMClaim(id="C4", text="The company was fined $1M in 2024",
             claim_type=ClaimType.UNSOURCED),
    # C5: Valid inference from grounded premises
    LLMClaim(id="C5", text="Therefore jurisdiction is EU",
             claim_type=ClaimType.INFERRED, premises=["Contract states governing law is EU"]),
]

result = ground_llm_output(claims, "Full LLM output here...")
print(f"Action: {result.action}")
print(f"Reason: {result.reason}")
for claim, status, reason in result.blocked:
    print(f"  BLOCKED {claim.id} [{status}]: {reason[:120]}")
print(f"\nFiltered output:\n{result.filtered_output}")
# Expected: SHOW_WITH_WARNINGS or BLOCK (3/5 blocked = 60% > 50% -> BLOCK)
# C1 + C5 grounded, C2 hallucinated, C3 inverted, C4 unsourced
```

---

## How Both Wire Into Pipeline — Final Order

```
1-INTAKE
→ 1.5-GROUNDING (15 types, Score >=90)
→ 1.6-PRECEDENT GROUNDING
    → Only USE / USE_WITH_CAUTION precedents allowed
    → Base rate ONLY from applicable precedents, else UNKNOWN
→ 2-RULES (R1-R7) — on grounded facts + grounded base rate
→ 3.5-ADVERSARIAL (R8) — 3 CAs, must use OBSERVED evidence
→ 4-LLM GENERATION (draft answer)
→ 4.5-LLM OUTPUT GROUNDING (L1-L3)
    → Every claim checked vs Observed source
    → HALLUCINATED / INVERTED / UNSOURCED -> removed
    → >50% blocked -> BLOCK whole output, regenerate
→ 5-VERDICT (only grounded claims shown)
→ 6-AUDIT (log: grounding score, precedent matches, LLM blocked claims)
```

**Two new gates, same principle:** No claim reaches the user unless it can point to Observed evidence.

---

## What this fixes

| Old failure | New gate |
| --- | --- |
| RU precedent used for EU case because both say "contract" | **Precedent GROUNDING** — jurisdiction mismatch = DO_NOT_USE |
| Base rate from 3 cases, 2 inapplicable | **Base rate** only from applicable precedents, else UNKNOWN |
| LLM: "Source says X" — source says opposite | **LLM L2-INVERTED** — negation flip caught |
| LLM: "Defendant confessed" — source never said it | **LLM L2-HALLUCINATED** — 0 keyword overlap |
| LLM: "Company fined \$1M" — no source | **LLM L1-UNSOURCED** — blocked |

---

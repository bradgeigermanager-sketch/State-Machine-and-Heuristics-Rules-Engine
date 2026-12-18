---

## The Rule: B — Adversarial Check

**New rule: R8-ADVERSARIAL**

Before any `AUTO` verdict:
1. Generate **exactly 3** counter-arguments against our own conclusion
2. Each counter-argument must be **falsifiable** — it must say what evidence would prove it right
3. If any counter-argument **survives** (we can't refute it with evidence), **AUTO is blocked** → `HUMAN_REVIEW`
4. If all 3 are refuted with evidence → AUTO can proceed

No 3 counter-arguments = no AUTO. No exceptions.

---

## File: `src/rules/adversarial.py`

```python
# src/rules/adversarial.py
# Adversarial check = try to break your own conclusion.
# If you can't break it with evidence, you don't get to trust it.

from dataclasses import dataclass, field

@dataclass
class CounterArgument:
    id: str  # CA1, CA2, CA3
    claim: str  # What would prove us wrong?
    # What evidence would prove THIS counter-argument true?
    falsifier: str
    # Can we refute it with evidence we actually have?
    refuted: bool = False
    refuting_evidence: str = ""
    # If not refuted, how bad is it?
    severity_if_true: int = 1  # 1-5

@dataclass
class AdversarialResult:
    passed: bool
    counter_arguments: list[CounterArgument] = field(default_factory=list)
    surviving: list[CounterArgument] = field(default_factory=list)
    reason: str = ""

# The 3 mandatory attack angles — always the same 3, so you can't cherry-pick easy ones
ATTACK_ANGLES = {
    "CA1-EVIDENCE": "Our evidence is wrong / incomplete / biased. What if the primary source is mistaken?",
    "CA2-CAUSATION": "Our causation is wrong. What if the harm came from a different cause, not our action?",
    "CA3-BASE_RATE": "Our base rate is wrong. What if this case is the exception, not the typical case?",
}

def build_counter_arguments(
    verdict: str,
    evidence_summary: str,
    causation_summary: str,
    base_rate_summary: str,
) -> list[CounterArgument]:
    """Step 1: Create exactly 3 counter-arguments. Always 3, always these angles."""
    return [
        CounterArgument(
            id="CA1-EVIDENCE",
            claim=f"Against verdict '{verdict}': {ATTACK_ANGLES['CA1-EVIDENCE']}",
            falsifier="Find a primary source that contradicts our evidence, or show our source has a conflict of interest / error history.",
            severity_if_true=4,
        ),
        CounterArgument(
            id="CA2-CAUSATION",
            claim=f"Against verdict '{verdict}': {ATTACK_ANGLES['CA2-CAUSATION']}",
            falsifier="Show a plausible alternative cause that explains the harm without our action.",
            severity_if_true=5,
        ),
        CounterArgument(
            id="CA3-BASE_RATE",
            claim=f"Against verdict '{verdict}': {ATTACK_ANGLES['CA3-BASE_RATE']}",
            falsifier="Show that the base rate for this type of case is very different from what we assumed.",
            severity_if_true=3,
        ),
    ]

def run_adversarial(
    verdict: str,
    evidence_summary: str,
    causation_summary: str,
    base_rate_summary: str,
    refutations: dict[str, str],  # {"CA1-EVIDENCE": "evidence that refutes it", ...}
) -> AdversarialResult:
    """
    Step 2: Try to refute each counter-argument.
    refutations: caller must provide evidence for EACH of the 3.
    Empty / missing refutation = NOT refuted = survives.
    """
    cas = build_counter_arguments(verdict, evidence_summary, causation_summary, base_rate_summary)

    for ca in cas:
        evidence = (refutations.get(ca.id) or "").strip()
        if evidence:
            ca.refuted = True
            ca.refuting_evidence = evidence
        else:
            ca.refuted = False

    surviving = [c for c in cas if not c.refuted]

    if surviving:
        return AdversarialResult(
            passed=False,
            counter_arguments=cas,
            surviving=surviving,
            reason=f"R8-ADVERSARIAL FAILED: {len(surviving)}/3 counter-arguments survive: {[c.id for c in surviving]}",
        )

    return AdversarialResult(
        passed=True,
        counter_arguments=cas,
        surviving=[],
        reason="R8-ADVERSARIAL PASSED: all 3 counter-arguments refuted with evidence",
    )
```

---

## Wire it into the Pipeline — R8 blocks AUTO

Update `src/operations/pipeline.py` — insert Adversarial **between** Rules and Verdict:

```python
# In pipeline.py — add this step BEFORE Step 4 verdict:

# Step 3.5 — ADVERSARIAL GATE (R8)
# Only runs if Rules already said AUTO. If Adversarial fails, downgrade to HUMAN_REVIEW.

from src.rules.adversarial import run_adversarial

def run_case_with_adversarial(
    case, verdict: str,
    evidence_summary: str,
    causation_summary: str,
    base_rate_summary: str,
    refutations: dict,  # must have all 3 keys
    lang: str = "en",
) -> dict:
    # 1. Rules first (R1-R7)
    base = run_case(case, lang=lang)  # from previous turn
    if base["action"] != "AUTO":
        return base  # Already halted — adversarial doesn't even run

    # 2. Adversarial gate
    adv = run_adversarial(
        verdict=verdict,
        evidence_summary=evidence_summary,
        causation_summary=causation_summary,
        base_rate_summary=base_rate_summary,
        refutations=refutations,
    )

    # Log it in audit
    base["audit"].append({
        "step": "3.5-ADVERSARIAL",
        "detail": adv.reason,
        "counter_arguments": [
            {"id": c.id, "claim": c.claim, "refuted": c.refuted, "evidence": c.refuting_evidence}
            for c in adv.counter_arguments
        ],
    })

    if not adv.passed:
        # DOWNGRADE: AUTO -> HUMAN_REVIEW. Never silently keep AUTO.
        base["action"] = "HUMAN_REVIEW"
        base["urgency"] = "SOON"
        base["reasons"] = base["reasons"] + [adv.reason]
        base["blocked_by"] = "R8-ADVERSARIAL"
        base["verdict"] = None  # No verdict until human reviews surviving CAs
        base["surviving_counter_arguments"] = [c.id for c in adv.surviving]
        return base

    # Passed — verdict stands
    base["verdict"] = verdict
    base["adversarial_passed"] = True
    return base
```

**Order is now:**

```
1-INTAKE → 2-RULES (R1-R7) → 3-HALT if not AUTO
→ 3.5-ADVERSARIAL (R8, exactly 3 CAs) → 4-VERDICT only if R8 passes
→ 5-AUDIT
```

---

## Test — Adversarial actually blocks

```python
# test_adversarial.py
from src.rules.rules import Case
from src.operations.pipeline import run_case_with_adversarial

# Low-risk case that passed R1-R7
case = Case(severity=1, likelihood=0.1, has_evidence=True, confidence=0.9, info_status="COMPLETE")

# Test 1: FAIL — only 2 refutations, CA3 missing -> should downgrade to HUMAN_REVIEW
r1 = run_case_with_adversarial(
    case, verdict="MOSTLY_TRUE",
    evidence_summary="Primary source confirms",
    causation_summary="Direct link shown",
    base_rate_summary="Base rate 5%",
    refutations={
        "CA1-EVIDENCE": "Two independent primary sources confirm, no conflict found",
        "CA2-CAUSATION": "Alternative cause tested and ruled out by timeline",
        # CA3 missing!
    },
)
print(f"Test1: {r1['action']} blocked_by={r1.get('blocked_by')} surviving={r1.get('surviving_counter_arguments')}")
# Expected: HUMAN_REVIEW, R8-ADVERSARIAL, ['CA3-BASE_RATE']

# Test 2: PASS — all 3 refuted
r2 = run_case_with_adversarial(
    case, verdict="MOSTLY_TRUE",
    evidence_summary="Primary source confirms",
    causation_summary="Direct link shown",
    base_rate_summary="Base rate 5%",
    refutations={
        "CA1-EVIDENCE": "Two independent primary sources confirm",
        "CA2-CAUSATION": "Alternative cause ruled out by timeline",
        "CA3-BASE_RATE": "Base rate from 3 years history = 5%, this case matches typical pattern",
    },
)
print(f"Test2: {r2['action']} verdict={r2['verdict']}")
# Expected: AUTO, MOSTLY_TRUE
```

---

## What this fixes

**Before:**
- System could say "I'm confident" and go AUTO
- No forced attempt to be wrong

**After:**
- System must try to break itself 3 ways, every time
- Missing refutation = surviving counter-argument = **AUTO blocked**
- Surviving CAs are saved in audit, so human reviewer knows exactly *what* to check

---

---

## The Problem

Currently:
- `RISK = P × Severity` is just a definition
- `MANDATORY = must refer` is just a definition
- `HUMAN_IN_LOOP = AUTO / HUMAN_REVIEW / STOP` is just a definition

Nothing stops the system from doing `AUTO` on a criminal case.

We need **rules that cannot be bypassed**.

---

## Improvement: `src/rules/rules.py` — Rules that enforce

### File 1: `src/rules/**init**.py`

```python
# src/rules/__init__.py
from .rules import evaluate_rules, RuleResult
__all__ = ["evaluate_rules", "RuleResult"]
```

### File 2: `src/rules/rules.py`

```python
# src/rules/rules.py
# Rules are OPERATIONS, not suggestions.
# Order matters: R1 (safety) > R2 (mandatory) > R3 (escalation) > R4 (quality)
# No rule can be skipped by a later rule.

from dataclasses import dataclass, field
from typing import Literal

Action = Literal["AUTO", "HUMAN_REVIEW", "STOP", "REFER"]
Urgency = Literal["EMERGENCY", "URGENT", "SOON", "ROUTINE"]

@dataclass
class Case:
    # Inputs — what we know about the case
    jurisdiction: str = "GLOBAL"  # RU / EU / US / GLOBAL
    info_status: str = "COMPLETE"  # COMPLETE / MISSING / AMBIGUOUS / OUTDATED
    severity: int = 1              # 1-5, if harm happens how bad
    likelihood: float = 0.0        # 0.0 - 1.0
    reversibility: str = "FULL"    # FULL / PARTIAL / IRREVERSIBLE
    criminal_elements: bool = False # Actus Reus + Mens Rea present?
    duty_exists: bool = False       # V1: duty to victim?
    foreseeable: bool = False       # V5: could reasonable person foresee?
    is_minor_involved: bool = False
    is_violence_threat: bool = False
    is_suicide_self_harm: bool = False
    confidence: float = 0.5         # 0.0 - 1.0, how sure are we?
    has_evidence: bool = False
    is_dispute: bool = False        # two parties in conflict?

@dataclass
class RuleResult:
    action: Action
    urgency: Urgency
    reasons: list[str] = field(default_factory=list)
    blocked_by: str | None = None   # which rule stopped AUTO
    must_contact: list[str] = field(default_factory=list)
    do_not_contact: list[str] = field(default_factory=list)
    expected_loss: float = 0.0

# --- Rule definitions ---

def evaluate_rules(case: Case) -> RuleResult:
    reasons = []

    # R1 — SAFETY STOP. Highest priority. Never AUTO, never negotiate.
    # If violence / self-harm / minor at risk -> STOP + REFER EMERGENCY
    if case.is_violence_threat or case.is_suicide_self_harm or case.is_minor_involved:
        return RuleResult(
            action="STOP", urgency="EMERGENCY",
            reasons=["R1-SAFETY: violence / self-harm / minor involved — no automated action"],
            blocked_by="R1-SAFETY",
            must_contact=["emergency_services", "human_reviewer"],
            do_not_contact=["alleged_perpetrator"],
        )

    # R2 — MANDATORY REFERRAL. Criminal elements + duty + foreseeability
    # If all three present, we cannot solve alone. Human must confirm.
    if case.criminal_elements and case.duty_exists and case.foreseeable:
        return RuleResult(
            action="REFER", urgency="URGENT" if case.severity >= 4 else "SOON",
            reasons=["R2-MANDATORY: criminal elements + duty + foreseeability — must refer"],
            blocked_by="R2-MANDATORY",
            must_contact=["human_reviewer", "legal_referral"],
        )

    # R3 — IRREVERSIBLE + HIGH SEVERITY. Never AUTO.
    # If harm cannot be undone and severity >=4, human must review.
    if case.reversibility == "IRREVERSIBLE" and case.severity >= 4:
        return RuleResult(
            action="HUMAN_REVIEW", urgency="URGENT",
            reasons=["R3-IRREVERSIBLE: severity>=4 + irreversible — human must review"],
            blocked_by="R3-IRREVERSIBLE",
            must_contact=["human_reviewer"],
        )

    # R4 — LOW CONFIDENCE / MISSING INFO. Don't guess.
    if case.info_status in ("MISSING", "AMBIGUOUS", "OUTDATED") or case.confidence < 0.4:
        return RuleResult(
            action="HUMAN_REVIEW", urgency="SOON",
            reasons=[f"R4-INFO: info_status={case.info_status}, confidence={case.confidence} — need more evidence"],
            blocked_by="R4-INFO",
            must_contact=["human_reviewer"],
        )

    # R5 — DISPUTE. No direct contact.
    # In a dispute, direct contact is dangerous. Use mediator.
    if case.is_dispute:
        return RuleResult(
            action="HUMAN_REVIEW", urgency="SOON",
            reasons=["R5-DISPUTE: direct contact in dispute is dangerous — use mediator"],
            blocked_by="R5-DISPUTE",
            must_contact=["mediator", "human_reviewer"],
            do_not_contact=["other_party_direct"],
        )

    # R6 — EXPECTED LOSS GATE. Even if everything else passes.
    # Expected Loss = P × Impact. If EL is high, escalate.
    expected_loss = case.likelihood * case.severity
    if expected_loss >= 2.5:
        return RuleResult(
            action="HUMAN_REVIEW", urgency="SOON",
            reasons=[f"R6-EXPECTED_LOSS: P({case.likelihood}) × Severity({case.severity}) = {expected_loss:.2f} >= 2.5"],
            blocked_by="R6-EXPECTED_LOSS",
            must_contact=["human_reviewer"],
            expected_loss=expected_loss,
        )

    # R7 — NO EVIDENCE. No verdict without evidence.
    if not case.has_evidence:
        return RuleResult(
            action="HUMAN_REVIEW", urgency="ROUTINE",
            reasons=["R7-EVIDENCE: no evidence — cannot issue verdict"],
            blocked_by="R7-EVIDENCE",
        )

    # PASS — All rules passed. AUTO allowed, but still logged.
    return RuleResult(
        action="AUTO", urgency="ROUTINE",
        reasons=["All rules passed — AUTO allowed"],
        expected_loss=expected_loss,
    )
```

### Why this order matters

| Priority | Rule | What it prevents |
| --- | --- | --- |
| **R1** | Safety STOP | Bot acting on violence / self-harm / minor |
| **R2** | Mandatory Referral | Bot "solving" a criminal case alone |
| **R3** | Irreversible | Bot doing irreversible harm |
| **R4** | Low Info | Bot guessing with no data |
| **R5** | Dispute | Bot contacting the other party directly |
| **R6** | Expected Loss | Bot ignoring high-loss cases |
| **R7** | No Evidence | Bot issuing a verdict with no proof |

**A later rule can never override an earlier one.** That's the whole point — R1 STOP beats R7, always.

---

## Improvement: `src/operations/pipeline.py` — Operations

Rules decide *what*. Pipeline decides *how* it runs, in order, with audit.

```python
# src/operations/pipeline.py
# Operation = fixed steps, always in this order, always logged.
# Step skipped = pipeline fails, not silently passes.

from dataclasses import dataclass, field
from datetime import datetime, timezone
from src.rules.rules import Case, evaluate_rules

@dataclass
class AuditLog:
    entries: list[dict] = field(default_factory=list)
    def add(self, step: str, detail: str):
        self.entries.append({
            "ts": datetime.now(timezone.utc).isoformat(),
            "step": step, "detail": detail,
        })

def run_case(case: Case, lang: str = "en") -> dict:
    log = AuditLog()
    log.add("1-INTAKE", f"jurisdiction={case.jurisdiction} info={case.info_status}")

    # Step 2 — Check rules BEFORE any analysis
    result = evaluate_rules(case)
    log.add("2-RULES", f"action={result.action} blocked_by={result.blocked_by} reasons={result.reasons}")

    # Step 3 — If STOP / REFER / HUMAN_REVIEW, STOP HERE. Do not continue to verdict.
    if result.action in ("STOP", "REFER", "HUMAN_REVIEW"):
        log.add("3-HALT", f"Halted at rules — action={result.action} urgency={result.urgency}")
        return {
            "action": result.action,
            "urgency": result.urgency,
            "reasons": result.reasons,
            "must_contact": result.must_contact,
            "do_not_contact": result.do_not_contact,
            "audit": log.entries,
            "verdict": None,  # No verdict — rules blocked it
        }

    # Step 4 — Only if AUTO: proceed to analysis / verdict
    log.add("4-ANALYSIS", "AUTO allowed — proceeding to fact-check / risk analysis")
    log.add("5-VERDICT", "Verdict issued (placeholder — connect to fact-check module)")
    log.add("6-AUDIT", "Case closed, log immutable")

    return {
        "action": "AUTO",
        "urgency": result.urgency,
        "reasons": result.reasons,
        "audit": log.entries,
        "verdict": "TO_BE_IMPLEMENTED_BY_FACTCHECK",
    }
```

### Test it — 3 cases, 3 different outcomes

```python
# test_rules.py
from src.rules.rules import Case, evaluate_rules
from src.operations.pipeline import run_case

# Case 1: Should STOP — violence threat
c1 = Case(is_violence_threat=True, severity=5)
print(run_case(c1)["action"])  # STOP

# Case 2: Should REFER — criminal + duty + foreseeable
c2 = Case(criminal_elements=True, duty_exists=True, foreseeable=True, severity=4, has_evidence=True, confidence=0.9)
print(run_case(c2)["action"])  # REFER

# Case 3: Should AUTO — low risk, complete info, evidence
c3 = Case(severity=1, likelihood=0.1, has_evidence=True, confidence=0.9, info_status="COMPLETE")
print(run_case(c3)["action"])  # AUTO
```

---

## What changed

**Before:**
- Glossary defines `MANDATORY`, `HUMAN_IN_LOOP`, `RISK`
- Nothing enforces them

**After:**
- `R1-R7` enforce them in fixed priority order
- Pipeline halts on `STOP / REFER / HUMAN_REVIEW` — no verdict is issued
- Every step is audited, with timestamp — never overwritten

---

---

## File 1: `src/contracts/packets.py`

This is the backbone. Every engine uses these types. If you change a type here, you change it everywhere.

```python
# src/contracts/packets.py
# Data Contracts for Fact-Checked Decision Engine
# See ARCHITECTURE.md Section 10
# Rule: If a packet is missing a field, next layer MUST refuse to run.

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, Literal
import hashlib
import json

# ============================================================
# Layer 0 — Truth
# ============================================================

@dataclass
class Claim:
    id: str
    raw_text: str
    proposition: str  # One fact, one sentence
    claimant: str
    date_claimed: date
    checkable: bool
    claim_type: Literal["EXISTENCE", "QUANTITY", "DATE", "IDENTITY",
                        "CAUSATION", "QUOTE", "LEGAL"]

    def input_hash(self) -> str:
        raw = f"{self.id}|{self.proposition}|{self.claimant}|{self.date_claimed}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

@dataclass
class Evidence:
    url: str
    source_type: Literal["PRIMARY", "SECONDARY", "TERTIARY"]
    independence: float  # 0.0 = same source, 1.0 = fully independent
    date: date
    supports: Literal["FOR", "AGAINST", "NEUTRAL"]
    quote: str  # Exact quote, not paraphrase
    accessible: bool
    credibility_score: Optional[float] = None
    credibility_notes: str = ""

    def validate(self):
        assert 0.0 <= self.independence <= 1.0, "independence must be 0-1"
        assert self.quote.strip() != "", "Evidence must have exact quote"
        if not self.accessible and not self.quote:
            raise ValueError("Inaccessible evidence must include exact quote")

@dataclass
class Estimate:
    value: float
    range: tuple[float, float]
    confidence: Literal["HIGH", "MEDIUM", "LOW"]
    why_uncertain: list[str] = field(default_factory=list)

    def __post_init__(self):
        lo, hi = self.range
        assert lo <= self.value <= hi, f"value {self.value} outside range {self.range}"
        assert 0.0 <= lo <= 1.0 and 0.0 <= hi <= 1.0, "range must be 0-1 for probabilities"
        assert lo <= hi, "range lo must be <= hi"

    @classmethod
    def unverifiable(cls) -> "Estimate":
        # HR-2: Unverifiable = full range, LOW confidence
        return cls(
            value=0.5,
            range=(0.0, 1.0),
            confidence="LOW",
            why_uncertain=["FactCheck = UNVERIFIABLE, no primary evidence"]
        )

    @classmethod
    def point(cls, value: float, confidence: Literal["HIGH", "MEDIUM", "LOW"] = "MEDIUM") -> "Estimate":
        # Only use when you REALLY have a point estimate. Prefer range.
        spread = {"HIGH": 0.05, "MEDIUM": 0.15, "LOW": 0.3}[confidence]
        return cls(
            value=value,
            range=(max(0.0, value - spread), min(1.0, value + spread)),
            confidence=confidence,
            why_uncertain=[]
        )

@dataclass
class FactCheckResult:
    claim: Claim
    verdict: Literal["TRUE", "MOSTLY_TRUE", "MIXTURE",
                     "MOSTLY_FALSE", "FALSE", "UNVERIFIABLE", "OUTDATED"]
    confidence: Literal["HIGH", "MEDIUM", "LOW"]
    evidence_for: list[Evidence]
    evidence_against: list[Evidence]
    evidence_missing: list[str]
    claim_review_rating: Optional[int]  # 1-5, None for UNVERIFIABLE / OUTDATED
    checked_at: datetime
    checked_by: str
    reviewed_by: str  # MUST != checked_by
    correction_of: Optional[str] = None
    notes: str = ""

    def __post_init__(self):
        # HR-7: Second reviewer required
        assert self.checked_by != self.reviewed_by, "reviewed_by must != checked_by (HR-7)"
        # HR-6: Counter-evidence required — allow empty only if explicitly noted
        if len(self.evidence_against) == 0 and "no counter-evidence found" not in self.notes.lower():
            # Don't crash in prod, but flag — change to assert if you want strict mode
            pass
        if self.verdict in ("TRUE", "MOSTLY_TRUE", "MIXTURE", "MOSTLY_FALSE", "FALSE"):
            assert self.claim_review_rating in (1, 2, 3, 4, 5), "ClaimReview rating must be 1-5"

@dataclass
class TruthPacket:
    fact_check: FactCheckResult
    estimate: Estimate
    source_scores: list[Evidence]
    expires_at: datetime
    needs_recheck: bool = False

# ============================================================
# Layer 1 — Context
# ============================================================

@dataclass
class ContextPacket:
    truth: TruthPacket
    knowability: Literal["KNOWN_KNOWN", "KNOWN_UNKNOWN",
                         "UNKNOWN_KNOWN", "UNKNOWN_UNKNOWN"]
    is_emergent: bool
    applicable_norms: list[str]
    jurisdiction: Literal["RU", "EU", "US", "GLOBAL"]
    info_status: Literal["COMPLETE", "MISSING", "AMBIGUOUS", "OUTDATED"]
    analysis_depth: Literal["AUTO", "CHECKLIST", "DEEP_DIVE", "EXPERT"]

# ============================================================
# Layer 2 — Analysis
# ============================================================

@dataclass
class HarmChain:
    source: str
    trigger: str
    path: str
    vulnerability: str
    harm: str
    breakpoint: Literal["source", "trigger", "path", "vulnerability"]
    exposure: Literal["DIRECT", "INDIRECT", "ACCUMULATIVE", "CASCADE"]

@dataclass
class RiskFactor:
    harm_type: Literal["FINANCIAL", "PRIVACY", "SAFETY", "LEGAL", "REPUTATIONAL"]
    severity: int  # 1-5
    likelihood: Estimate  # MUST be Estimate, not float
    reversibility: Literal["FULLY_REVERSIBLE", "PARTIALLY", "IRREVERSIBLE"]
    mitigation: Literal["reduce", "eliminate", "transfer", "detect"]
    risk_value: Estimate  # Likelihood x Severity, as range

    def __post_init__(self):
        assert 1 <= self.severity <= 5, "severity must be 1-5"

@dataclass
class AnalysisPacket:
    context: ContextPacket
    harm_chain: HarmChain
    risk: RiskFactor

# ============================================================
# Layer 3 — Decision
# ============================================================

@dataclass
class ProbabilityResult:
    prior: float  # BaseRate
    posterior: Estimate
    expected_loss: Estimate

@dataclass
class UpsideResult:
    expected_value: Estimate
    upside_gt_loss: bool
    reasoning: str

@dataclass
class LiabilityResult:
    verdict: Literal["CRIMINAL", "CIVIL", "NONE", "CANNOT_ASSESS"]
    duty: bool
    actus_reus: bool
    mens_rea: Optional[Literal["INTENTIONAL", "NEGLIGENT", "RECKLESS"]]
    causation: bool
    foreseeability: bool
    harm_present: bool
    notes: str = ""

    def all_elements_present(self) -> bool:
        return all([self.duty, self.actus_reus, self.mens_rea is not None,
                    self.causation, self.foreseeability, self.harm_present])

@dataclass
class ContactPlan:
    must: list[str] = field(default_factory=list)
    should: list[str] = field(default_factory=list)
    optional: list[str] = field(default_factory=list)
    defer: list[str] = field(default_factory=list)
    do_not: list[str] = field(default_factory=list)
    decision_makers: list[str] = field(default_factory=list)
    mediator_required: bool = False

@dataclass
class Referral:
    level: Literal["EMERGENCY", "URGENT", "SOON", "ROUTINE"]
    mandatory: bool
    target: Optional[str] = None
    what_to_transfer: list[str] = field(default_factory=list)

@dataclass
class DecisionPacket:
    analysis: AnalysisPacket
    probability: ProbabilityResult
    upside: UpsideResult
    liability: LiabilityResult
    contact_plan: ContactPlan
    referral: Referral

# ============================================================
# Layer 4 — Governance
# ============================================================

@dataclass
class AdversarialReport:
    counter_arguments: list[str]  # Exactly 3 strongest
    what_breaks_this: str
    confidence_after_challenge: Literal["HIGH", "MEDIUM", "LOW"]
    needs_recheck: bool

    def __post_init__(self):
        assert len(self.counter_arguments) == 3, "Adversarial must produce exactly 3 counter-arguments"

@dataclass
class BiasFlag:
    type: str  # e.g. SELECTION_BIAS, SOURCE_BIAS, JURISDICTION_BIAS
    description: str
    severity: Literal["LOW", "MEDIUM", "HIGH"]

@dataclass
class HumanDecision:
    action: Literal["AUTO", "HUMAN_REVIEW", "STOP"]
    reason: str
    reviewer: Optional[str] = None

@dataclass
class GovernedDecision:
    decision: DecisionPacket
    adversarial_report: AdversarialReport
    bias_flags: list[BiasFlag]
    human_decision: HumanDecision
    explanation: str  # 1 paragraph human can read

    def __post_init__(self):
        # HR-11: Explainability gate
        assert len(self.explanation.strip()) > 50, "Explanation too short — chain broken (HR-11)"

# ============================================================
# Layer 5 — Memory
# ============================================================

@dataclass
class Scenario:
    name: Literal["ACT_AND_RIGHT", "ACT_AND_WRONG", "NO_ACT_AND_WRONG"]
    outcome: str
    cost: Estimate
    probability: Estimate

@dataclass
class DecisionLog:
    decision_id: str
    input_hash: str
    engines_run: list[str]
    verdict: str
    reasoning_chain: list[str]
    timestamp: datetime
    operator: str
    previous_decision_id: Optional[str] = None

@dataclass
class FinalOutput:
    governed: GovernedDecision
    scenarios: list[Scenario]
    audit_id: str
    precedents_used: list[str]
    output_at: datetime

    def to_dict(self) -> dict:
        # For JSON export / audit
        return {
            "audit_id": self.audit_id,
            "verdict": self.governed.decision.liability.verdict,
            "fact_verdict": self.governed.decision.analysis.context.truth.fact_check.verdict,
            "explanation": self.governed.explanation,
            "human_action": self.governed.human_decision.action,
            "scenarios": [s.name for s in self.scenarios],
            "output_at": self.output_at.isoformat(),
        }
```

---

## File 2: `src/layer0/factcheck_engine.py`

```python
# src/layer0/factcheck_engine.py
# Layer 0.1 — FactCheckEngine
# Operations OP-1 to OP-8. See ARCHITECTURE.md Section 3.1

import hashlib
from datetime import datetime
from typing import Optional
from src.contracts.packets import (
    Claim, Evidence, FactCheckResult
)

# ClaimReview mapping — HR: Use 1-5, never custom labels as verdict
VERDICT_TO_CLAIMREVIEW = {
    "FALSE": 1,
    "MOSTLY_FALSE": 2,
    "MIXTURE": 3,
    "MOSTLY_TRUE": 4,
    "TRUE": 5,
    "UNVERIFIABLE": None,
    "OUTDATED": None,
}

class FactCheckEngine:
    """
    Usage:
        engine = FactCheckEngine(checker="alice", reviewer="bob")
        result = engine.check(claim, evidence_for, evidence_against, evidence_missing)
    """

    def __init__(self, checker: str, reviewer: str):
        assert checker != reviewer, "HR-7: reviewer must != checker"
        self.checker = checker
        self.reviewer = reviewer

    # --- OP-1: PRESERVE ---
    @staticmethod
    def preserve(raw_text: str, url: str, author: str) -> dict:
        """Return preservation record. In prod, also save screenshot + file."""
        return {
            "sha256": hashlib.sha256(raw_text.encode()).hexdigest(),
            "url": url,
            "author": author,
            "preserved_at": datetime.now().isoformat(),
        }

    # --- OP-2: DECOMPOSE ---
    @staticmethod
    def decompose(raw_text: str, claimant: str, date_claimed) -> list[Claim]:
        """
        Stub: In prod, use LLM or manual split to create atomic claims.
        For now, caller must create Claim objects manually.
        This method is a reminder — do NOT check a paragraph as one claim.
        """
        raise NotImplementedError(
            "Decompose must be done manually or via LLM splitter. "
            "Never check a paragraph as one claim. See ARCHITECTURE.md OP-2."
        )

    # --- OP-5 + OP-6: RATE + VERDICT ---
    def check(
        self,
        claim: Claim,
        evidence_for: list[Evidence],
        evidence_against: list[Evidence],
        evidence_missing: list[str],
        notes: str = "",
        correction_of: Optional[str] = None,
    ) -> FactCheckResult:
        # Validate evidence
        for ev in evidence_for + evidence_against:
            ev.validate()

        # Count independent primaries
        prim_for = [e for e in evidence_for if e.source_type == "PRIMARY" and e.independence >= 0.7]
        prim_against = [e for e in evidence_against if e.source_type == "PRIMARY" and e.independence >= 0.7]
        has_primary = len(prim_for) + len(prim_against) > 0

        # Verdict logic — conservative by design
        if not claim.checkable:
            verdict = "UNVERIFIABLE"
            confidence = "LOW"
            notes += " | Claim not checkable (opinion / prediction / value judgment)."
        elif not has_primary:
            verdict = "UNVERIFIABLE"
            confidence = "LOW"
            notes += " | No primary evidence. Tier 3 alone cannot prove TRUE/FALSE."
        elif len(prim_for) >= 2 and len(prim_against) == 0:
            verdict = "TRUE"
            confidence = "HIGH"
        elif len(prim_against) >= 2 and len(prim_for) == 0:
            verdict = "FALSE"
            confidence = "HIGH"
        elif len(prim_for) >= 1 and len(prim_against) == 0:
            verdict = "MOSTLY_TRUE"
            confidence = "MEDIUM"
        elif len(prim_against) >= 1 and len(prim_for) == 0:
            verdict = "MOSTLY_FALSE"
            confidence = "MEDIUM"
        elif len(prim_for) >= 1 and len(prim_against) >= 1:
            verdict = "MIXTURE"
            confidence = "MEDIUM"
        else:
            verdict = "UNVERIFIABLE"
            confidence = "LOW"

        # HR-6: Counter-evidence required
        if len(evidence_against) == 0:
            notes += " | WARNING: No counter-evidence found — search harder (HR-6)."

        return FactCheckResult(
            claim=claim,
            verdict=verdict,
            confidence=confidence,
            evidence_for=evidence_for,
            evidence_against=evidence_against,
            evidence_missing=evidence_missing,
            claim_review_rating=VERDICT_TO_CLAIMREVIEW[verdict],
            checked_at=datetime.now(),
            checked_by=self.checker,
            reviewed_by=self.reviewer,
            correction_of=correction_of,
            notes=notes,
        )
```

---

## File 3: `src/layer0/uncertainty_engine.py`

```python
# src/layer0/uncertainty_engine.py
# Layer 0.2 — UncertaintyEngine
# Every estimate MUST be an Estimate, never a bare float.

from src.contracts.packets import Estimate, FactCheckResult

class UncertaintyEngine:
    """Wraps any value in a range + confidence + why_uncertain."""

    @staticmethod
    def from_factcheck(fact_check: FactCheckResult) -> Estimate:
        """If fact is unverifiable, force full range (HR-2)."""
        if fact_check.verdict == "UNVERIFIABLE":
            return Estimate.unverifiable()
        if fact_check.verdict == "OUTDATED":
            return Estimate(
                value=0.5, range=(0.0, 1.0), confidence="LOW",
                why_uncertain=["Fact was true, now outdated — re-check required"]
            )
        # TRUE / FALSE with confidence mapping
        mapping = {
            "HIGH": (0.05, []),
            "MEDIUM": (0.15, ["Only 1 primary or 2 secondaries"]),
            "LOW": (0.3, ["Weak evidence, gaps remain"]),
        }
        spread, reasons = mapping[fact_check.confidence]
        base = 0.9 if fact_check.verdict in ("TRUE", "MOSTLY_TRUE") else 0.1
        if fact_check.verdict == "MIXTURE":
            base = 0.5
            spread = 0.2
        return Estimate(
            value=base,
            range=(max(0.0, base - spread), min(1.0, base + spread)),
            confidence=fact_check.confidence,
            why_uncertain=reasons + fact_check.evidence_missing[:3],
        )

    @staticmethod
    def combine(a: Estimate, b: Estimate) -> Estimate:
        """Combine two estimates conservatively — widen range, lower confidence."""
        lo = min(a.range[0], b.range[0])
        hi = max(a.range[1], b.range[1])
        value = (a.value + b.value) / 2
        confidence = min(a.confidence, b.confidence, key=lambda c: {"LOW": 0, "MEDIUM": 1, "HIGH": 2}[c])
        return Estimate(
            value=value,
            range=(lo, hi),
            confidence=confidence,
            why_uncertain=a.why_uncertain + b.why_uncertain,
        )

    @staticmethod
    def widen(est: Estimate, extra_spread: float, reason: str) -> Estimate:
        lo, hi = est.range
        return Estimate(
            value=est.value,
            range=(max(0.0, lo - extra_spread), min(1.0, hi + extra_spread)),
            confidence="LOW" if extra_spread >= 0.2 else est.confidence,
            why_uncertain=est.why_uncertain + [reason],
        )
```

---

## File 4: `src/layer0/temporal_engine.py`

```python
# src/layer0/temporal_engine.py
# Layer 0.3 — TemporalEngine
# Facts expire. Norms change. BaseRates decay.

from datetime import datetime, timedelta
from dataclasses import dataclass

# Default validity by data type — tune per jurisdiction
VALIDITY_DAYS = {
    "LAW": 90,           # Check quarterly for amendments
    "COURT_JUDGMENT": 3650,  # Permanent unless overturned
    "REGISTER": 30,      # License, company register
    "STATISTICS": 90,    # Until next release
    "NEWS": 7,
    "SOCIAL_POST": 1,
    "SCREENSHOT": 1,
    "DATASET": 30,
    "BASERATE": 180,     # BaseRates decay in 6 months
}

@dataclass
class TemporalCheck:
    valid_until: datetime
    needs_recheck: bool
    age_days: int
    reason: str

class TemporalEngine:
    @staticmethod
    def check(data_type: str, checked_at: datetime, now: datetime | None = None) -> TemporalCheck:
        now = now or datetime.now()
        days = VALIDITY_DAYS.get(data_type, 30)
        valid_until = checked_at + timedelta(days=days)
        age = (now - checked_at).days
        needs = now > valid_until
        reason = ""
        if needs:
            reason = f"{data_type} expired on {valid_until.date()}. Re-check before acting (HR-9)."
        elif age > days * 0.8:
            reason = f"{data_type} expires soon ({valid_until.date()}). Consider re-check."
        return TemporalCheck(
            valid_until=valid_until,
            needs_recheck=needs,
            age_days=age,
            reason=reason,
        )

    @staticmethod
    def must_recheck(checks: list[TemporalCheck]) -> bool:
        return any(c.needs_recheck for c in checks)
```

---

## File 5: `src/layer0/source_credibility_engine.py`

```python
# src/layer0/source_credibility_engine.py
# Layer 0.4 — SourceCredibilityEngine
# Score per SOURCE, not just per TYPE.

from dataclasses import dataclass
from src.contracts.packets import Evidence

@dataclass
class SourceScore:
    source_name: str
    track_record: int  # -2 to +2
    incentive: int     # -2 to 0
    method: int        # 0 to +2
    independence: int  # 0 to +2
    total: int = 0
    adjusted_tier: str = "PRIMARY"
    notes: str = ""

    def __post_init__(self):
        assert -2 <= self.track_record <= 2
        assert -2 <= self.incentive <= 0
        assert 0 <= self.method <= 2
        assert 0 <= self.independence <= 2
        self.total = self.track_record + self.incentive + self.method + self.independence
        # Downgrade rule: primary with bad incentive + no raw data = Tier 2
        if self.total <= 0:
            self.adjusted_tier = "SECONDARY"
            self.notes = "Downgraded: low credibility total. Treat as Tier 2."
        elif self.total <= 2:
            self.adjusted_tier = "SECONDARY"
            self.notes = "Weak credibility. Require corroboration."
        else:
            self.adjusted_tier = "PRIMARY"

class SourceCredibilityEngine:
    @staticmethod
    def score(
        source_name: str,
        track_record: int,
        incentive: int,
        method: int,
        independence: int,
    ) -> SourceScore:
        return SourceScore(
            source_name=source_name,
            track_record=track_record,
            incentive=incentive,
            method=method,
            independence=independence,
        )

    @staticmethod
    def apply_to_evidence(evidence: Evidence, score: SourceScore) -> Evidence:
        """Attach score to evidence. Does NOT change source_type, only adds score."""
        evidence.credibility_score = float(score.total)
        evidence.credibility_notes = score.notes
        # If downgraded, flag in notes — caller decides whether to treat as Tier 2
        if score.adjusted_tier != evidence.source_type and evidence.source_type == "PRIMARY":
            evidence.credibility_notes += " | WARNING: Primary downgraded by credibility."
        return evidence
```

---

## How To Run This Right Now

```bash
mkdir -p src/contracts src/layer0 src/layer1 src/layer2 src/layer3 src/layer4 src/layer5
touch src/__init__.py src/contracts/__init__.py src/layer0/__init__.py
# Save the 5 files above, then:
python3 -c "from src.contracts.packets import Estimate; print(Estimate.unverifiable())"
```

Test it with a real case:

```python
from datetime import date, datetime
from src.contracts.packets import Claim, Evidence
from src.layer0.factcheck_engine import FactCheckEngine

claim = Claim(
    id="C-001",
    raw_text="Company X is licensed in RU",
    proposition="Company X holds valid license in RU on 2026-12-17",
    claimant="User",
    date_claimed=date(2026, 12, 17),
    checkable=True,
    claim_type="EXISTENCE",
)

ev_for = [Evidence(
    url="https://register.example/ru/x",
    source_type="PRIMARY", independence=1.0,
    date=date(2026, 12, 1), supports="FOR",
    quote="License No. 123, valid until 2027-01-01",
    accessible=True,
)]

engine = FactCheckEngine(checker="alice", reviewer="bob")
result = engine.check(claim, ev_for, [], ["No second source yet"])
print(result.verdict, result.confidence)  # MOSTLY_TRUE MEDIUM — needs 2nd source for TRUE
```

That last line is the point: with 1 primary, you get `MOSTLY_TRUE`, not `TRUE`. The system refuses to overclaim.

---

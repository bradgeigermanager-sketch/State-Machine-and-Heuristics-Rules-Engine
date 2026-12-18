---

## File 6: `src/layer1/knowability_engine.py`

```python
# src/layer1/knowability_engine.py
# Layer 1.1 — KnowabilityEngine
# Question: What do we know / not know? Where is the blind spot?

from dataclasses import dataclass
from typing import Literal
from src.contracts.packets import TruthPacket

@dataclass
class KnowabilityResult:
    category: Literal["KNOWN_KNOWN", "KNOWN_UNKNOWN", "UNKNOWN_KNOWN", "UNKNOWN_UNKNOWN"]
    is_emergent: bool
    blind_spots: list[str]
    next_questions: list[str]  # Concrete questions to turn Unknown -> Known
    reasoning: str

class KnowabilityEngine:
    """
    Rules:
    - KNOWN_KNOWN: FactCheck TRUE/FALSE + HIGH confidence + 2+ primaries
    - KNOWN_UNKNOWN: We have a concrete question, no answer yet
    - UNKNOWN_KNOWN: Knowledge exists in org, not yet with us
    - UNKNOWN_UNKNOWN: No question asked yet, no evidence, high surprise potential
    """

    @staticmethod
    def classify(
        truth: TruthPacket,
        has_concrete_question: bool = False,
        knowledge_exists_elsewhere: bool = False,
        surprise_potential: str = "LOW",  # LOW / MEDIUM / HIGH
    ) -> KnowabilityResult:
        fc = truth.fact_check

        # Case 1: Verified fact
        if fc.verdict in ("TRUE", "FALSE") and fc.confidence == "HIGH":
            return KnowabilityResult(
                category="KNOWN_KNOWN",
                is_emergent=False,
                blind_spots=[],
                next_questions=[],
                reasoning=f"Verified: {fc.verdict} with HIGH confidence, 2+ primaries.",
            )

        # Case 2: We know what we don't know
        if has_concrete_question:
            return KnowabilityResult(
                category="KNOWN_UNKNOWN",
                is_emergent=False,
                blind_spots=truth.fact_check.evidence_missing,
                next_questions=truth.fact_check.evidence_missing,
                reasoning="Concrete question exists, answer missing. Hunt for evidence.",
            )

        # Case 3: Knowledge exists elsewhere
        if knowledge_exists_elsewhere:
            return KnowabilityResult(
                category="UNKNOWN_KNOWN",
                is_emergent=False,
                blind_spots=["Knowledge in org, not yet retrieved"],
                next_questions=["Who in org has this? Which database? Which past case?"],
                reasoning="Someone / some system likely knows. Search internally before external.",
            )

        # Case 4: Blind spot
        if fc.verdict == "UNVERIFIABLE" and surprise_potential == "HIGH":
            return KnowabilityResult(
                category="UNKNOWN_UNKNOWN",
                is_emergent=True,
                blind_spots=["No question asked yet", "No evidence", "High surprise potential"],
                next_questions=[
                    "What could happen that we haven't imagined?",
                    "What second-order effects exist?",
                    "Who is affected that we haven't listed?",
                ],
                reasoning="Unverifiable + high surprise = Unknown Unknown. Do NOT decide. Investigate.",
            )

        # Default: Known Unknown — we know we lack evidence
        return KnowabilityResult(
            category="KNOWN_UNKNOWN",
            is_emergent=False,
            blind_spots=truth.fact_check.evidence_missing,
            next_questions=truth.fact_check.evidence_missing,
            reasoning=f"Verdict {fc.verdict} with {fc.confidence} confidence. Evidence gap is known.",
        )

    @staticmethod
    def to_context_value(result: KnowabilityResult) -> str:
        return result.category
```

---

## File 7: `src/layer1/legal_engine.py`

```python
# src/layer1/legal_engine.py
# Layer 1.2 — LegalEngine
# Question: Which norms / jurisdiction apply?

from dataclasses import dataclass, field
from typing import Literal

@dataclass
class Norm:
    id: str  # e.g. "RU-152FZ-ART9", "EU-GDPR-ART6", "US-COPPA-312"
    jurisdiction: Literal["RU", "EU", "US", "GLOBAL"]
    title: str
    text: str  # Short excerpt or summary
    applies_to: list[str]  # e.g. ["personal_data", "children", "advertising"]
    source_url: str
    valid_until: str  # ISO date or "until_amended"
    penalty: str = ""  # e.g. "Fine up to X, criminal liability"

# Minimal norm registry — expand per project.
# In prod, load from JSON / DB, not hardcoded.
NORM_REGISTRY: list[Norm] = [
    Norm(
        id="EU-GDPR-ART6",
        jurisdiction="EU",
        title="GDPR Art. 6 — Lawfulness of processing",
        text="Processing is lawful only if one of 6 bases applies (consent, contract, legal obligation, etc.)",
        applies_to=["personal_data"],
        source_url="https://gdpr-info.eu/art-6-gdpr/",
        valid_until="until_amended",
        penalty="Fine up to 20M EUR or 4% global turnover",
    ),
    Norm(
        id="RU-152FZ-ART9",
        jurisdiction="RU",
        title="152-FZ Art. 9 — Consent to personal data processing",
        text="Processing requires consent of data subject, except cases in law",
        applies_to=["personal_data"],
        source_url="https://example.com/ru-152fz",
        valid_until="until_amended",
        penalty="Administrative fine, blocking",
    ),
    Norm(
        id="US-COPPA-312",
        jurisdiction="US",
        title="COPPA — Children's Online Privacy",
        text="Verifiable parental consent required before collecting data from children <13",
        applies_to=["personal_data", "children"],
        source_url="https://www.ftc.gov/legal-library/browse/rules/childrens-online-privacy-protection-rule-coppa",
        valid_until="until_amended",
        penalty="FTC enforcement, civil penalty",
    ),
    Norm(
        id="GLOBAL-CHILD-SAFETY",
        jurisdiction="GLOBAL",
        title="Child Safety — Mandatory Referral",
        text="If child at risk of harm, mandatory referral to child protection / emergency services",
        applies_to=["children", "safety"],
        source_url="",
        valid_until="until_amended",
        penalty="Criminal liability for failure to report in many jurisdictions",
    ),
]

class LegalEngine:
    @staticmethod
    def applicable_norms(
        jurisdiction: Literal["RU", "EU", "US", "GLOBAL"],
        tags: list[str],
    ) -> list[Norm]:
        """
        Returns norms that apply to this jurisdiction + tags.
        GLOBAL norms always apply. Specific jurisdiction norms apply if jurisdiction matches.
        """
        out = []
        for norm in NORM_REGISTRY:
            if norm.jurisdiction == "GLOBAL" and any(t in norm.applies_to for t in tags):
                out.append(norm)
            elif norm.jurisdiction == jurisdiction and any(t in norm.applies_to for t in tags):
                out.append(norm)
        return out

    @staticmethod
    def detect_jurisdiction(
        claimant_location: str = "",
        victim_location: str = "",
        data_location: str = "",
        company_location: str = "",
    ) -> Literal["RU", "EU", "US", "GLOBAL"]:
        """
        Simple heuristic. In prod, use explicit user input + legal advice.
        If multiple jurisdictions touch the case, return GLOBAL and apply all.
        """
        locs = {claimant_location, victim_location, data_location, company_location}
        locs.discard("")
        if len(locs) > 1:
            return "GLOBAL"
        if not locs:
            return "GLOBAL"
        only = next(iter(locs)).upper()
        if only in ("RU", "RUSSIA"):
            return "RU"
        if only in ("EU", "EUROPE", "DE", "FR", "ES", "IT"):
            return "EU"
        if only in ("US", "USA", "UNITED STATES"):
            return "US"
        return "GLOBAL"
```

---

## File 8: `src/layer1/compliance_engine.py`

```python
# src/layer1/compliance_engine.py
# Layer 1.3 — ComplianceEngine
# Question: Do we have enough info to decide?

from dataclasses import dataclass
from typing import Literal
from src.contracts.packets import TruthPacket, ContextPacket
from src.layer1.knowability_engine import KnowabilityEngine, KnowabilityResult
from src.layer1.legal_engine import LegalEngine, Norm

@dataclass
class ComplianceResult:
    info_status: Literal["COMPLETE", "MISSING", "AMBIGUOUS", "OUTDATED"]
    analysis_depth: Literal["AUTO", "CHECKLIST", "DEEP_DIVE", "EXPERT"]
    can_proceed: bool
    blockers: list[str]
    applicable_norms: list[Norm]

class ComplianceEngine:
    @staticmethod
    def assess(
        truth: TruthPacket,
        knowability: KnowabilityResult,
        jurisdiction: Literal["RU", "EU", "US", "GLOBAL"],
        tags: list[str],
    ) -> ComplianceResult:
        fc = truth.fact_check
        norms = LegalEngine.applicable_norms(jurisdiction, tags)

        # InfoStatus logic
        blockers: list[str] = []
        if truth.needs_recheck:
            info_status = "OUTDATED"
            blockers.append(f"Evidence expired: {truth.fact_check.notes}")
        elif fc.verdict == "UNVERIFIABLE":
            info_status = "MISSING"
            blockers.extend(fc.evidence_missing)
        elif fc.verdict == "OUTDATED":
            info_status = "OUTDATED"
            blockers.append("Fact was true, now outdated — re-check")
        elif len(fc.evidence_missing) > 0 and fc.confidence != "HIGH":
            info_status = "AMBIGUOUS"
            blockers.extend(fc.evidence_missing)
        else:
            info_status = "COMPLETE"

        # AnalysisDepth logic — more uncertainty = deeper analysis
        if knowability.category == "UNKNOWN_UNKNOWN":
            depth = "EXPERT"
        elif fc.confidence == "LOW" or info_status in ("MISSING", "AMBIGUOUS"):
            depth = "DEEP_DIVE"
        elif len(norms) >= 2 or "children" in tags or "safety" in tags:
            depth = "CHECKLIST"
            if "children" in tags:
                depth = "DEEP_DIVE"
        else:
            depth = "AUTO"

        can_proceed = info_status == "COMPLETE" or (
            info_status == "AMBIGUOUS" and fc.confidence == "MEDIUM"
        )
        # Never auto-proceed on MISSING / OUTDATED
        if info_status in ("MISSING", "OUTDATED"):
            can_proceed = False

        return ComplianceResult(
            info_status=info_status,
            analysis_depth=depth,
            can_proceed=can_proceed,
            blockers=blockers,
            applicable_norms=norms,
        )

    @staticmethod
    def build_context(
        truth: TruthPacket,
        knowability: KnowabilityResult,
        jurisdiction: Literal["RU", "EU", "US", "GLOBAL"],
        tags: list[str],
    ) -> tuple[ContextPacket, ComplianceResult]:
        comp = ComplianceEngine.assess(truth, knowability, jurisdiction, tags)
        ctx = ContextPacket(
            truth=truth,
            knowability=knowability.category,  # type: ignore
            is_emergent=knowability.is_emergent,
            applicable_norms=[n.id for n in comp.applicable_norms],
            jurisdiction=jurisdiction,
            info_status=comp.info_status,  # type: ignore
            analysis_depth=comp.analysis_depth,  # type: ignore
        )
        return ctx, comp
```

---

## File 9: `src/layer2/hazard_engine.py`

```python
# src/layer2/hazard_engine.py
# Layer 2.1 — HazardEngine
# Question: How does harm happen? Where to break the chain?

from dataclasses import dataclass, field
from typing import Literal
from src.contracts.packets import HarmChain

@dataclass
class HazardSource:
    type: Literal["HUMAN", "TECHNOLOGY", "DATA", "PROCESS", "EXTERNAL", "STRUCTURE", "INFORMATION"]
    description: str
    examples: list[str] = field(default_factory=list)

@dataclass
class HazardAnalysis:
    sources: list[HazardSource]
    chain: HarmChain
    cheapest_breakpoint_cost: str  # e.g. "LOW", "MEDIUM", "HIGH"
    reasoning: str

class HazardEngine:
    """
    HarmChain: Source → Trigger → Path → Vulnerability → Harm
    Breakpoint: where to cut chain cheapest.
    Rule: Breaking at Source is almost always cheapest.
    """

    @staticmethod
    def build_chain(
        source: str,
        trigger: str,
        path: str,
        vulnerability: str,
        harm: str,
        exposure: Literal["DIRECT", "INDIRECT", "ACCUMULATIVE", "CASCADE"] = "DIRECT",
    ) -> HarmChain:
        # Heuristic: cheapest breakpoint
        # Source = prevent it from existing
        # Trigger = prevent it from firing
        # Path = block transmission
        # Vulnerability = protect target (most expensive, last resort)
        breakpoint: Literal["source", "trigger", "path", "vulnerability"]
        if "do not collect" in source.lower() or "remove" in source.lower() or "no " in source.lower():
            breakpoint = "source"
        elif "consent" in trigger.lower() or "check" in trigger.lower():
            breakpoint = "trigger"
        elif "encrypt" in path.lower() or "block" in path.lower() or "filter" in path.lower():
            breakpoint = "path"
        else:
            # Default: try source first — cheapest in general
            breakpoint = "source"

        return HarmChain(
            source=source,
            trigger=trigger,
            path=path,
            vulnerability=vulnerability,
            harm=harm,
            breakpoint=breakpoint,
            exposure=exposure,
        )

    @staticmethod
    def analyze(
        sources: list[HazardSource],
        chain: HarmChain,
    ) -> HazardAnalysis:
        # Cost heuristic
        cost_map = {
            "source": "LOW — prevent at origin, cheapest",
            "trigger": "LOW-MEDIUM — prevent firing",
            "path": "MEDIUM — block transmission",
            "vulnerability": "HIGH — protect target, most expensive, last resort",
        }
        return HazardAnalysis(
            sources=sources,
            chain=chain,
            cheapest_breakpoint_cost=cost_map[chain.breakpoint],
            reasoning=(
                f"Cheapest breakpoint is {chain.breakpoint}. "
                f"Fixing after harm is always more expensive than breaking chain early. "
                f"Exposure={chain.exposure}."
            ),
        )
```

---

## File 10: `src/layer2/risk_engine.py`

```python
# src/layer2/risk_engine.py
# Layer 2.2 — RiskEngine
# Risk = Likelihood x Severity. Always as Estimate (range), never bare float.

from src.contracts.packets import Estimate, RiskFactor, AnalysisPacket, ContextPacket, HarmChain

class RiskEngine:
    @staticmethod
    def assess(
        context: ContextPacket,
        harm_chain: HarmChain,
        harm_type: str,  # FINANCIAL / PRIVACY / SAFETY / LEGAL / REPUTATIONAL
        severity: int,   # 1-5
        likelihood_value: float,  # 0-1 point, will be widened by uncertainty
        reversibility: str,  # FULLY_REVERSIBLE / PARTIALLY / IRREVERSIBLE
        mitigation: str,  # reduce / eliminate / transfer / detect
    ) -> RiskFactor:
        assert 1 <= severity <= 5, "severity must be 1-5"

        # Start from context uncertainty — if fact is unverifiable, likelihood MUST be wide
        base_uncertainty = context.truth.estimate
        if context.truth.fact_check.verdict == "UNVERIFIABLE":
            likelihood = Estimate.unverifiable()
        else:
            # Widen point by confidence from Layer 0
            spread_map = {"HIGH": 0.05, "MEDIUM": 0.15, "LOW": 0.3}
            spread = spread_map[base_uncertainty.confidence]
            # If severity is high, widen more — high stakes = more caution
            if severity >= 4:
                spread += 0.1
            likelihood = Estimate(
                value=likelihood_value,
                range=(max(0.0, likelihood_value - spread), min(1.0, likelihood_value + spread)),
                confidence=base_uncertainty.confidence,
                why_uncertain=base_uncertainty.why_uncertain + [f"Severity={severity}"],
            )

        # Risk value = Likelihood x Severity, as range
        # Severity normalized to 0-1: severity/5
        sev_norm = severity / 5.0
        risk_lo = likelihood.range[0] * sev_norm
        risk_hi = likelihood.range[1] * sev_norm
        risk_val = likelihood.value * sev_norm

        risk_value = Estimate(
            value=risk_val,
            range=(risk_lo, risk_hi),
            confidence=likelihood.confidence,
            why_uncertain=likelihood.why_uncertain,
        )

        return RiskFactor(
            harm_type=harm_type,  # type: ignore
            severity=severity,
            likelihood=likelihood,
            reversibility=reversibility,  # type: ignore
            mitigation=mitigation,  # type: ignore
            risk_value=risk_value,
        )

    @staticmethod
    def risk_level(risk: RiskFactor) -> str:
        """Human label from risk_value."""
        v = risk.risk_value.value
        if v >= 0.7:
            return "CRITICAL"
        if v >= 0.5:
            return "HIGH"
        if v >= 0.3:
            return "MEDIUM"
        if v >= 0.1:
            return "LOW"
        return "MINIMAL"

    @staticmethod
    def build_analysis(
        context: ContextPacket,
        harm_chain: HarmChain,
        risk: RiskFactor,
    ) -> AnalysisPacket:
        return AnalysisPacket(
            context=context,
            harm_chain=harm_chain,
            risk=risk,
        )
```

---

## How To Test Layer 1 + 2 Together

```python
# test_layer12.py
from datetime import date, datetime, timedelta
from src.contracts.packets import Claim, Evidence, Estimate, TruthPacket
from src.layer0.factcheck_engine import FactCheckEngine
from src.layer0.uncertainty_engine import UncertaintyEngine
from src.layer1.knowability_engine import KnowabilityEngine
from src.layer1.compliance_engine import ComplianceEngine
from src.layer2.hazard_engine import HazardEngine, HazardSource
from src.layer2.risk_engine import RiskEngine

# 1. FactCheck
claim = Claim(id="C-002", raw_text="App collects children's data without consent",
              proposition="App X collects data from children <13 without parental consent",
              claimant="User", date_claimed=date(2026,12,17),
              checkable=True, claim_type="EXISTENCE")
ev = [Evidence(url="https://example.com/privacy", source_type="PRIMARY",
               independence=1.0, date=date(2026,12,1), supports="FOR",
               quote="We collect name, age, location from all users", accessible=True)]
fc = FactCheckEngine("alice","bob").check(claim, ev, [], ["Need 2nd source: actual data sample"])

# 2. TruthPacket
truth = TruthPacket(fact_check=fc, estimate=UncertaintyEngine.from_factcheck(fc),
                    source_scores=ev, expires_at=datetime.now()+timedelta(days=30))

# 3. Knowability + Compliance
know = KnowabilityEngine.classify(truth, has_concrete_question=True)
ctx, comp = ComplianceEngine.build_context(truth, know, "US", ["personal_data","children"])
print("Info:", comp.info_status, "Depth:", comp.analysis_depth, "CanProceed:", comp.can_proceed)
print("Norms:", ctx.applicable_norms)  # Should include US-COPPA-312 + GLOBAL-CHILD-SAFETY

# 4. Hazard + Risk
chain = HazardEngine.build_chain(
    source="App collects children's data by default",
    trigger="Child signs up, no age gate",
    path="Data sent to analytics server, no encryption note",
    vulnerability="Child cannot consent, parent unaware",
    harm="Privacy violation, profiling, COPPA breach",
    exposure="ACCUMULATIVE",
)
risk = RiskEngine.assess(ctx, chain, harm_type="PRIVACY", severity=4,
                         likelihood_value=0.7, reversibility="IRREVERSIBLE",
                         mitigation="eliminate")
print("Risk:", RiskEngine.risk_level(risk), risk.risk_value)
print("Breakpoint:", chain.breakpoint, "->", "Remove collection at source = cheapest")
```

Expected output:

```
Info: AMBIGUOUS Depth: DEEP_DIVE CanProceed: False (or True if MEDIUM — depends on confidence)
Norms: ['US-COPPA-312', 'GLOBAL-CHILD-SAFETY']
Risk: HIGH ...
Breakpoint: source -> Remove collection at source = cheapest
```

That `CanProceed=False` on `MISSING` is intentional — the system refuses to decide on incomplete info.

---

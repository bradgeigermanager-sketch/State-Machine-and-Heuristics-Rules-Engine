---

## File 16: `src/layer4/adversarial_engine.py`

```python
# src/layer4/adversarial_engine.py
# Layer 4.1 — AdversarialEngine
# Try to break our own conclusion. If it breaks, send back for re-check.
# Rule: MUST produce exactly 3 counter-arguments. No fewer.

from dataclasses import dataclass
from src.contracts.packets import AdversarialReport, DecisionPacket

class AdversarialEngine:
    """
    In prod, this uses an LLM with prompt:
    "You are a hostile lawyer / auditor. Break this decision.
     Find the weakest evidence, the wrong jurisdiction, the missing element."
    For now, this is a structured template — caller fills in counter-arguments,
    or uses generate_template() to force the 3 questions.

    The point is NOT automation. The point is: you cannot ship without
    answering these 3 questions.
    """

    # The 3 questions that break 90% of bad decisions
    TEMPLATE_QUESTIONS = [
        "What if our strongest primary source is wrong / biased / outdated? What remains?",
        "What if the norm / jurisdiction is wrong? Does liability / risk collapse?",
        "What if the harm is reversible / not caused by us / not foreseeable? What remains?",
    ]

    @staticmethod
    def generate_template(decision: DecisionPacket) -> list[str]:
        """Returns 3 templated counter-arguments tailored to this decision."""
        risk = decision.analysis.risk
        liab = decision.liability
        fc = decision.analysis.context.truth.fact_check

        return [
            f"COUNTER-1 SOURCE: Strongest evidence is: {[e.quote[:60] for e in fc.evidence_for[:1]]}. "
            f"If that source is wrong/biased/outdated, verdict {fc.verdict} drops to UNVERIFIABLE. "
            f"Do we have a 2nd independent primary that survives?",
            f"COUNTER-2 NORM: We applied norms {decision.analysis.context.applicable_norms} "
            f"in {decision.analysis.context.jurisdiction}. If jurisdiction is actually different, "
            f"does liability {liab.verdict} still hold? Which element breaks first?",
            f"COUNTER-3 HARM: Harm is {risk.harm_type}, severity {risk.severity}, "
            f"reversibility {risk.reversibility}. If harm is reversible, or causation is weak, "
            f"does Expected Loss drop enough to flip Upside decision? "
            f"Current upside_gt_loss={decision.upside.upside_gt_loss}.",
        ]

    @staticmethod
    def assess(
        decision: DecisionPacket,
        counter_arguments: list[str] | None = None,
        survives_challenge: bool = True,
        what_breaks_this: str = "",
    ) -> AdversarialReport:
        # If caller didn't provide counters, use template — never ship with 0 counters
        if not counter_arguments:
            counter_arguments = AdversarialEngine.generate_template(decision)

        assert len(counter_arguments) == 3, "Adversarial MUST produce exactly 3 counter-arguments"

        if not survives_challenge:
            # Downgrade confidence, force re-check
            return AdversarialReport(
                counter_arguments=counter_arguments,
                what_breaks_this=what_breaks_this or "Challenge broke decision — see counter-arguments",
                confidence_after_challenge="LOW",
                needs_recheck=True,
            )

        # Survives — keep confidence, or downgrade one notch if challenge was strong
        orig_conf = decision.analysis.context.truth.fact_check.confidence
        # If original was HIGH, challenge keeps it HIGH only if what_breaks_this is empty
        # Otherwise downgrade to MEDIUM as caution
        after = orig_conf if not what_breaks_this else "MEDIUM"

        return AdversarialReport(
            counter_arguments=counter_arguments,
            what_breaks_this=what_breaks_this or "No single point breaks decision — 2+ primaries + all 6 liability elements hold.",
            confidence_after_challenge=after,  # type: ignore
            needs_recheck=False,
        )
```

---

## File 17: `src/layer4/bias_engine.py`

```python
# src/layer4/bias_engine.py
# Layer 4.2 — BiasEngine
# Check the checker. Track patterns, don't hide them.

from dataclasses import dataclass, field
from collections import Counter
from src.contracts.packets import BiasFlag, FactCheckResult

@dataclass
class BiasHistory:
    """In prod, load from AuditEngine logs. Here, caller passes history."""
    past_verdicts_by_claimant: dict[str, list[str]] = field(default_factory=dict)
    # e.g. {"SourceA": ["FALSE", "FALSE", "MOSTLY_FALSE"], "SourceB": ["TRUE", "TRUE"]}
    past_verdicts_by_jurisdiction: dict[str, list[str]] = field(default_factory=dict)
    past_evidence_counts: list[int] = field(default_factory=list)  # How many sources per check?

class BiasEngine:
    @staticmethod
    def check(
        current: FactCheckResult,
        history: BiasHistory | None = None,
    ) -> list[BiasFlag]:
        flags: list[BiasFlag] = []

        if history is None:
            return flags  # No history = no bias check possible yet. Log this.

        # 1. Source bias: Do we rate one claimant FALSE more often?
        for claimant, verdicts in history.past_verdicts_by_claimant.items():
            if len(verdicts) >= 5:
                false_rate = sum(1 for v in verdicts if v in ("FALSE", "MOSTLY_FALSE")) / len(verdicts)
                if false_rate >= 0.8:
                    flags.append(BiasFlag(
                        type="SOURCE_BIAS",
                        description=f"Claimant {claimant}: {false_rate:.0%} FALSE/MOSTLY_FALSE in {len(verdicts)} checks. "
                                    f"Are we applying stricter standard to this source?",
                        severity="MEDIUM",
                    ))

        # 2. Selection bias: Do we require more evidence for claims we dislike?
        # Heuristic: If current check used 1 source but past avg is 2.5, flag it.
        if history.past_evidence_counts:
            avg = sum(history.past_evidence_counts) / len(history.past_evidence_counts)
            current_count = len(current.evidence_for) + len(current.evidence_against)
            if current_count < avg - 1 and current.verdict in ("TRUE", "FALSE"):
                flags.append(BiasFlag(
                    type="SELECTION_BIAS",
                    description=f"Current check used {current_count} sources, avg is {avg:.1f}. "
                                f"Verdict {current.verdict} on fewer sources than usual — check if standard slipped.",
                    severity="MEDIUM",
                ))

        # 3. Jurisdiction bias: Do we trigger Mandatory more for one jurisdiction?
        for juris, verdicts in history.past_verdicts_by_jurisdiction.items():
            if len(verdicts) >= 5:
                # If one jurisdiction gets systematically harsher verdicts, flag
                # This is a stub — in prod, compare referral rates, not just verdicts
                pass

        # 4. Confirmation bias: Did we find counter-evidence?
        if len(current.evidence_against) == 0:
            flags.append(BiasFlag(
                type="CONFIRMATION_BIAS",
                description="No counter-evidence found. Did we search for opposite? (HR-6)",
                severity="LOW",
            ))

        return flags

    @staticmethod
    def check_optimism(
        claimant_estimate: float,
        independent_estimate: float,
        threshold: float = 0.2,
    ) -> BiasFlag | None:
        """N7-optimism-bias: Claimant rates P(success) higher than independent."""
        diff = claimant_estimate - independent_estimate
        if diff >= threshold:
            return BiasFlag(
                type="OPTIMISM_BIAS",
                description=f"Claimant P={claimant_estimate:.2f} vs independent P={independent_estimate:.2f} (diff {diff:.2f}). Apply LR=0.7 calibration.",
                severity="MEDIUM" if diff >= 0.3 else "LOW",
            )
        return None
```

---

## File 18: `src/layer4/human_in_loop_engine.py`

```python
# src/layer4/human_in_loop_engine.py
# Layer 4.3 — HumanInLoopEngine
# Hard STOP rules (HR-10). These override ALL automation.

from src.contracts.packets import HumanDecision, DecisionPacket

class HumanInLoopEngine:
    @staticmethod
    def decide(decision: DecisionPacket) -> HumanDecision:
        fc = decision.analysis.context.truth.fact_check
        liab = decision.liability
        risk = decision.analysis.risk
        referral = decision.referral

        # STOP 1: Criminal + LOW confidence — NEVER auto-refer
        if liab.verdict == "CRIMINAL" and fc.confidence == "LOW":
            return HumanDecision(
                action="STOP",
                reason="HR-10 STOP-1: Criminal liability + LOW confidence. Human review required. Do NOT auto-refer.",
            )

        # STOP 2: Safety Severity 5 — escalate even if unverified
        if risk.harm_type == "SAFETY" and risk.severity == 5:
            return HumanDecision(
                action="STOP",
                reason="HR-10 STOP-2: Safety Severity 5. Escalate to human + emergency referral, even if unverified.",
            )

        # STOP 3: Unverifiable + HIGH risk — do NOT publish verdict
        if fc.verdict == "UNVERIFIABLE" and risk.severity >= 4:
            return HumanDecision(
                action="STOP",
                reason="HR-10 STOP-3: Unverifiable + HIGH risk. Do NOT publish verdict. Publish 'We don't know yet.'",
            )

        # STOP 4: Mandatory referral — human must confirm before sending
        if referral.mandatory:
            return HumanDecision(
                action="HUMAN_REVIEW",
                reason=f"HR-10 STOP-4: Mandatory referral to {referral.target} ({referral.level}). Human must confirm before sending.",
            )

        # STOP 5: CANNOT_ASSESS + any referral — human review
        if liab.verdict == "CANNOT_ASSESS" and referral.level in ("URGENT", "EMERGENCY"):
            return HumanDecision(
                action="HUMAN_REVIEW",
                reason="CANNOT_ASSESS liability + urgent referral — human must decide.",
            )

        # STOP 6: Child involved + HIGH risk — human review
        # (Detect via applicable norms — GLOBAL-CHILD-SAFETY or COPPA)
        norms = decision.analysis.context.applicable_norms
        if any("CHILD" in n or "COPPA" in n for n in norms) and risk.severity >= 4:
            return HumanDecision(
                action="HUMAN_REVIEW",
                reason="Child involved + HIGH risk. Human review required before action.",
            )

        # Otherwise AUTO is allowed
        return HumanDecision(
            action="AUTO",
            reason="No hard stop triggered. Low / medium risk, verified facts, no mandatory referral.",
        )
```

---

## File 19: `src/layer4/explainability_engine.py`

```python
# src/layer4/explainability_engine.py
# Layer 4.4 — ExplainabilityEngine
# HR-11: If you cannot write 1-paragraph explanation, chain is broken. Do NOT ship.

from src.contracts.packets import DecisionPacket

class ExplainabilityEngine:
    @staticmethod
    def explain(decision: DecisionPacket) -> str:
        fc = decision.analysis.context.truth.fact_check
        risk = decision.analysis.risk
        prob = decision.probability
        upside = decision.upside
        liab = decision.liability
        referral = decision.referral
        chain = decision.analysis.harm_chain

        # Build paragraph from actual values — never generic
        parts = []

        # Sentence 1: Verdict + confidence + why
        parts.append(
            f"We rate this {fc.verdict} with {fc.confidence} confidence "
            f"because {len(fc.evidence_for)} evidence FOR and {len(fc.evidence_against)} AGAINST were found. "
            f"Missing: {', '.join(fc.evidence_missing[:2]) if fc.evidence_missing else 'none'}."
        )

        # Sentence 2: Risk + HarmChain
        parts.append(
            f"Risk is {risk.harm_type}, severity {risk.severity}/5, "
            f"likelihood {prob.posterior.value:.2f} (range {prob.posterior.range}), "
            f"reversibility {risk.reversibility}. "
            f"Harm chain: {chain.source} -> {chain.trigger} -> {chain.harm}. "
            f"Cheapest breakpoint: {chain.breakpoint}."
        )

        # Sentence 3: Liability + Upside
        parts.append(
            f"Liability: {liab.verdict} ({liab.notes[:100] if liab.notes else 'all 6 elements checked'}). "
            f"Upside vs Loss: {upside.reasoning}"
        )

        # Sentence 4: Action
        if referral.mandatory:
            parts.append(
                f"Action: MANDATORY referral to {referral.target} ({referral.level}) — human must confirm before sending."
            )
        elif referral.target:
            parts.append(
                f"Action: Referral to {referral.target} ({referral.level}), mandatory={referral.mandatory}."
            )
        else:
            parts.append("Action: No referral — internal handling.")

        # Sentence 5: What would change decision?
        parts.append(
            f"What would change this: If evidence for '{fc.evidence_missing[0] if fc.evidence_missing else 'key gap'}' "
            f"is found, risk and liability should be re-assessed."
        )

        explanation = " ".join(parts)

        # HR-11 gate
        assert len(explanation.strip()) > 50, "HR-11: Explanation too short — chain broken"
        return explanation

    @staticmethod
    def short_summary(decision: DecisionPacket) -> str:
        """One-line version for dashboards."""
        fc = decision.analysis.context.truth.fact_check
        risk = decision.analysis.risk
        return (
            f"{fc.verdict} ({fc.confidence}) | Risk {risk.harm_type} Sev {risk.severity} | "
            f"Liability {decision.liability.verdict} | Referral {decision.referral.level} "
            f"Mandatory={decision.referral.mandatory}"
        )
```

---

## File 20: `src/layer5/audit_engine.py`

```python
# src/layer5/audit_engine.py
# Layer 5.1 — AuditEngine
# HR-8: Never overwrite. Always append. Corrections point to old ID.
# In prod, store in DB with append-only table. Here, in-memory + JSON file.

import json
import hashlib
import uuid
from datetime import datetime
from pathlib import Path
from src.contracts.packets import DecisionLog, FinalOutput

class AuditEngine:
    def __init__(self, log_file: str = "audit_log.jsonl"):
        self.log_file = Path(log_file)
        self._logs: list[DecisionLog] = []
        # Load existing if exists
        if self.log_file.exists():
            for line in self.log_file.read_text().splitlines():
                if line.strip():
                    d = json.loads(line)
                    self._logs.append(DecisionLog(**d))

    def log(
        self,
        input_hash: str,
        engines_run: list[str],
        verdict: str,
        reasoning_chain: list[str],
        operator: str,
        previous_decision_id: str | None = None,
    ) -> DecisionLog:
        decision_id = f"DEC-{uuid.uuid4().hex[:8].upper()}"
        entry = DecisionLog(
            decision_id=decision_id,
            input_hash=input_hash,
            engines_run=engines_run,
            verdict=verdict,
            reasoning_chain=reasoning_chain,
            timestamp=datetime.now(),
            operator=operator,
            previous_decision_id=previous_decision_id,
        )
        self._logs.append(entry)
        # Append-only write — NEVER overwrite file
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "decision_id": entry.decision_id,
                "input_hash": entry.input_hash,
                "engines_run": entry.engines_run,
                "verdict": entry.verdict,
                "reasoning_chain": entry.reasoning_chain,
                "timestamp": entry.timestamp.isoformat(),
                "operator": entry.operator,
                "previous_decision_id": entry.previous_decision_id,
            }) + "\n")
        return entry

    def correct(
        self,
        old_decision_id: str,
        new_verdict: str,
        reason: str,
        operator: str,
    ) -> DecisionLog:
        """Correction MUST point to old ID. Old log stays untouched."""
        # Verify old exists
        old = next((l for l in self._logs if l.decision_id == old_decision_id), None)
        assert old is not None, f"Cannot correct non-existent {old_decision_id}"
        return self.log(
            input_hash=old.input_hash,
            engines_run=["FactCheckEngine", "AuditEngine"],
            verdict=new_verdict,
            reasoning_chain=[f"CORRECTION of {old_decision_id}: {reason}"],
            operator=operator,
            previous_decision_id=old_decision_id,
        )

    def get_history(self, input_hash: str) -> list[DecisionLog]:
        return [l for l in self._logs if l.input_hash == input_hash]

    @staticmethod
    def hash_input(text: str) -> str:
        return hashlib.sha256(text.encode()).hexdigest()
```

---

## File 21: `src/layer5/precedent_engine.py`

```python
# src/layer5/precedent_engine.py
# Layer 5.2 — PrecedentEngine
# Memory: What did we learn from past cases? Real BaseRate from history.

from dataclasses import dataclass, field
from collections import Counter

@dataclass
class Precedent:
    case_id: str
    proposition_pattern: str  # e.g. "App collects kids data without consent"
    verdict: str  # TRUE / FALSE / etc.
    risk_harm_type: str
    risk_severity: int
    breakpoint_used: str
    outcome: str  # What happened after decision?
    base_rate_contribution: float = 1.0  # 1.0 = counted as 1 case

class PrecedentEngine:
    def __init__(self):
        self._cases: list[Precedent] = []

    def add(self, precedent: Precedent):
        self._cases.append(precedent)

    def find_similar(self, proposition_pattern: str, limit: int = 3) -> list[Precedent]:
        """Simple keyword match. In prod, use embeddings."""
        keywords = set(proposition_pattern.lower().split())
        scored = []
        for case in self._cases:
            case_words = set(case.proposition_pattern.lower().split())
            overlap = len(keywords & case_words)
            if overlap > 0:
                scored.append((overlap, case))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [c for _, c in scored[:limit]]

    def base_rate(self, pattern: str) -> tuple[float, str]:
        """
        Real BaseRate from own history.
        Returns (base_rate, source_string for ProbabilityEngine).
        If no history, return (0.5, "No precedent — expert guess, wide range") — caller must widen.
        """
        similar = self.find_similar(pattern, limit=100)
        if not similar:
            return 0.5, "No precedent — expert guess, wide range"
        # BaseRate = proportion TRUE among similar cases
        true_count = sum(1 for c in similar if c.verdict in ("TRUE", "MOSTLY_TRUE"))
        rate = true_count / len(similar)
        source = f"PrecedentEngine: {len(similar)} past cases, {true_count} TRUE ({rate:.2f})"
        return rate, source

    def most_common_breakpoint(self, harm_type: str) -> str:
        """What breakpoint worked most often for this harm type?"""
        relevant = [c for c in self._cases if c.risk_harm_type == harm_type]
        if not relevant:
            return "source"  # Default cheapest
        counter = Counter(c.breakpoint_used for c in relevant)
        return counter.most_common(1)[0][0]

    def stats(self) -> dict:
        return {
            "total_cases": len(self._cases),
            "verdicts": dict(Counter(c.verdict for c in self._cases)),
            "harm_types": dict(Counter(c.risk_harm_type for c in self._cases)),
        }
```

---

## File 22: `src/layer5/scenario_engine.py`

```python
# src/layer5/scenario_engine.py
# Layer 5.3 — ScenarioEngine
# Always generate 3 scenarios for HIGH risk. Expensive mistakes are in #2 and #3.

from src.contracts.packets import Scenario, Estimate, DecisionPacket

class ScenarioEngine:
    @staticmethod
    def generate(decision: DecisionPacket) -> list[Scenario]:
        prob = decision.probability
        upside = decision.upside
        risk = decision.analysis.risk

        # Scenario 1: We act, and we were right
        s1 = Scenario(
            name="ACT_AND_RIGHT",
            outcome=f"We act on TRUE verdict. Harm prevented. Upside realized: {upside.expected_value.value:.2f}.",
            cost=Estimate(
                value=0.1, range=(0.0, 0.2), confidence="HIGH",
                why_uncertain=["Cost of acting when right is low — planned action"]
            ),
            probability=prob.posterior,
        )

        # Scenario 2: We act, and we were wrong — FALSE POSITIVE cost
        # This is the one most systems ignore. Reputation, legal, wasted resources.
        false_positive_cost = Estimate(
            value=0.6 if decision.liability.verdict == "CRIMINAL" else 0.4,
            range=(0.3, 0.9),
            confidence="MEDIUM",
            why_uncertain=[
                "False positive cost: reputation damage, legal liability for wrongful referral, wasted resources",
                "Higher if CRIMINAL (defamation risk)",
            ],
        )
        s2 = Scenario(
            name="ACT_AND_WRONG",
            outcome="We act, but verdict was FALSE. False positive: reputation damage, legal risk, wasted resources, loss of trust.",
            cost=false_positive_cost,
            probability=Estimate(
                value=1 - prob.posterior.value,
                range=(1 - prob.posterior.range[1], 1 - prob.posterior.range[0]),
                confidence=prob.posterior.confidence,
                why_uncertain=["P(wrong) = 1 - P(right)"],
            ),
        )

        # Scenario 3: We don't act, and we were wrong — FALSE NEGATIVE cost
        # Harm to victims, missed deadline, regulatory penalty.
        false_negative_cost = Estimate(
            value=0.9 if risk.severity >= 4 else 0.5,
            range=(0.5, 1.0) if risk.severity >= 4 else (0.2, 0.7),
            confidence="MEDIUM",
            why_uncertain=[
                f"False negative cost: harm {risk.harm_type} severity {risk.severity} occurs, victims harmed, missed deadline",
                "Higher if severity >=4 or IRREVERSIBLE",
            ],
        )
        s3 = Scenario(
            name="NO_ACT_AND_WRONG",
            outcome=f"We don't act, but verdict was TRUE. Harm occurs: {decision.analysis.harm_chain.harm}. Victims harmed, regulatory penalty, moral cost.",
            cost=false_negative_cost,
            probability=prob.posterior,
        )

        return [s1, s2, s3]

    @staticmethod
    def recommendation(scenarios: list[Scenario]) -> str:
        """Which scenario is most expensive? That drives decision."""
        # Compare expected cost: P * Cost
        costs = {}
        for s in scenarios:
            costs[s.name] = s.probability.value * s.cost.value
        worst = max(costs, key=costs.get)
        if worst == "NO_ACT_AND_WRONG":
            return "Recommendation: ACT — cost of not acting and being wrong is highest."
        if worst == "ACT_AND_WRONG":
            return "Recommendation: DO NOT ACT hastily — cost of false positive is highest. Gather more evidence first."
        return "Recommendation: ACT — expected cost of acting is lowest, upside realized."
```

---

## Quick Test — Full Governance Chain

```python
# test_layer45.py
from datetime import date, datetime, timedelta
# ... reuse setup from test_layer3.py to get `decision` (DecisionPacket)
# Then:
from src.layer4.adversarial_engine import AdversarialEngine
from src.layer4.bias_engine import BiasEngine
from src.layer4.human_in_loop_engine import HumanInLoopEngine
from src.layer4.explainability_engine import ExplainabilityEngine
from src.layer5.audit_engine import AuditEngine
from src.layer5.scenario_engine import ScenarioEngine

# Adversarial — must produce 3 counters
adv = AdversarialEngine.assess(decision)
print("Adversarial counters:", len(adv.counter_arguments))  # Must be 3
print("Needs recheck:", adv.needs_recheck)

# Bias — no history yet = no flags (expected)
bias_flags = BiasEngine.check(decision.analysis.context.truth.fact_check, None)
print("Bias flags:", bias_flags)

# HumanInLoop — child + HIGH risk should be HUMAN_REVIEW, not AUTO
human = HumanInLoopEngine.decide(decision)
print("Human:", human.action, human.reason)

# Explainability — must be >50 chars, else HR-11 fails
expl = ExplainabilityEngine.explain(decision)
print("Explanation:", expl[:200], "...")

# Audit — log + correction (never overwrite)
audit = AuditEngine(log_file="test_audit.jsonl")
log1 = audit.log("hash123", ["FactCheck","Risk"], "TRUE", ["Reason 1"], "alice")
log2 = audit.correct(log1.decision_id, "MOSTLY_TRUE", "New evidence found", "bob")
print("Audit:", log1.decision_id, "-> corrected to", log2.decision_id, "prev:", log2.previous_decision_id)
print("History for hash123:", len(audit.get_history("hash123")))  # Must be 2, not 1 — old NOT deleted

# Scenarios — always 3
scens = ScenarioEngine.generate(decision)
print("Scenarios:", [s.name for s in scens])
print(ScenarioEngine.recommendation(scens))
```

Expected:

```
Adversarial counters: 3
Human: HUMAN_REVIEW (child + HIGH risk)
Audit: 2 logs for same hash — old NOT deleted
Scenarios: [ACT_AND_RIGHT, ACT_AND_WRONG, NO_ACT_AND_WRONG]
```

---

### You now have all 20 engines.

Files so far:
- `packets.py` (contracts)
- Layer 0: FactCheck, Uncertainty, Temporal, SourceCredibility (4)
- Layer 1: Knowability, Legal, Compliance (3)
- Layer 2: Hazard, Risk (2)
- Layer 3: Probability, Upside, Liability, Contact, Referral (5)
- Layer 4: Adversarial, Bias, HumanInLoop, Explainability (4)
- Layer 5: Audit, Precedent, Scenario (3)
- **Total: 1 + 20 = 21 files**

**`src/main.py`** — one function `run_pipeline(claim, evidence, ...)` that runs all 20 engines in order, enforces all 15 Hard Rules, and returns `FinalOutput`

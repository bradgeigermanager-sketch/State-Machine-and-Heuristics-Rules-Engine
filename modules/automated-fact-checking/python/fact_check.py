"""Auditable claim assessment and cautious initial likelihood estimation.

No network access. No automatic truth determination. Numeric Bayesian updating
requires explicit, externally justified likelihood ratios.
"""
from dataclasses import dataclass
from enum import Enum
from math import isfinite
from typing import Optional, Tuple


class Verdict(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    MIXED = "MIXED"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    NOT_CHECKABLE = "NOT_CHECKABLE"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class PriorStatus(str, Enum):
    QUANTIFIED = "QUANTIFIED"
    UNQUANTIFIED_PRIOR = "UNQUANTIFIED_PRIOR"


@dataclass(frozen=True)
class Claim:
    exact_text: str
    claim_type: str
    operational_definition: Optional[str] = None
    reference_class: Optional[str] = None
    time_scope: Optional[str] = None
    geography: Optional[str] = None
    population: Optional[str] = None


@dataclass(frozen=True)
class PriorEstimate:
    status: PriorStatus
    probability: Optional[float]
    lower: Optional[float]
    upper: Optional[float]
    basis: str
    reference_class: Optional[str]


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    source_id: str
    source_lineage: str
    direction: str
    relevant: bool
    directness: str
    source_method_documented: bool
    independent_group: str
    limitations: Tuple[str, ...] = ()


@dataclass(frozen=True)
class Assessment:
    verdict: Verdict
    reasons: Tuple[str, ...]
    prior: PriorEstimate
    posterior_probability: Optional[float]
    evidence_count: int
    independent_lineage_count: int
    human_review_required: bool


def initial_prior(claim: Claim, base_rate: Optional[float] = None,
                  interval: Optional[Tuple[float, float]] = None,
                  base_rate_source: Optional[str] = None) -> PriorEstimate:
    """Accept numeric prior only with defined reference class and sourced base rate."""
    ready = all((claim.exact_text.strip(), claim.operational_definition,
                 claim.reference_class, claim.time_scope, claim.geography, claim.population,
                 base_rate_source))
    if not ready or base_rate is None:
        return PriorEstimate(PriorStatus.UNQUANTIFIED_PRIOR, None, None, None,
            "A defensible, scope-matched base rate and reference class were not supplied.",
            claim.reference_class)
    if not isfinite(base_rate) or not 0 < base_rate < 1:
        raise ValueError("Base rate must be finite and strictly between 0 and 1.")
    lower = upper = None
    if interval is not None:
        lower, upper = interval
        if not (0 < lower <= base_rate <= upper < 1):
            raise ValueError("Prior interval must satisfy 0 < lower <= estimate <= upper < 1.")
    return PriorEstimate(PriorStatus.QUANTIFIED, base_rate, lower, upper,
        "Sourced base rate for the declared reference class; not claim-specific evidence.",
        claim.reference_class)


def bayesian_update(prior_probability: float, likelihood_ratios: Tuple[float, ...]) -> float:
    """Update with supplied, justified LRs; caller is responsible for independence."""
    if not isfinite(prior_probability) or not 0 < prior_probability < 1:
        raise ValueError("Prior probability must be strictly between 0 and 1.")
    odds = prior_probability / (1.0 - prior_probability)
    for ratio in likelihood_ratios:
        if not isfinite(ratio) or ratio <= 0:
            raise ValueError("Likelihood ratios must be finite and greater than zero.")
        odds *= ratio
    return odds / (1.0 + odds)


def assess_claim(claim: Claim, evidence: Tuple[Evidence, ...],
                 prior: PriorEstimate, high_impact: bool = False,
                 human_reviewed: bool = False,
                 likelihood_ratios: Optional[Tuple[float, ...]] = None) -> Assessment:
    if claim.claim_type in {"opinion", "normative", "satire", "ambiguous", "unknown"}:
        return Assessment(Verdict.NOT_CHECKABLE,
            ("Claim type is not presently operationalized as a checkable factual proposition.",),
            prior, None, 0, 0, high_impact)

    relevant = [e for e in evidence if e.relevant and e.direction in {"supports", "contradicts"}]
    support = [e for e in relevant if e.direction == "supports"]
    contradiction = [e for e in relevant if e.direction == "contradicts"]
    lineages = {e.source_lineage for e in relevant if e.source_lineage.strip()}

    if high_impact and not human_reviewed:
        return Assessment(Verdict.INSUFFICIENT_EVIDENCE,
            ("High-impact claim requires human review before consequential reliance.",),
            prior, None, len(relevant), len(lineages), True)

    if not relevant:
        verdict = Verdict.INSUFFICIENT_EVIDENCE
        reasons = ("No relevant supporting or contradicting evidence was supplied; absence of results is not disproof.",)
    elif support and contradiction:
        verdict = Verdict.MIXED
        reasons = ("Material evidence exists in both directions; preserve and investigate the conflict.",)
    elif not support and contradiction:
        independent_contradiction = {e.independent_group for e in contradiction if e.independent_group.strip()}
        direct_method = any(e.directness == "direct" and e.source_method_documented for e in contradiction)
        if direct_method and len(independent_contradiction) >= 2:
            verdict = Verdict.CONTRADICTED
            reasons = ("Relevant direct evidence with documented method and multiple independent source groups contradicts the scoped claim.",)
        else:
            verdict = Verdict.INSUFFICIENT_EVIDENCE
            reasons = ("Contradicting evidence lacks documented direct method and/or independent corroboration.",)
    elif support and not contradiction:
        independent_support = {e.independent_group for e in support if e.independent_group.strip()}
        direct_method = any(e.directness == "direct" and e.source_method_documented for e in support)
        if direct_method and len(independent_support) >= 2:
            verdict = Verdict.SUPPORTED
            reasons = ("Relevant direct evidence with documented method and multiple independent source groups supports the scoped claim.",)
        else:
            verdict = Verdict.INSUFFICIENT_EVIDENCE
            reasons = ("Supporting evidence lacks documented direct method and/or independent corroboration.",)
    else:
        verdict = Verdict.INSUFFICIENT_EVIDENCE
        reasons = ("Evidence is contextual or insufficient to resolve the proposition.",)

    posterior = None
    if likelihood_ratios is not None:
        if prior.status != PriorStatus.QUANTIFIED or prior.probability is None:
            reasons += ("Numeric update omitted because no defensible numeric prior exists.",)
        else:
            posterior = bayesian_update(prior.probability, likelihood_ratios)
            reasons += ("Numeric update is conditional on externally justified likelihood ratios and dependence assumptions.",)

    return Assessment(verdict, reasons, prior, posterior, len(relevant), len(lineages),
                      high_impact and not human_reviewed)

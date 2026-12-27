"""Evaluate whether a review or challenge is structured as constructive organizational support.

This is a decision-support guardrail, not a finding of motive, loyalty, or legitimacy.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import List


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Recommendation(str, Enum):
    PROCEED = "PROCEED"
    CLARIFY = "CLARIFY"
    NARROW_SCOPE = "NARROW_SCOPE"
    REUSE_PRIOR_VERIFICATION = "REUSE_PRIOR_VERIFICATION"
    DEFER = "DEFER"
    STOP_OR_ESCALATE = "STOP_OR_ESCALATE"


@dataclass
class ReviewRecord:
    review_purpose_recorded: bool = False
    goal_basis_identified: bool = False
    goal_legitimacy_reviewed: bool = False
    specific_question_or_trigger: bool = False
    evidence_or_change_relevant: bool = False
    prior_work_reviewed: bool = False
    reverification_still_needed: bool = True
    additional_perspectives_considered: bool = False
    method_proportionate: bool = False
    reviewer_competent: bool = False
    authority_or_permission: bool = False
    fair_response_opportunity: bool = False
    burdens_assessed: bool = False
    expected_benefit_recorded: bool = False
    closure_criteria_defined: bool = False
    conflicts: bool = False
    coercion_or_retaliation_evidence: bool = False
    unauthorized_interference: bool = False
    systematic_suppression_evidence: bool = False
    urgent_protective_basis: bool = False


@dataclass
class ReviewEvaluation:
    constructive_support: State
    recommendation: Recommendation
    supported_functions: List[str] = field(default_factory=list)
    missing_elements: List[str] = field(default_factory=list)
    safeguards: List[str] = field(default_factory=list)
    prohibited_inferences: List[str] = field(default_factory=list)


def evaluate_review(record: ReviewRecord) -> ReviewEvaluation:
    prohibited = [
        "challenge or disagreement alone does not establish aggression, disloyalty, or suppression",
        "claimed supportive purpose alone does not establish constructive effect or good faith",
        "discomfort, delay, or revision alone does not establish harm",
        "organizational position or leadership preference alone does not establish the whole legitimate goal hierarchy",
    ]
    if record.conflicts:
        return ReviewEvaluation(State.CONFLICTED, Recommendation.CLARIFY,
            missing_elements=["resolve material conflicts before assigning a settled characterization"],
            safeguards=["preserve competing accounts and evidence"], prohibited_inferences=prohibited)
    if record.coercion_or_retaliation_evidence or record.unauthorized_interference or record.systematic_suppression_evidence:
        return ReviewEvaluation(State.REFUTED, Recommendation.STOP_OR_ESCALATE,
            safeguards=["protect affected participants", "review authority and conduct independently",
                        "do not infer every participant's motive from one person's conduct"],
            prohibited_inferences=prohibited)
    required = {
        "recorded review purpose": record.review_purpose_recorded,
        "identified goal basis": record.goal_basis_identified,
        "review of goal legitimacy and constraints": record.goal_legitimacy_reviewed,
        "specific question or trigger": record.specific_question_or_trigger,
        "relevant evidence or material change": record.evidence_or_change_relevant,
        "review of existing work": record.prior_work_reviewed,
        "proportionate method": record.method_proportionate,
        "competent reviewer": record.reviewer_competent,
        "authority or permission": record.authority_or_permission,
        "fair opportunity to respond": record.fair_response_opportunity,
        "assessment of burdens": record.burdens_assessed,
        "expected benefit": record.expected_benefit_recorded,
        "closure criteria": record.closure_criteria_defined,
    }
    missing = [name for name, ok in required.items() if not ok]
    if not record.reverification_still_needed and record.prior_work_reviewed:
        return ReviewEvaluation(State.SUPPORTED, Recommendation.REUSE_PRIOR_VERIFICATION,
            supported_functions=["avoid duplicate effort", "preserve adequate prior verification"],
            safeguards=["reopen only if scope, evidence, version, conditions, or requirements materially change"],
            prohibited_inferences=prohibited)
    if record.urgent_protective_basis and (record.unauthorized_interference or record.coercion_or_retaliation_evidence):
        return ReviewEvaluation(State.UNKNOWN, Recommendation.STOP_OR_ESCALATE,
            missing_elements=missing,
            safeguards=["record the urgent basis, narrow scope, preserve review, and reassess promptly"],
            prohibited_inferences=prohibited)
    if missing:
        return ReviewEvaluation(State.UNKNOWN, Recommendation.CLARIFY,
            missing_elements=missing,
            safeguards=["keep findings provisional", "seek affected perspectives where relevant",
                        "use the least disruptive adequate method"],
            prohibited_inferences=prohibited)
    return ReviewEvaluation(State.SUPPORTED, Recommendation.PROCEED,
        supported_functions=["goal alignment", "reverification", "learning and correction",
                             "perspective expansion", "coordination", "continuity and risk protection"],
        safeguards=["record findings with provenance", "separate evidence from inference",
                    "allow response and correction", "monitor burden and close when criteria are met"],
        prohibited_inferences=prohibited)

"""Separate anticipated utility, purpose linkage, motivation, reliance, and outcomes."""
from dataclasses import dataclass
from enum import Enum


class ValueState(str, Enum):
    NOT_ASSESSED = "NOT_ASSESSED"
    ANTICIPATED = "ANTICIPATED"
    VERIFIED_FIT = "VERIFIED_FIT"
    CONTRIBUTION_DEMONSTRATED = "CONTRIBUTION_DEMONSTRATED"
    OUTCOME_ASSESSED = "OUTCOME_ASSESSED"
    NOT_SUPPORTED = "NOT_SUPPORTED"
    CONFLICTED = "CONFLICTED"


class MotivationState(str, Enum):
    NOT_ASSESSED = "NOT_ASSESSED"
    PLANNING_RATIONALE_RECORDED = "PLANNING_RATIONALE_RECORDED"
    PURPOSE_LINK_SUPPORTED = "PURPOSE_LINK_SUPPORTED"
    MOTIVATION_EVIDENCED = "MOTIVATION_EVIDENCED"
    NOT_SUPPORTED = "NOT_SUPPORTED"
    CONFLICTED = "CONFLICTED"


class RelianceState(str, Enum):
    NOT_ASSESSED = "NOT_ASSESSED"
    EVIDENCED = "EVIDENCED"
    NOT_EVIDENCED = "NOT_EVIDENCED"
    CONFLICTED = "CONFLICTED"


class Benefit(str, Enum):
    ACCURACY = "ACCURACY"
    COMPLETENESS = "COMPLETENESS"
    EFFECTIVENESS = "EFFECTIVENESS"
    EFFICIENCY = "EFFICIENCY"
    CONSISTENCY = "CONSISTENCY"
    TRACEABILITY = "TRACEABILITY"
    RISK_REDUCTION = "RISK_REDUCTION"
    REPRODUCIBILITY = "REPRODUCIBILITY"


@dataclass(frozen=True)
class SourceValueAssessment:
    source_id: str
    linked_work_item: str
    anticipated_benefits: tuple[Benefit, ...] = ()
    rationale_recorded: bool = False
    expected_benefit_basis_recorded: bool = False
    acquisition_cost_considered: bool = False
    non_acquisition_cost_considered: bool = False
    source_verified: bool = False
    fit_for_purpose_established: bool = False
    contribution_evidence: bool = False
    contribution_locator: str = ""
    outcome_evidence: bool = False
    actual_reliance_evidence: bool = False
    actual_reliance_locator: str = ""
    underlying_purpose: str = ""
    source_related_reason: str = ""
    acquisition_action_reason: str = ""
    purpose_link_evidence: bool = False
    purpose_link_locator: str = ""
    motivation_evidence: bool = False
    motivation_locator: str = ""
    motivation_contradicted: bool = False
    conflicting_evidence: bool = False


@dataclass(frozen=True)
class ValueDecision:
    state: ValueState
    permitted_inferences: tuple[str, ...]
    prohibited_inferences: tuple[str, ...]
    motivation_state: MotivationState = MotivationState.NOT_ASSESSED
    reliance_state: RelianceState = RelianceState.NOT_ASSESSED


def evaluate_source_value(a: SourceValueAssessment) -> ValueDecision:
    prohibited = (
        "source existence, authenticity, accuracy, authority, or currency from planning alone",
        "successful acquisition, copying, inspection, or verification from planning alone",
        "actual consultation, use, or reliance from a planned reference",
        "realized improvement from anticipated benefit",
        "planner knowledge of source contents or subject-matter expertise",
        "private or definitive motivation from the mere existence of a plan",
        "wrongdoing or culpability from failure to acquire the source",
    )

    if a.conflicting_evidence:
        return ValueDecision(
            ValueState.CONFLICTED,
            ("Record the competing evidence and preserve uncertainty.",),
            prohibited, MotivationState.CONFLICTED, RelianceState.CONFLICTED,
        )

    if a.motivation_contradicted:
        motivation = MotivationState.NOT_SUPPORTED
    elif a.motivation_evidence and a.motivation_locator:
        motivation = MotivationState.MOTIVATION_EVIDENCED
    elif a.purpose_link_evidence and a.purpose_link_locator:
        motivation = MotivationState.PURPOSE_LINK_SUPPORTED
    elif a.underlying_purpose and a.source_related_reason and a.acquisition_action_reason:
        motivation = MotivationState.PLANNING_RATIONALE_RECORDED
    else:
        motivation = MotivationState.NOT_ASSESSED

    if a.actual_reliance_evidence and a.actual_reliance_locator:
        reliance = RelianceState.EVIDENCED
    elif a.actual_reliance_evidence or a.actual_reliance_locator:
        reliance = RelianceState.NOT_ASSESSED
    else:
        reliance = RelianceState.NOT_EVIDENCED

    if a.outcome_evidence:
        state = ValueState.OUTCOME_ASSESSED
        permitted = ("Assess the evidenced outcome within its stated scope.",)
    elif a.contribution_evidence and a.contribution_locator:
        state = ValueState.CONTRIBUTION_DEMONSTRATED
        permitted = ("Identify the specific change, correction, addition, constraint, or enabled step and its source locator.",)
    elif a.source_verified and a.fit_for_purpose_established:
        state = ValueState.VERIFIED_FIT
        permitted = ("The source was verified and found fit for the stated purpose; realized benefit remains unproven.",)
    elif a.linked_work_item and a.anticipated_benefits and a.rationale_recorded:
        state = ValueState.ANTICIPATED
        actions = ["The plan supports a bounded inference of anticipated utility for the linked work item."]
        if not a.expected_benefit_basis_recorded:
            actions.append("Record the basis and assumptions for the expected contribution.")
        if not a.acquisition_cost_considered:
            actions.append("Consider acquisition, verification, integration, and delay costs.")
        if not a.non_acquisition_cost_considered:
            actions.append("Consider non-acquisition costs, including error, omission, duplication, and rework.")
        permitted = tuple(actions)
    else:
        state = ValueState.NOT_ASSESSED
        permitted = ("Identify the linked work item, expected contribution, and rationale before asserting anticipated utility.",)

    return ValueDecision(state, permitted, prohibited, motivation, reliance)

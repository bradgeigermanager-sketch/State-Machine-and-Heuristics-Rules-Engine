"""Separate anticipated source utility from verified and realized contribution."""
from dataclasses import dataclass
from enum import Enum

class ValueState(str, Enum):
    NOT_ASSESSED="NOT_ASSESSED"
    ANTICIPATED="ANTICIPATED"
    VERIFIED_FIT="VERIFIED_FIT"
    CONTRIBUTION_DEMONSTRATED="CONTRIBUTION_DEMONSTRATED"
    OUTCOME_ASSESSED="OUTCOME_ASSESSED"
    NOT_SUPPORTED="NOT_SUPPORTED"
    CONFLICTED="CONFLICTED"

class Benefit(str, Enum):
    ACCURACY="ACCURACY"
    COMPLETENESS="COMPLETENESS"
    EFFECTIVENESS="EFFECTIVENESS"
    EFFICIENCY="EFFICIENCY"
    CONSISTENCY="CONSISTENCY"
    TRACEABILITY="TRACEABILITY"
    RISK_REDUCTION="RISK_REDUCTION"
    REPRODUCIBILITY="REPRODUCIBILITY"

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
    conflicting_evidence: bool = False

@dataclass(frozen=True)
class ValueDecision:
    state: ValueState
    permitted_inferences: tuple[str, ...]
    prohibited_inferences: tuple[str, ...]

def evaluate_source_value(a: SourceValueAssessment) -> ValueDecision:
    prohibited = (
        "source existence, authenticity, accuracy, authority, or currency from planning alone",
        "successful acquisition, copying, inspection, or verification from planning alone",
        "actual consultation, use, or reliance from a planned reference",
        "realized improvement from anticipated benefit",
        "planner knowledge of source contents or subject-matter expertise",
        "wrongdoing or culpability from failure to acquire the source",
    )
    if a.conflicting_evidence:
        return ValueDecision(ValueState.CONFLICTED,
            ("Record the competing evidence and preserve uncertainty.",), prohibited)
    if a.outcome_evidence:
        return ValueDecision(ValueState.OUTCOME_ASSESSED,
            ("Assess the evidenced outcome within its stated scope.",), prohibited)
    if a.contribution_evidence and a.contribution_locator:
        return ValueDecision(ValueState.CONTRIBUTION_DEMONSTRATED,
            ("Identify the specific change, correction, addition, constraint, or enabled step and its source locator.",), prohibited)
    if a.source_verified and a.fit_for_purpose_established:
        return ValueDecision(ValueState.VERIFIED_FIT,
            ("The source was verified and found fit for the stated purpose; realized benefit remains unproven.",), prohibited)
    if a.linked_work_item and a.anticipated_benefits and a.rationale_recorded:
        actions=[]
        if not a.expected_benefit_basis_recorded: actions.append("Record the basis and assumptions for the expected contribution.")
        if not a.acquisition_cost_considered: actions.append("Consider acquisition, verification, integration, and delay costs.")
        if not a.non_acquisition_cost_considered: actions.append("Consider error, omission, duplication, and rework costs if not acquired.")
        return ValueDecision(ValueState.ANTICIPATED,
            ("The plan supports a bounded inference of anticipated utility for the linked work item.", *actions), prohibited)
    return ValueDecision(ValueState.NOT_ASSESSED,
        ("Identify the linked work item, expected contribution, and rationale before asserting anticipated utility.",), prohibited)

"""Scoped assessment of reasonable care and preventable harm."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    MITIGATE_NOW = "MITIGATE_NOW"
    CLARIFY_OR_CHECK = "CLARIFY_OR_CHECK"
    ADD_SAFEGUARDS = "ADD_SAFEGUARDS"
    CORRECT_AND_NOTIFY = "CORRECT_AND_NOTIFY"
    PAUSE_AND_REVIEW = "PAUSE_AND_REVIEW"
    REPAIR_AND_LEARN = "REPAIR_AND_LEARN"
    ESCALATE = "ESCALATE"
    NO_CARE_FAILURE_ESTABLISHED = "NO_CARE_FAILURE_ESTABLISHED"


@dataclass(frozen=True)
class CareRecord:
    applicable_standard_identified: Optional[bool] = None
    actor_role_and_control_established: Optional[bool] = None
    relevant_information_available: Optional[bool] = None
    warning_received_or_reasonably_available: Optional[bool] = None
    harm_type_foreseeable_at_time: Optional[bool] = None
    risk_assessed_proportionately: Optional[bool] = None
    reasonable_precautions_available: Optional[bool] = None
    precautions_taken: Optional[bool] = None
    precaution_omission_evidenced: Optional[bool] = None
    omission_materially_contributed: Optional[bool] = None
    capacity_and_opportunity_established: Optional[bool] = None
    system_constraints_assessed: Optional[bool] = None
    uncertainty_and_conflicts_reviewed: Optional[bool] = None
    imminent_material_harm: bool = False
    safe_authorized_mitigation_available: bool = False
    material_harm_or_near_miss: bool = False
    correction_needed: Optional[bool] = None
    independent_review_needed: bool = False
    material_conflict: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    action: Action
    reasons: tuple[str, ...]
    prohibited_inferences: tuple[str, ...]


_NON_ENTAILMENTS = (
    "harm alone does not prove carelessness",
    "good intention does not prove reasonable care",
    "carelessness alone does not prove intent, deception, or legal negligence",
    "a later-discovered risk is not automatically foreseeable at the time",
    "system failure does not automatically establish individual fault",
    "individual error does not establish that the system was adequate",
    "an adverse outcome does not prove a precaution would have prevented it",
)


def evaluate_care(record: CareRecord) -> Assessment:
    if record.imminent_material_harm and record.safe_authorized_mitigation_available:
        return Assessment(State.UNKNOWN, Action.MITIGATE_NOW,
                          ("take the narrow protective step now; preserve evidence and arrange prompt review",),
                          _NON_ENTAILMENTS)

    if record.material_conflict:
        return Assessment(State.CONFLICTED, Action.CLARIFY_OR_CHECK,
                          ("materially conflicting evidence about warnings, foreseeability, precautions, or control",),
                          _NON_ENTAILMENTS)

    if record.precautions_taken is True:
        if record.material_harm_or_near_miss:
            return Assessment(State.UNKNOWN, Action.REPAIR_AND_LEARN,
                              ("harm or near miss occurred despite recorded precautions; examine residual risks and system conditions without presuming carelessness",),
                              _NON_ENTAILMENTS)
        return Assessment(State.UNKNOWN, Action.CLARIFY_OR_CHECK,
                          ("some precautions are recorded, but their adequacy against the applicable standard and circumstances has not been established",),
                          _NON_ENTAILMENTS)

    required = {
        "applicable care standard": record.applicable_standard_identified,
        "actor role/control": record.actor_role_and_control_established,
        "information available at the time": record.relevant_information_available,
        "warning availability": record.warning_received_or_reasonably_available,
        "foreseeability at the time": record.harm_type_foreseeable_at_time,
        "proportionate risk assessment": record.risk_assessed_proportionately,
        "availability of reasonable precautions": record.reasonable_precautions_available,
        "precaution omission": record.precaution_omission_evidenced,
        "capacity and opportunity": record.capacity_and_opportunity_established,
        "system constraints": record.system_constraints_assessed,
        "uncertainty/conflicts review": record.uncertainty_and_conflicts_reviewed,
    }
    missing = [k for k, v in required.items() if v is not True]
    if missing:
        action = Action.ESCALATE if record.independent_review_needed else Action.CLARIFY_OR_CHECK
        return Assessment(State.UNKNOWN, action,
                          ("care assessment incomplete: " + ", ".join(missing),),
                          _NON_ENTAILMENTS)

    if record.harm_type_foreseeable_at_time is False or record.reasonable_precautions_available is False:
        return Assessment(State.REFUTED, Action.NO_CARE_FAILURE_ESTABLISHED,
                          ("the assessed harm was not shown to be foreseeable or a reasonable precaution was not available",),
                          _NON_ENTAILMENTS)

    if record.precautions_taken is False and record.precaution_omission_evidenced is True:
        if record.omission_materially_contributed is not True:
            return Assessment(State.UNKNOWN, Action.REPAIR_AND_LEARN,
                              ("an omission is evidenced, but its material contribution to harm is not established",),
                              _NON_ENTAILMENTS)
        if record.correction_needed is True:
            return Assessment(State.REFUTED, Action.CORRECT_AND_NOTIFY,
                              ("a scoped preventable-care failure is supported; correct and notify as appropriate without inferring intent or legal liability",),
                              _NON_ENTAILMENTS)
        return Assessment(State.REFUTED, Action.ADD_SAFEGUARDS,
                          ("a scoped preventable-care failure is supported; add proportionate safeguards",),
                          _NON_ENTAILMENTS)

    if record.material_harm_or_near_miss:
        return Assessment(State.UNKNOWN, Action.REPAIR_AND_LEARN,
                          ("review contributing conditions and remediate; harm or near miss alone does not establish a care failure",),
                          _NON_ENTAILMENTS)

    return Assessment(State.UNKNOWN, Action.CLARIFY_OR_CHECK,
                      ("available evidence does not yet establish whether reasonable care was taken",),
                      _NON_ENTAILMENTS)

"""Assess distress, causation, foreseeability, response, and legal liability separately."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    STOP_OR_CORRECT = "STOP_OR_CORRECT"
    CHANGE_METHOD = "CHANGE_METHOD"
    CLARIFY_AND_SUPPORT = "CLARIFY_AND_SUPPORT"
    LIMIT_CONTACT_OR_DISCLOSURE = "LIMIT_CONTACT_OR_DISCLOSURE"
    PAUSE_AND_REVIEW = "PAUSE_AND_REVIEW"
    PROTECT_AND_ESCALATE = "PROTECT_AND_ESCALATE"
    MONITOR = "MONITOR"
    CONTINUE_WITH_SAFEGUARDS = "CONTINUE_WITH_SAFEGUARDS"
    NO_ATTRIBUTED_DISTRESS = "NO_ATTRIBUTED_DISTRESS"


@dataclass(frozen=True)
class DistressRecord:
    distress_reported_or_evidenced: Optional[bool] = None
    affected_person_identified: Optional[bool] = None
    conduct_or_condition_identified: Optional[bool] = None
    nature_duration_and_effect_assessed: Optional[bool] = None
    actor_attributed: Optional[bool] = None
    causal_contribution_supported: Optional[bool] = None
    foreseeable_at_relevant_time: Optional[bool] = None
    notice_received: Optional[bool] = None
    actor_control_or_capacity: Optional[bool] = None
    legitimate_purpose_and_authority_verified: Optional[bool] = None
    necessary_for_purpose: Optional[bool] = None
    proportionate_method: Optional[bool] = None
    less_distressing_alternative_available: Optional[bool] = None
    reasonable_safeguards_used: Optional[bool] = None
    response_after_notice_appropriate: Optional[bool] = None
    continued_conduct_avoidable: Optional[bool] = None
    immediate_safety_risk: bool = False
    material_conflict: bool = False
    high_severity_or_recurrence: bool = False
    privacy_or_retaliation_risk: bool = False


@dataclass(frozen=True)
class LiabilityBasis:
    jurisdiction_and_effective_rule_verified: Optional[bool] = None
    recognized_cause_or_duty: Optional[bool] = None
    protected_interest_and_elements_defined: Optional[bool] = None
    legally_required_severity_supported: Optional[bool] = None
    severity_required: bool = False
    actor_attribution_supported: Optional[bool] = None
    conduct_and_fault_elements_supported: Optional[bool] = None
    causation_supported: Optional[bool] = None
    legally_recognized_harm_supported: Optional[bool] = None
    harm_required: bool = True
    defenses_and_exceptions_reviewed: Optional[bool] = None
    procedure_and_burden_satisfied: Optional[bool] = None
    competent_authority: Optional[bool] = None
    material_conflict: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    action: Action
    reasons: tuple[str, ...]


def assess_distress(r: DistressRecord) -> Assessment:
    if r.material_conflict:
        return Assessment(State.CONFLICTED, Action.PAUSE_AND_REVIEW,
                          ("material conflict about reported distress, causation, conduct, or context",))
    if r.immediate_safety_risk:
        return Assessment(State.UNKNOWN, Action.PROTECT_AND_ESCALATE,
                          ("take proportionate authorized protective steps while facts are clarified; do not infer liability",))

    required = {
        "distress evidence": r.distress_reported_or_evidenced,
        "affected person": r.affected_person_identified,
        "conduct/condition": r.conduct_or_condition_identified,
        "nature/duration/effect": r.nature_duration_and_effect_assessed,
        "actor attribution": r.actor_attributed,
        "causal contribution": r.causal_contribution_supported,
        "foreseeability": r.foreseeable_at_relevant_time,
        "purpose/authority": r.legitimate_purpose_and_authority_verified,
        "necessity": r.necessary_for_purpose,
        "proportionality": r.proportionate_method,
        "alternative review": r.less_distressing_alternative_available,
        "safeguards": r.reasonable_safeguards_used,
    }
    missing = [k for k, v in required.items() if v is None]
    if missing:
        return Assessment(State.UNKNOWN,
                          Action.PAUSE_AND_REVIEW if r.high_severity_or_recurrence else Action.MONITOR,
                          ("assessment incomplete: " + ", ".join(missing),))
    if r.distress_reported_or_evidenced is False:
        return Assessment(State.UNKNOWN, Action.MONITOR,
                          ("no distress is presently evidenced; this does not establish that none occurred",))
    if r.causal_contribution_supported is False:
        return Assessment(State.REFUTED, Action.NO_ATTRIBUTED_DISTRESS,
                          ("the assessed actor's causal contribution is not supported; reported distress may have another cause",))
    if r.legitimate_purpose_and_authority_verified is False:
        return Assessment(State.SUPPORTED, Action.STOP_OR_CORRECT,
                          ("the conduct lacks an established legitimate and authorized basis",))
    if r.necessary_for_purpose is False or r.proportionate_method is False:
        return Assessment(State.SUPPORTED, Action.CHANGE_METHOD,
                          ("the distressing method is not established as necessary and proportionate",))
    if r.less_distressing_alternative_available is True:
        return Assessment(State.SUPPORTED, Action.CHANGE_METHOD,
                          ("a less distressing alternative is available",))
    if r.notice_received is True:
        if r.actor_control_or_capacity is not True:
            return Assessment(State.UNKNOWN, Action.CLARIFY_AND_SUPPORT,
                              ("notice exists but actor control or capacity to change the condition is not established",))
        if r.continued_conduct_avoidable is True and r.response_after_notice_appropriate is False:
            return Assessment(State.SUPPORTED, Action.STOP_OR_CORRECT,
                              ("avoidable distressing conduct continued after notice without an appropriate response",))
    if r.reasonable_safeguards_used is False:
        return Assessment(State.SUPPORTED, Action.CLARIFY_AND_SUPPORT,
                          ("reasonable safeguards were not established",))
    if r.privacy_or_retaliation_risk:
        return Assessment(State.UNKNOWN, Action.LIMIT_CONTACT_OR_DISCLOSURE,
                          ("protect privacy and guard against retaliation while reviewing the facts",))
    if r.response_after_notice_appropriate is False:
        return Assessment(State.UNKNOWN, Action.CLARIFY_AND_SUPPORT,
                          ("response after notice requires review",))
    return Assessment(State.UNKNOWN, Action.CONTINUE_WITH_SAFEGUARDS,
                      ("distress may be associated with necessary conduct; maintain safeguards and monitor without inferring wrongdoing or liability",))


def assess_distress_liability(b: LiabilityBasis) -> Assessment:
    if b.material_conflict:
        return Assessment(State.CONFLICTED, Action.PAUSE_AND_REVIEW,
                          ("material conflict in legal or factual basis",))
    required = {
        "jurisdiction/effective rule": b.jurisdiction_and_effective_rule_verified,
        "recognized cause/duty": b.recognized_cause_or_duty,
        "protected interest/elements": b.protected_interest_and_elements_defined,
        "actor attribution": b.actor_attribution_supported,
        "conduct/fault elements": b.conduct_and_fault_elements_supported,
        "causation": b.causation_supported,
        "defenses/exceptions": b.defenses_and_exceptions_reviewed,
        "procedure/burden": b.procedure_and_burden_satisfied,
        "competent authority": b.competent_authority,
    }
    if b.severity_required:
        required["legally required severity"] = b.legally_required_severity_supported
    if b.harm_required:
        required["legally recognized harm"] = b.legally_recognized_harm_supported
    missing = [k for k, v in required.items() if v is not True]
    if missing:
        return Assessment(State.UNKNOWN, Action.PAUSE_AND_REVIEW,
                          ("legal liability is not established; unresolved elements: " + ", ".join(missing),))
    return Assessment(State.SUPPORTED, Action.PROTECT_AND_ESCALATE,
                      ("specified elements are supported for qualified legal review; this evaluator does not adjudicate liability",))

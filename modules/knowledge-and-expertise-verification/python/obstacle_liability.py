"""Assess creation and maintenance of obstacles separately from liability."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Origin(str, Enum):
    DELIBERATE_OBSTRUCTION = "DELIBERATE_OBSTRUCTION"
    KNOWING_MAINTENANCE = "KNOWING_MAINTENANCE"
    CARELESS_CREATION_OR_MAINTENANCE = "CARELESS_CREATION_OR_MAINTENANCE"
    ACCIDENTAL_INTERFERENCE = "ACCIDENTAL_INTERFERENCE"
    SYSTEMIC_OR_DISTRIBUTED = "SYSTEMIC_OR_DISTRIBUTED"
    UNKNOWN_OR_MIXED = "UNKNOWN_OR_MIXED"


class Action(str, Enum):
    REMOVE = "REMOVE"
    SUSPEND_OR_NARROW = "SUSPEND_OR_NARROW"
    REDESIGN = "REDESIGN"
    PROVIDE_ACCESSIBLE_ALTERNATIVE = "PROVIDE_ACCESSIBLE_ALTERNATIVE"
    RESTORE_ACCESS_OR_OPPORTUNITY = "RESTORE_ACCESS_OR_OPPORTUNITY"
    CLARIFY_AND_REVIEW = "CLARIFY_AND_REVIEW"
    ESCALATE = "ESCALATE"
    RETAIN_WITH_VERIFIED_BASIS = "RETAIN_WITH_VERIFIED_BASIS"
    NO_OBSTACLE_ATTRIBUTED = "NO_OBSTACLE_ATTRIBUTED"


@dataclass(frozen=True)
class OriginEvidence:
    intent_to_impede_legitimate_activity: Optional[bool] = None
    knowledge_of_impeding_effect: Optional[bool] = None
    continued_maintenance_after_notice: Optional[bool] = None
    applicable_care_or_role_standard: Optional[bool] = None
    reasonable_precaution_available: Optional[bool] = None
    precaution_omitted: Optional[bool] = None
    accidental_origin_supported: Optional[bool] = None
    system_contributions_supported: Optional[bool] = None
    material_conflict: bool = False


@dataclass(frozen=True)
class ObstacleRecord:
    obstacle_identified: Optional[bool] = None
    legitimate_activity_impeded: Optional[bool] = None
    effect_and_duration_evidenced: Optional[bool] = None
    creator_or_maintainer_attributed: Optional[bool] = None
    causal_contribution_supported: Optional[bool] = None
    authorized_purpose_verified: Optional[bool] = None
    necessary_and_proportionate: Optional[bool] = None
    less_restrictive_alternative_exists: Optional[bool] = None
    review_and_exit_route_exists: Optional[bool] = None
    notice_given_to_controller: Optional[bool] = None
    controller_has_authority_and_capacity: Optional[bool] = None
    duty_to_remove_or_mitigate_established: Optional[bool] = None
    reasonable_opportunity_to_act: Optional[bool] = None
    safe_mitigation_available: Optional[bool] = None
    mitigation_taken: Optional[bool] = None
    barrier_basis_expired_or_changed: bool = False
    material_conflict: bool = False
    high_impact: bool = False


@dataclass(frozen=True)
class LiabilityBasis:
    jurisdiction_and_effective_rule_verified: Optional[bool] = None
    recognized_duty_or_cause_of_action: Optional[bool] = None
    protected_interest_and_elements_defined: Optional[bool] = None
    actor_attribution_supported: Optional[bool] = None
    conduct_or_omission_supported: Optional[bool] = None
    causation_supported: Optional[bool] = None
    legally_recognized_loss_or_interference_supported: Optional[bool] = None
    loss_or_interference_required: bool = True
    defenses_and_exceptions_reviewed: Optional[bool] = None
    procedure_and_burden_satisfied: Optional[bool] = None
    competent_authority: Optional[bool] = None
    material_conflict: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    action: Action
    reasons: tuple[str, ...]


def classify_origin(e: OriginEvidence) -> tuple[State, Origin]:
    if e.material_conflict:
        return State.CONFLICTED, Origin.UNKNOWN_OR_MIXED
    if e.intent_to_impede_legitimate_activity is True:
        return State.SUPPORTED, Origin.DELIBERATE_OBSTRUCTION
    if e.knowledge_of_impeding_effect is True and e.continued_maintenance_after_notice is True:
        return State.SUPPORTED, Origin.KNOWING_MAINTENANCE
    if (e.applicable_care_or_role_standard is True
            and e.reasonable_precaution_available is True
            and e.precaution_omitted is True):
        return State.SUPPORTED, Origin.CARELESS_CREATION_OR_MAINTENANCE
    if e.system_contributions_supported is True:
        return State.SUPPORTED, Origin.SYSTEMIC_OR_DISTRIBUTED
    if e.accidental_origin_supported is True:
        return State.SUPPORTED, Origin.ACCIDENTAL_INTERFERENCE
    return State.UNKNOWN, Origin.UNKNOWN_OR_MIXED


def assess_obstacle(r: ObstacleRecord) -> Assessment:
    if r.material_conflict:
        return Assessment(State.CONFLICTED, Action.ESCALATE,
                          ("material conflict about obstacle, attribution, authority, duty, or effect",))
    if r.barrier_basis_expired_or_changed:
        return Assessment(State.UNKNOWN, Action.SUSPEND_OR_NARROW,
                          ("reassess the barrier promptly; its former basis may no longer justify continuation",))

    required = {
        "obstacle": r.obstacle_identified,
        "impeded activity": r.legitimate_activity_impeded,
        "effect/duration": r.effect_and_duration_evidenced,
        "creator/maintainer": r.creator_or_maintainer_attributed,
        "causal contribution": r.causal_contribution_supported,
        "purpose/authority": r.authorized_purpose_verified,
        "necessity/proportionality": r.necessary_and_proportionate,
        "alternative review": r.less_restrictive_alternative_exists,
        "review/exit route": r.review_and_exit_route_exists,
    }
    missing = [k for k, v in required.items() if v is None]
    if missing:
        return Assessment(State.UNKNOWN,
                          Action.ESCALATE if r.high_impact else Action.CLARIFY_AND_REVIEW,
                          ("assessment incomplete: " + ", ".join(missing),))
    if r.obstacle_identified is False or r.legitimate_activity_impeded is False:
        return Assessment(State.REFUTED, Action.NO_OBSTACLE_ATTRIBUTED,
                          ("an obstacle impeding the identified legitimate activity is not established",))
    if r.causal_contribution_supported is False:
        return Assessment(State.REFUTED, Action.NO_OBSTACLE_ATTRIBUTED,
                          ("the assessed actor's causal contribution is not supported",))
    if r.authorized_purpose_verified is False:
        return Assessment(State.SUPPORTED, Action.REMOVE,
                          ("no authorized purpose for this obstacle is established",))
    if r.necessary_and_proportionate is False:
        return Assessment(State.SUPPORTED, Action.REDESIGN,
                          ("the obstacle is not established as necessary and proportionate",))
    if r.less_restrictive_alternative_exists is True:
        return Assessment(State.SUPPORTED, Action.PROVIDE_ACCESSIBLE_ALTERNATIVE,
                          ("a less restrictive alternative is available",))
    if r.review_and_exit_route_exists is False:
        return Assessment(State.UNKNOWN, Action.CLARIFY_AND_REVIEW,
                          ("the barrier lacks an adequate review or exit route",))
    if r.notice_given_to_controller is True and r.duty_to_remove_or_mitigate_established is True:
        if r.controller_has_authority_and_capacity is not True:
            return Assessment(State.UNKNOWN, Action.CLARIFY_AND_REVIEW,
                              ("duty may apply, but authority or capacity to remove the obstacle is not established",))
        if r.reasonable_opportunity_to_act is not True:
            return Assessment(State.UNKNOWN, Action.CLARIFY_AND_REVIEW,
                              ("reasonable opportunity to act is not established",))
        if r.safe_mitigation_available is True and r.mitigation_taken is False:
            return Assessment(State.SUPPORTED, Action.REMOVE,
                              ("after notice and an established duty, available safe mitigation was not taken",))
    return Assessment(State.REFUTED, Action.RETAIN_WITH_VERIFIED_BASIS,
                      ("no unsupported liability inference is made; retain only with continued review of authority, necessity, and effects",))


def assess_obstacle_liability(b: LiabilityBasis) -> Assessment:
    if b.material_conflict:
        return Assessment(State.CONFLICTED, Action.ESCALATE,
                          ("material conflict in legal or factual basis",))
    required = {
        "jurisdiction/effective rule": b.jurisdiction_and_effective_rule_verified,
        "recognized duty/cause of action": b.recognized_duty_or_cause_of_action,
        "protected interest/elements": b.protected_interest_and_elements_defined,
        "actor attribution": b.actor_attribution_supported,
        "conduct/omission": b.conduct_or_omission_supported,
        "causation": b.causation_supported,
        "defenses/exceptions": b.defenses_and_exceptions_reviewed,
        "procedure/burden": b.procedure_and_burden_satisfied,
        "competent authority": b.competent_authority,
    }
    if b.loss_or_interference_required:
        required["legally recognized loss/interference"] = b.legally_recognized_loss_or_interference_supported
    missing = [k for k, v in required.items() if v is not True]
    if missing:
        return Assessment(State.UNKNOWN, Action.CLARIFY_AND_REVIEW,
                          ("liability is not established; unresolved elements: " + ", ".join(missing),))
    return Assessment(State.SUPPORTED, Action.ESCALATE,
                      ("specified elements are supported for qualified legal review; this evaluator does not adjudicate liability",))

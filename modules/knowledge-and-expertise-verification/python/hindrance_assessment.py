"""Assess hindrance imposed on others separately from legal liability."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    REMOVE_OR_SIMPLIFY = "REMOVE_OR_SIMPLIFY"
    REDESIGN = "REDESIGN"
    CLARIFY_AND_NOTICE = "CLARIFY_AND_NOTICE"
    RESOURCE_OR_ASSIST = "RESOURCE_OR_ASSIST"
    REBALANCE = "REBALANCE"
    TIME_LIMIT_AND_REVIEW = "TIME_LIMIT_AND_REVIEW"
    PAUSE_AND_ASSESS = "PAUSE_AND_ASSESS"
    ESCALATE = "ESCALATE"
    RETAIN_WITH_BASIS = "RETAIN_WITH_BASIS"
    NO_HINDRANCE_ESTABLISHED = "NO_HINDRANCE_ESTABLISHED"


@dataclass(frozen=True)
class HindranceRecord:
    specific_burden_identified: Optional[bool] = None
    affected_party_identified: Optional[bool] = None
    baseline_and_effect_evidenced: Optional[bool] = None
    creator_or_controller_attributed: Optional[bool] = None
    causal_contribution_supported: Optional[bool] = None
    burden_material_or_cumulative: Optional[bool] = None
    purpose_identified: Optional[bool] = None
    purpose_legitimate_and_authorized: Optional[bool] = None
    necessary_for_purpose: Optional[bool] = None
    proportionate_in_scope_and_duration: Optional[bool] = None
    less_burdensome_alternative_available: Optional[bool] = None
    distribution_fairness_reviewed: Optional[bool] = None
    notice_and_review_route_provided: Optional[bool] = None
    mitigation_available: Optional[bool] = None
    mitigation_taken: Optional[bool] = None
    constraint_expired_or_basis_changed: bool = False
    protected_or_legitimate_activity: bool = False
    material_conflict: bool = False
    high_impact: bool = False


@dataclass(frozen=True)
class LiabilityBasis:
    jurisdiction_and_rule_verified: Optional[bool] = None
    recognized_duty_or_cause_of_action: Optional[bool] = None
    required_elements_defined: Optional[bool] = None
    actor_attribution_supported: Optional[bool] = None
    causation_supported: Optional[bool] = None
    legally_cognizable_loss_supported: Optional[bool] = None
    loss_required: bool = True
    defenses_and_exceptions_reviewed: Optional[bool] = None
    procedure_and_burden_satisfied: Optional[bool] = None
    competent_authority: Optional[bool] = None
    material_conflict: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    action: Action
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class LiabilityAssessment:
    state: State
    reasons: tuple[str, ...]


def assess_hindrance(r: HindranceRecord) -> Assessment:
    if r.material_conflict:
        return Assessment(State.CONFLICTED, Action.PAUSE_AND_ASSESS,
                          ("material conflict about burden, attribution, justification, or effects",))
    if r.protected_or_legitimate_activity:
        return Assessment(State.UNKNOWN, Action.CLARIFY_AND_NOTICE,
                          ("do not classify protected or legitimate review, disagreement, reporting, or safety activity as wrongful obstruction merely because it delays another activity",))
    if r.constraint_expired_or_basis_changed:
        return Assessment(State.UNKNOWN, Action.TIME_LIMIT_AND_REVIEW,
                          ("reassess and remove or narrow constraints whose basis expired or materially changed",))

    required = {
        "specific burden": r.specific_burden_identified,
        "affected party": r.affected_party_identified,
        "baseline/effect evidence": r.baseline_and_effect_evidenced,
        "creator/controller attribution": r.creator_or_controller_attributed,
        "causal contribution": r.causal_contribution_supported,
        "purpose": r.purpose_identified,
        "purpose authority/legitimacy": r.purpose_legitimate_and_authorized,
        "necessity": r.necessary_for_purpose,
        "proportionality": r.proportionate_in_scope_and_duration,
        "alternative review": r.less_burdensome_alternative_available,
        "distribution review": r.distribution_fairness_reviewed,
        "notice/review route": r.notice_and_review_route_provided,
    }
    missing = [k for k, v in required.items() if v is None]
    if missing:
        return Assessment(State.UNKNOWN,
                          Action.PAUSE_AND_ASSESS if r.high_impact else Action.CLARIFY_AND_NOTICE,
                          ("assessment incomplete: " + ", ".join(missing),))

    if r.specific_burden_identified is False or r.baseline_and_effect_evidenced is False:
        return Assessment(State.UNKNOWN, Action.CLARIFY_AND_NOTICE,
                          ("a burden is alleged but not sufficiently established; seek evidence rather than presume it absent",))
    if r.causal_contribution_supported is False:
        return Assessment(State.REFUTED, Action.NO_HINDRANCE_ESTABLISHED,
                          ("the assessed actor's causal contribution is not supported; investigate other causes if appropriate",))
    if r.burden_material_or_cumulative is False:
        return Assessment(State.REFUTED, Action.NO_HINDRANCE_ESTABLISHED,
                          ("no material or cumulative hindrance is established on the supplied assessment",))

    if r.purpose_legitimate_and_authorized is False:
        return Assessment(State.SUPPORTED, Action.REMOVE_OR_SIMPLIFY,
                          ("burden is attributed and its asserted purpose lacks established legitimacy or authority",))
    if r.necessary_for_purpose is False:
        return Assessment(State.SUPPORTED, Action.REMOVE_OR_SIMPLIFY,
                          ("the burden is not shown necessary to the stated purpose",))
    if r.proportionate_in_scope_and_duration is False:
        return Assessment(State.SUPPORTED, Action.REDESIGN,
                          ("the burden exceeds what is supported as proportionate",))
    if r.less_burdensome_alternative_available is True:
        return Assessment(State.SUPPORTED, Action.REDESIGN,
                          ("a less burdensome alternative is identified",))
    if r.distribution_fairness_reviewed is False:
        return Assessment(State.UNKNOWN, Action.REBALANCE,
                          ("burden distribution has not been adequately justified",))
    if r.mitigation_available is True and r.mitigation_taken is False:
        return Assessment(State.SUPPORTED, Action.RESOURCE_OR_ASSIST,
                          ("available mitigation was not taken",))
    if r.notice_and_review_route_provided is False:
        return Assessment(State.UNKNOWN, Action.CLARIFY_AND_NOTICE,
                          ("notice or a review route is missing; this does not alone establish legal liability",))
    return Assessment(State.REFUTED, Action.RETAIN_WITH_BASIS,
                      ("the assessed constraint appears authorized, necessary, proportionate, and reviewed; continue monitoring",))


def assess_hindrance_liability(b: LiabilityBasis) -> LiabilityAssessment:
    if b.material_conflict:
        return LiabilityAssessment(State.CONFLICTED,
                                   ("material conflict in legal or factual basis",))
    required = {
        "jurisdiction and applicable rule": b.jurisdiction_and_rule_verified,
        "recognized duty/cause of action": b.recognized_duty_or_cause_of_action,
        "defined legal elements": b.required_elements_defined,
        "actor attribution": b.actor_attribution_supported,
        "causation": b.causation_supported,
        "defenses/exceptions": b.defenses_and_exceptions_reviewed,
        "procedure/burden": b.procedure_and_burden_satisfied,
        "competent authority": b.competent_authority,
    }
    if b.loss_required:
        required["legally cognizable loss"] = b.legally_cognizable_loss_supported
    missing = [k for k, v in required.items() if v is not True]
    if missing:
        return LiabilityAssessment(State.UNKNOWN,
                                   ("legal liability is not established; unresolved requirements: " + ", ".join(missing),))
    return LiabilityAssessment(State.SUPPORTED,
                               ("the specified legal elements are supported for qualified review; this evaluator does not adjudicate liability",))

"""Assess drawbacks imposed on others, their distribution, and liability separately."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    AVOID = "AVOID"
    REDUCE = "REDUCE"
    REDESIGN = "REDESIGN"
    REBALANCE = "REBALANCE"
    SUPPORT_OR_RESTORE = "SUPPORT_OR_RESTORE"
    COMPENSATE_OR_REMEDIATE = "COMPENSATE_OR_REMEDIATE"
    MONITOR = "MONITOR"
    PAUSE_AND_REVIEW = "PAUSE_AND_REVIEW"
    RETAIN_WITH_JUSTIFICATION = "RETAIN_WITH_JUSTIFICATION"
    NO_ATTRIBUTED_DRAWBACK = "NO_ATTRIBUTED_DRAWBACK"


@dataclass(frozen=True)
class DrawbackRecord:
    drawback_identified: Optional[bool] = None
    affected_party_identified: Optional[bool] = None
    baseline_and_effect_evidenced: Optional[bool] = None
    creator_or_controller_attributed: Optional[bool] = None
    causal_contribution_supported: Optional[bool] = None
    magnitude_and_duration_assessed: Optional[bool] = None
    benefits_and_drawbacks_mapped_by_party: Optional[bool] = None
    foreseeable_at_relevant_time: Optional[bool] = None
    purpose_and_authority_verified: Optional[bool] = None
    necessary_for_purpose: Optional[bool] = None
    proportionate: Optional[bool] = None
    less_harmful_alternative_available: Optional[bool] = None
    distribution_fairness_reviewed: Optional[bool] = None
    affected_parties_given_appropriate_process: Optional[bool] = None
    mitigation_available: Optional[bool] = None
    mitigation_taken: Optional[bool] = None
    residual_effects_monitored: Optional[bool] = None
    material_conflict: bool = False
    high_impact_or_irreversible: bool = False
    changed_conditions_or_new_notice: bool = False


@dataclass(frozen=True)
class LiabilityBasis:
    jurisdiction_and_effective_rule_verified: Optional[bool] = None
    recognized_duty_or_cause_of_action: Optional[bool] = None
    protected_interest_and_elements_defined: Optional[bool] = None
    actor_attribution_supported: Optional[bool] = None
    required_conduct_or_omission_supported: Optional[bool] = None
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


def assess_drawback(r: DrawbackRecord) -> Assessment:
    if r.material_conflict:
        return Assessment(State.CONFLICTED, Action.PAUSE_AND_REVIEW,
                          ("material conflict about effects, distribution, attribution, or justification",))
    if r.changed_conditions_or_new_notice:
        return Assessment(State.UNKNOWN, Action.MONITOR,
                          ("reassess foreseeability, control, mitigation, and continuing justification in light of changed conditions or notice",))

    required = {
        "drawback": r.drawback_identified,
        "affected party": r.affected_party_identified,
        "baseline/effect": r.baseline_and_effect_evidenced,
        "creator/controller": r.creator_or_controller_attributed,
        "causal contribution": r.causal_contribution_supported,
        "magnitude/duration": r.magnitude_and_duration_assessed,
        "party-level benefit/drawback map": r.benefits_and_drawbacks_mapped_by_party,
        "foreseeability": r.foreseeable_at_relevant_time,
        "purpose/authority": r.purpose_and_authority_verified,
        "necessity": r.necessary_for_purpose,
        "proportionality": r.proportionate,
        "alternative review": r.less_harmful_alternative_available,
        "distribution fairness": r.distribution_fairness_reviewed,
        "affected-party process": r.affected_parties_given_appropriate_process,
    }
    missing = [k for k, v in required.items() if v is None]
    if missing:
        return Assessment(State.UNKNOWN,
                          Action.PAUSE_AND_REVIEW if r.high_impact_or_irreversible else Action.MONITOR,
                          ("assessment incomplete: " + ", ".join(missing),))
    if r.drawback_identified is False or r.baseline_and_effect_evidenced is False:
        return Assessment(State.UNKNOWN, Action.MONITOR,
                          ("the alleged drawback is not sufficiently evidenced; do not infer either presence or absence",))
    if r.causal_contribution_supported is False:
        return Assessment(State.REFUTED, Action.NO_ATTRIBUTED_DRAWBACK,
                          ("the assessed actor's causal contribution is not supported; the drawback may still exist or have another cause",))
    if r.less_harmful_alternative_available is True:
        return Assessment(State.SUPPORTED, Action.REDESIGN,
                          ("a less harmful alternative is identified",))
    if r.purpose_and_authority_verified is False:
        return Assessment(State.SUPPORTED, Action.AVOID,
                          ("the action lacks an established authorized purpose",))
    if r.necessary_for_purpose is False:
        return Assessment(State.SUPPORTED, Action.AVOID,
                          ("the drawback is not established as necessary to the stated purpose",))
    if r.proportionate is False:
        return Assessment(State.SUPPORTED, Action.REDUCE,
                          ("the magnitude, scope, duration, or distribution is not proportionate",))
    if r.distribution_fairness_reviewed is False:
        return Assessment(State.UNKNOWN, Action.REBALANCE,
                          ("distribution has not been adequately reviewed",))
    if r.affected_parties_given_appropriate_process is False:
        return Assessment(State.UNKNOWN, Action.SUPPORT_OR_RESTORE,
                          ("notice, participation, accommodation, or review may be inadequate; assess and correct the process",))
    if r.mitigation_available is True and r.mitigation_taken is False:
        return Assessment(State.SUPPORTED, Action.SUPPORT_OR_RESTORE,
                          ("available mitigation was not taken",))
    if r.residual_effects_monitored is not True:
        return Assessment(State.UNKNOWN, Action.MONITOR,
                          ("residual and cumulative effects are not yet adequately monitored",))
    return Assessment(State.REFUTED, Action.RETAIN_WITH_JUSTIFICATION,
                      ("the assessed drawback appears justified and managed on the supplied record; retain safeguards and reassess when conditions change",))


def assess_drawback_liability(b: LiabilityBasis) -> Assessment:
    if b.material_conflict:
        return Assessment(State.CONFLICTED, Action.PAUSE_AND_REVIEW,
                          ("material conflict in legal or factual basis",))
    required = {
        "jurisdiction/effective rule": b.jurisdiction_and_effective_rule_verified,
        "recognized duty/cause of action": b.recognized_duty_or_cause_of_action,
        "protected interest/elements": b.protected_interest_and_elements_defined,
        "actor attribution": b.actor_attribution_supported,
        "conduct/omission": b.required_conduct_or_omission_supported,
        "causation": b.causation_supported,
        "defenses/exceptions": b.defenses_and_exceptions_reviewed,
        "procedure/burden": b.procedure_and_burden_satisfied,
        "competent authority": b.competent_authority,
    }
    if b.loss_required:
        required["legally cognizable loss"] = b.legally_cognizable_loss_supported
    missing = [k for k, v in required.items() if v is not True]
    if missing:
        return Assessment(State.UNKNOWN, Action.MONITOR,
                          ("legal liability is not established; unresolved elements: " + ", ".join(missing),))
    return Assessment(State.SUPPORTED, Action.PAUSE_AND_REVIEW,
                      ("specified elements are supported for qualified legal review; this evaluator does not adjudicate liability",))

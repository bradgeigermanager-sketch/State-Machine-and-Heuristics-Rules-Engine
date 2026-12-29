"""Evidence-aware checks for counterproductivity and unintended consequences."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    CONTINUE = "CONTINUE"
    MONITOR = "MONITOR"
    MODIFY = "MODIFY"
    PAUSE_AND_REVIEW = "PAUSE_AND_REVIEW"
    STOP_OR_REPLACE = "STOP_OR_REPLACE"
    ESCALATE = "ESCALATE"


@dataclass(frozen=True)
class ImpactRecord:
    purpose_defined: Optional[bool] = None
    goal_basis_verified: Optional[bool] = None
    mechanism_recorded: Optional[bool] = None
    baseline_or_alternative_considered: Optional[bool] = None
    outcome_observed: Optional[bool] = None
    evidence_reliable: Optional[bool] = None
    causal_contribution_supported: Optional[bool] = None
    net_effect_supports_goals: Optional[bool] = None
    material_unintended_harm: Optional[bool] = None
    harm_causally_linked: Optional[bool] = None
    costs_and_opportunity_costs_assessed: Optional[bool] = None
    distribution_assessed: Optional[bool] = None
    time_horizon_assessed: Optional[bool] = None
    dependencies_and_displacement_assessed: Optional[bool] = None
    learning_and_capability_assessed: Optional[bool] = None
    feedback_and_stop_conditions_defined: Optional[bool] = None
    feasible_better_alternative: Optional[bool] = None
    safe_to_pause: Optional[bool] = None
    within_authority: Optional[bool] = None
    urgent_protective_need: bool = False
    material_conflict: bool = False
    high_stakes: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    action: Action
    reasons: tuple[str, ...]
    prohibited_inferences: tuple[str, ...]


_NON_ENTAILMENTS = (
    "good intention does not prove beneficial effect",
    "completion or compliance does not prove goal achievement",
    "temporal sequence alone does not prove causation",
    "an adverse outcome alone does not prove the action caused it",
    "local improvement does not prove net system improvement",
    "uncertain utility does not prove zero utility",
    "counterproductivity does not by itself prove deception or culpability",
    "one defective component does not invalidate every component of a larger process",
)


def evaluate_impact(record: ImpactRecord) -> Assessment:
    if record.material_conflict:
        return Assessment(State.CONFLICTED, Action.MONITOR,
                          ("materially conflicting impact evidence or objectives",),
                          _NON_ENTAILMENTS)

    if record.urgent_protective_need and record.within_authority is True:
        return Assessment(State.UNKNOWN, Action.ESCALATE,
                          ("urgent protective action may be necessary; limit scope and record prompt independent review",),
                          _NON_ENTAILMENTS)

    if record.material_unintended_harm is True and record.harm_causally_linked is True:
        if record.evidence_reliable is not True:
            return Assessment(State.UNKNOWN, Action.MONITOR,
                              ("causal link is asserted but supporting evidence reliability is not established",),
                              _NON_ENTAILMENTS)
        if record.within_authority is False:
            return Assessment(State.REFUTED, Action.ESCALATE,
                              ("material harm is causally linked; assessor lacks authority to direct correction",),
                              _NON_ENTAILMENTS)
        if record.safe_to_pause is True and record.high_stakes:
            return Assessment(State.REFUTED, Action.PAUSE_AND_REVIEW,
                              ("high-stakes material harm is linked and pausing is safe",),
                              _NON_ENTAILMENTS)
        if record.feasible_better_alternative is True:
            return Assessment(State.REFUTED, Action.STOP_OR_REPLACE,
                              ("material counterproductive effect is supported and a feasible better alternative exists",),
                              _NON_ENTAILMENTS)
        return Assessment(State.REFUTED, Action.MODIFY,
                          ("material counterproductive effect is supported; modify the implicated component and reassess",),
                          _NON_ENTAILMENTS)

    if (record.net_effect_supports_goals is False
            and record.evidence_reliable is True
            and record.causal_contribution_supported is True):
        return Assessment(State.REFUTED, Action.MODIFY,
                          ("reliable evidence indicates the action's net effect does not support the defined goals",),
                          _NON_ENTAILMENTS)

    if record.material_unintended_harm is True and record.harm_causally_linked is not True:
        return Assessment(State.UNKNOWN, Action.MONITOR,
                          ("material harm is reported but causal contribution is not established",),
                          _NON_ENTAILMENTS)

    required = {
        "purpose": record.purpose_defined,
        "legitimate goal basis": record.goal_basis_verified,
        "mechanism": record.mechanism_recorded,
        "baseline/alternative": record.baseline_or_alternative_considered,
        "observed outcome": record.outcome_observed,
        "reliable evidence": record.evidence_reliable,
        "causal contribution": record.causal_contribution_supported,
        "net effect": record.net_effect_supports_goals,
        "cost and opportunity cost": record.costs_and_opportunity_costs_assessed,
        "distribution": record.distribution_assessed,
        "time horizon": record.time_horizon_assessed,
        "dependencies/displacement": record.dependencies_and_displacement_assessed,
        "learning/capability": record.learning_and_capability_assessed,
        "feedback/stop conditions": record.feedback_and_stop_conditions_defined,
    }
    missing = [name for name, value in required.items() if value is not True]

    if missing:
        action = Action.PAUSE_AND_REVIEW if record.high_stakes and record.safe_to_pause is True else Action.MONITOR
        return Assessment(State.UNKNOWN, action,
                          ("impact assessment incomplete: " + ", ".join(missing),),
                          _NON_ENTAILMENTS)

    if record.net_effect_supports_goals is False:
        return Assessment(State.REFUTED, Action.MODIFY,
                          ("assessed net effect does not support the defined legitimate goals",),
                          _NON_ENTAILMENTS)

    if record.costs_and_opportunity_costs_assessed is False:
        return Assessment(State.UNKNOWN, Action.MONITOR,
                          ("costs and opportunity costs remain unassessed",), _NON_ENTAILMENTS)

    return Assessment(State.SUPPORTED, Action.CONTINUE,
                      ("assessed effects support the defined goals within the recorded scope and time horizon",),
                      _NON_ENTAILMENTS)

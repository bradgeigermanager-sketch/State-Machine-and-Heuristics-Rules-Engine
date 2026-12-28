"""Evaluate notoriety framing and incentive pathways without inferring causation."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    VERIFY_CLAIMS_AND_PURPOSE = "VERIFY_CLAIMS_AND_PURPOSE"
    REMOVE_STATUS_CONFERRING_FRAMING = "REMOVE_STATUS_CONFERRING_FRAMING"
    CONTEXTUALIZE_METRICS = "CONTEXTUALIZE_METRICS"
    REVIEW_MONETIZATION_AND_AMPLIFICATION = "REVIEW_MONETIZATION_AND_AMPLIFICATION"
    ASSESS_VICTIM_AND_COMMUNITY_IMPACT = "ASSESS_VICTIM_AND_COMMUNITY_IMPACT"
    TEST_INCENTIVE_PATHWAY = "TEST_INCENTIVE_PATHWAY"
    INDEPENDENT_REVIEW = "INDEPENDENT_REVIEW"
    NO_SPECIFIED_DEFECT = "NO_SPECIFIED_DEFECT"


@dataclass(frozen=True)
class PortrayalRecord:
    public_interest_purpose_defined: Optional[bool] = None
    factual_claims_verified: Optional[bool] = None
    allegations_distinguished_from_findings: Optional[bool] = None
    status_conferring_framing_present: Optional[bool] = None
    metrics_presented_as_achievement: Optional[bool] = None
    monetization_or_engagement_reward_present: Optional[bool] = None
    amplification_mechanism_documented: Optional[bool] = None
    subject_benefit_evidence: Optional[bool] = None
    subject_sought_or_responded_to_benefit: Optional[bool] = None
    incentive_causal_evidence: Optional[bool] = None
    victim_community_impact_assessed: Optional[bool] = None
    necessity_and_proportionality_assessed: Optional[bool] = None
    material_conflict: bool = False
    high_impact_or_vulnerable_audience: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    actions: tuple[Action, ...]
    reasons: tuple[str, ...]
    non_entailments: tuple[str, ...]


NON_ENTAILMENTS = (
    "attention does not establish approval, admiration, or endorsement",
    "views, searches, reposts, and rankings do not by themselves establish influence or prestige",
    "publisher monetization does not establish that the subject received a benefit",
    "later publicity does not establish an earlier motive",
    "a possible incentive pathway does not establish a causal effect",
    "critical or documentary coverage does not by itself establish endorsement",
    "a glamorizing element does not by itself establish the publisher's intent",
)


def assess_portrayal(r: PortrayalRecord) -> Assessment:
    if r.material_conflict:
        return Assessment(State.CONFLICTED, (Action.INDEPENDENT_REVIEW,),
                          ("materially conflicting evidence about claims, framing, benefits, or effects",),
                          NON_ENTAILMENTS)

    actions: list[Action] = []
    reasons: list[str] = []
    if r.public_interest_purpose_defined is not True:
        actions.append(Action.VERIFY_CLAIMS_AND_PURPOSE)
        reasons.append("public-interest purpose is not established")
    if r.factual_claims_verified is not True or r.allegations_distinguished_from_findings is not True:
        actions.append(Action.VERIFY_CLAIMS_AND_PURPOSE)
        reasons.append("claim accuracy or allegation/finding distinctions need verification")
    if r.status_conferring_framing_present is True or r.metrics_presented_as_achievement is True:
        actions.append(Action.REMOVE_STATUS_CONFERRING_FRAMING)
        reasons.append("presentation risks converting notoriety or attention into achievement or prestige")
    if r.metrics_presented_as_achievement is True:
        actions.append(Action.CONTEXTUALIZE_METRICS)
        reasons.append("audience metrics are presented without adequate distinction from approval or achievement")
    if r.monetization_or_engagement_reward_present is True or r.amplification_mechanism_documented is True:
        actions.append(Action.REVIEW_MONETIZATION_AND_AMPLIFICATION)
        reasons.append("distribution or commercial incentives warrant review, without assuming subject benefit")
    if r.incentive_causal_evidence is not True and (
        r.monetization_or_engagement_reward_present is True
        or r.subject_benefit_evidence is True
        or r.subject_sought_or_responded_to_benefit is True
    ):
        actions.append(Action.TEST_INCENTIVE_PATHWAY)
        reasons.append("a possible incentive pathway is present but causal effect is not established")
    if r.victim_community_impact_assessed is not True:
        actions.append(Action.ASSESS_VICTIM_AND_COMMUNITY_IMPACT)
        reasons.append("effects on victims, families, witnesses, or communities are not established as assessed")
    if r.necessity_and_proportionality_assessed is not True:
        actions.append(Action.VERIFY_CLAIMS_AND_PURPOSE)
        reasons.append("necessity and proportionality have not been established as assessed")

    if actions:
        # UNKNOWN is the default when a safeguard has not been assessed.
        # SUPPORTED is reserved for an affirmatively established presentation defect.
        defect = (r.status_conferring_framing_present is True
                  or r.metrics_presented_as_achievement is True
                  or r.factual_claims_verified is False
                  or r.allegations_distinguished_from_findings is False)
        return Assessment(State.SUPPORTED if defect else State.UNKNOWN,
                          tuple(dict.fromkeys(actions)), tuple(reasons), NON_ENTAILMENTS)

    required = (
        r.public_interest_purpose_defined, r.factual_claims_verified,
        r.allegations_distinguished_from_findings, r.status_conferring_framing_present,
        r.metrics_presented_as_achievement, r.monetization_or_engagement_reward_present,
        r.amplification_mechanism_documented, r.victim_community_impact_assessed,
        r.necessity_and_proportionality_assessed,
    )
    if any(value is None for value in required):
        return Assessment(State.UNKNOWN, (Action.INDEPENDENT_REVIEW,),
                          ("one or more material presentation safeguards remain unassessed",),
                          NON_ENTAILMENTS)
    return Assessment(State.REFUTED, (Action.NO_SPECIFIED_DEFECT,),
                      ("no specified framing defect was identified within the assessed scope; this does not prove absence of harmful effects",),
                      NON_ENTAILMENTS)


def assess_incentive_claim(r: PortrayalRecord) -> Assessment:
    """Assess only whether an incentive-effect claim is supported by supplied fields."""
    if r.material_conflict:
        return Assessment(State.CONFLICTED, (Action.INDEPENDENT_REVIEW,),
                          ("conflicting evidence bears on the proposed incentive pathway",),
                          NON_ENTAILMENTS)
    if r.incentive_causal_evidence is True:
        if r.subject_benefit_evidence is True and r.subject_sought_or_responded_to_benefit is True:
            return Assessment(State.SUPPORTED, (Action.TEST_INCENTIVE_PATHWAY,),
                              ("specified evidence supports an incentive pathway; scope, alternatives, and causal strength still require review",),
                              NON_ENTAILMENTS)
        return Assessment(State.UNKNOWN, (Action.TEST_INCENTIVE_PATHWAY,),
                          ("some causal evidence is asserted, but subject benefit and response are not both established",),
                          NON_ENTAILMENTS)
    if r.incentive_causal_evidence is False:
        return Assessment(State.REFUTED, (Action.NO_SPECIFIED_DEFECT,),
                          ("the supplied assessment does not support the specified causal incentive claim; this is not proof that no incentive could exist",),
                          NON_ENTAILMENTS)
    return Assessment(State.UNKNOWN, (Action.TEST_INCENTIVE_PATHWAY,),
                      ("causal incentive effect is not established",), NON_ENTAILMENTS)

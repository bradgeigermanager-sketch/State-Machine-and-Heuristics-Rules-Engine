"""Assess public-safety bulletins without converting publicity into prestige or proof."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    VERIFY_ISSUER_AND_STATUS = "VERIFY_ISSUER_AND_STATUS"
    CORRECT_OR_QUALIFY = "CORRECT_OR_QUALIFY"
    LABEL_HISTORICAL_OR_WITHDRAWN = "LABEL_HISTORICAL_OR_WITHDRAWN"
    ADD_SAFE_RESPONSE_GUIDANCE = "ADD_SAFE_RESPONSE_GUIDANCE"
    REMOVE_GLAMORIZING_FRAMING = "REMOVE_GLAMORIZING_FRAMING"
    LIMIT_UNNECESSARY_DISCLOSURE = "LIMIT_UNNECESSARY_DISCLOSURE"
    PRESERVE_AUDIT_COPY = "PRESERVE_AUDIT_COPY"
    COMPETENT_REVIEW = "COMPETENT_REVIEW"
    NO_SPECIFIED_DEFECT = "NO_SPECIFIED_DEFECT"


@dataclass(frozen=True)
class BulletinRecord:
    notice_type: Optional[str] = None
    operational_purpose_defined: Optional[bool] = None
    issuer_identified: Optional[bool] = None
    issuer_authority_verified: Optional[bool] = None
    current_status_verified: Optional[bool] = None
    review_or_expiry_recorded: Optional[bool] = None
    procedural_status_precise: Optional[bool] = None
    identity_and_claims_verified: Optional[bool] = None
    allegations_distinguished_from_findings: Optional[bool] = None
    corrections_and_withdrawals_checked: Optional[bool] = None
    safe_reporting_channel_present: Optional[bool] = None
    discourages_personal_confrontation: Optional[bool] = None
    disclosure_proportionate: Optional[bool] = None
    glamorizing_or_status_conferring_framing: Optional[bool] = None
    stale_copy_presented_as_current: Optional[bool] = None
    material_conflict: bool = False
    historical_copy: bool = False
    withdrawn_or_resolved: bool = False
    high_risk_publication: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    actions: tuple[Action, ...]
    reasons: tuple[str, ...]
    prohibited_inferences: tuple[str, ...]


_NON_ENTAILMENTS = (
    "a bulletin does not itself prove guilt or conviction",
    "publicity or repeated circulation does not establish power, success, competence, legitimacy, or admiration",
    "a reward amount does not measure the subject's worth or capability",
    "attention and reposts are not independent corroboration or proof of public approval",
    "a notice's official appearance does not prove every detail is accurate or current",
    "a report or resemblance is a lead, not proof",
    "avoiding glamorization does not justify suppressing accurate public-safety information",
)


def assess_bulletin(r: BulletinRecord) -> Assessment:
    if r.material_conflict:
        return Assessment(
            State.CONFLICTED, (Action.COMPETENT_REVIEW,),
            ("materially conflicting evidence about the notice, identity, issuer, or status",),
            _NON_ENTAILMENTS,
        )

    actions: list[Action] = []
    reasons: list[str] = []

    if r.issuer_identified is not True or r.issuer_authority_verified is not True:
        actions.append(Action.VERIFY_ISSUER_AND_STATUS)
        reasons.append("issuer identity or authority is not established")
    if r.current_status_verified is not True or r.corrections_and_withdrawals_checked is not True:
        actions.append(Action.VERIFY_ISSUER_AND_STATUS)
        reasons.append("current status, correction, or withdrawal has not been verified")
    if r.historical_copy or r.withdrawn_or_resolved or r.stale_copy_presented_as_current is True:
        actions.append(Action.LABEL_HISTORICAL_OR_WITHDRAWN)
        reasons.append("historical, withdrawn, resolved, or stale material must not be presented as current")
    if r.procedural_status_precise is False or r.allegations_distinguished_from_findings is False:
        actions.append(Action.CORRECT_OR_QUALIFY)
        reasons.append("procedural status or allegation/finding distinction is inaccurate or imprecise")
    if r.identity_and_claims_verified is False:
        actions.append(Action.CORRECT_OR_QUALIFY)
        reasons.append("identity or material claims are not supported as presented")
    if r.safe_reporting_channel_present is not True or r.discourages_personal_confrontation is not True:
        actions.append(Action.ADD_SAFE_RESPONSE_GUIDANCE)
        reasons.append("safe authorized reporting guidance is incomplete")
    if r.disclosure_proportionate is False:
        actions.append(Action.LIMIT_UNNECESSARY_DISCLOSURE)
        reasons.append("published detail may exceed the defined public-safety purpose")
    if r.glamorizing_or_status_conferring_framing is True:
        actions.append(Action.REMOVE_GLAMORIZING_FRAMING)
        reasons.append("presentation risks converting operational publicity into prestige or celebrity")
    if r.operational_purpose_defined is False:
        actions.append(Action.CORRECT_OR_QUALIFY)
        reasons.append("the operational purpose is not defined")
    if r.review_or_expiry_recorded is False:
        actions.append(Action.VERIFY_ISSUER_AND_STATUS)
        reasons.append("review or expiry control is not recorded")

    if actions:
        unique_actions = tuple(dict.fromkeys(actions))
        state = State.SUPPORTED if any(v is False for v in (
            r.procedural_status_precise, r.identity_and_claims_verified,
            r.disclosure_proportionate, r.glamorizing_or_status_conferring_framing,
            r.stale_copy_presented_as_current, r.operational_purpose_defined,
        )) else State.UNKNOWN
        return Assessment(state, unique_actions, tuple(reasons), _NON_ENTAILMENTS)

    required = (
        r.operational_purpose_defined, r.issuer_identified,
        r.issuer_authority_verified, r.current_status_verified,
        r.review_or_expiry_recorded, r.procedural_status_precise,
        r.identity_and_claims_verified, r.allegations_distinguished_from_findings,
        r.corrections_and_withdrawals_checked, r.safe_reporting_channel_present,
        r.discourages_personal_confrontation, r.disclosure_proportionate,
        r.glamorizing_or_status_conferring_framing,
    )
    if any(v is None for v in required):
        return Assessment(State.UNKNOWN, (Action.VERIFY_ISSUER_AND_STATUS,),
                          ("one or more material bulletin safeguards remain unassessed",),
                          _NON_ENTAILMENTS)
    return Assessment(State.REFUTED, (Action.NO_SPECIFIED_DEFECT,),
                      ("no specified bulletin defect was identified within the assessed scope; this is not a certification of legal validity or factual truth",),
                      _NON_ENTAILMENTS)

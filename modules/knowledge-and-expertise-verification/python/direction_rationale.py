"""Evaluate direction quality, rationale disclosure, reproducibility, and utility.

This is a policy guardrail, not a mind-reading or universal instruction-validity test.
Missing information remains UNKNOWN; it is not silently converted into deception or
proof that the action is useless.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Recommendation(str, Enum):
    PROCEED = "PROCEED"
    CLARIFY = "CLARIFY"
    PROCEED_WITH_BOUNDED_EXPLANATION = "PROCEED_WITH_BOUNDED_EXPLANATION"
    DEFER_OR_REVIEW = "DEFER_OR_REVIEW"
    NARROW_OR_STOP = "NARROW_OR_STOP"
    DOCUMENT_AND_IMPROVE = "DOCUMENT_AND_IMPROVE"


class Disclosure(str, Enum):
    PROVIDED = "PROVIDED"
    NOT_PROVIDED = "NOT_PROVIDED"
    UNKNOWN = "UNKNOWN"
    DEFERRED = "DEFERRED"
    RESTRICTED = "RESTRICTED"
    UNAVAILABLE = "UNAVAILABLE"
    MISREPRESENTED = "MISREPRESENTED"


@dataclass(frozen=True)
class DirectionRecord:
    action_clear: Optional[bool] = None
    purpose_identified: Optional[bool] = None
    rationale_known: Optional[bool] = None
    rationale_evidence_checked: Optional[bool] = None
    rationale_sound: Optional[bool] = None
    disclosure: Disclosure = Disclosure.UNKNOWN
    restriction_basis: Optional[bool] = None
    restriction_narrow_and_time_limited: Optional[bool] = None
    safe_essentials_provided: Optional[bool] = None
    urgency: bool = False
    authorized: Optional[bool] = None
    safe: Optional[bool] = None
    applicable: Optional[bool] = None
    method_repeatable: Optional[bool] = None
    success_criteria_defined: Optional[bool] = None
    recipient_expected_to_repeat: bool = False
    learning_support_provided: Optional[bool] = None
    utility_evidence: Optional[bool] = None
    alternatives_considered: Optional[bool] = None
    costs_and_risks_considered: Optional[bool] = None
    outcome_verified: Optional[bool] = None
    material_conflict: bool = False
    deception_evidence: bool = False
    misleading_claim_evidence: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    recommendation: Recommendation
    reasons: tuple[str, ...]
    prohibited_inferences: tuple[str, ...]


_PROHIBITED = (
    "withholding rationale does not by itself prove deception or bad intent",
    "a claimed rationale does not prove factual or logical soundness",
    "compliance does not prove understanding, agreement, or endorsement",
    "one successful execution does not prove repeatability or transferable competence",
    "lack of immediate benefit does not prove the action has no utility",
    "lack of explanation does not prove that no rationale exists",
)


def evaluate_direction(record: DirectionRecord) -> Assessment:
    if record.material_conflict:
        return Assessment(State.CONFLICTED, Recommendation.CLARIFY,
                          ("materially conflicting evidence or instructions",), _PROHIBITED)

    if record.deception_evidence or record.misleading_claim_evidence:
        return Assessment(State.REFUTED, Recommendation.DEFER_OR_REVIEW,
                          ("independent evidence indicates deceptive or materially misleading presentation; assess scope and fairness",),
                          _PROHIBITED)

    if record.authorized is False or record.safe is False or record.applicable is False:
        return Assessment(State.REFUTED, Recommendation.NARROW_OR_STOP,
                          ("direction is identified as unauthorized, unsafe, or inapplicable",), _PROHIBITED)

    if record.urgency and record.safe is True and record.authorized is True:
        if record.safe_essentials_provided is True:
            return Assessment(State.SUPPORTED, Recommendation.PROCEED_WITH_BOUNDED_EXPLANATION,
                              ("urgent action has a safe and authorized basis; provide essential limits now and fuller rationale later",),
                              _PROHIBITED)

    if record.disclosure == Disclosure.RESTRICTED:
        if (record.restriction_basis is True
                and record.restriction_narrow_and_time_limited is True
                and record.safe_essentials_provided is True):
            return Assessment(State.SUPPORTED, Recommendation.PROCEED_WITH_BOUNDED_EXPLANATION,
                              ("limited disclosure has a recorded basis, narrow duration/scope, and safe essentials",),
                              _PROHIBITED)
        return Assessment(State.UNKNOWN, Recommendation.CLARIFY,
                          ("disclosure restriction lacks a verified basis, narrow scope, duration, or safe explanation",),
                          _PROHIBITED)

    if record.disclosure == Disclosure.MISREPRESENTED:
        return Assessment(State.REFUTED, Recommendation.DEFER_OR_REVIEW,
                          ("rationale or disclosure is recorded as misrepresented",), _PROHIBITED)

    if record.rationale_sound is False or record.utility_evidence is False:
        return Assessment(State.REFUTED, Recommendation.NARROW_OR_STOP,
                          ("rationale is unsound or evidence indicates no utility in the stated context; reassess alternatives",),
                          _PROHIBITED)

    required = {
        "action clarity": record.action_clear,
        "purpose identification": record.purpose_identified,
        "rationale availability": record.rationale_known,
        "rationale verification": record.rationale_evidence_checked,
        "rationale soundness": record.rationale_sound,
        "authorization": record.authorized,
        "safety": record.safe,
        "applicability": record.applicable,
        "utility assessment": record.utility_evidence,
        "alternatives assessment": record.alternatives_considered,
        "cost/risk assessment": record.costs_and_risks_considered,
    }
    missing = tuple(name for name, value in required.items() if value is not True)
    if record.recipient_expected_to_repeat:
        if record.method_repeatable is not True:
            missing += ("repeatable method",)
        if record.success_criteria_defined is not True:
            missing += ("success criteria",)
        if record.learning_support_provided is not True:
            missing += ("learning/transfer support",)

    if missing:
        if record.urgency and record.safe is True and record.authorized is True:
            return Assessment(State.UNKNOWN, Recommendation.PROCEED_WITH_BOUNDED_EXPLANATION,
                              ("urgent, safe, authorized action may proceed only within known limits; unresolved: " + ", ".join(missing),),
                              _PROHIBITED)
        return Assessment(State.UNKNOWN, Recommendation.CLARIFY,
                          ("insufficiently established: " + ", ".join(missing),), _PROHIBITED)

    if record.outcome_verified is not True:
        return Assessment(State.UNKNOWN, Recommendation.DOCUMENT_AND_IMPROVE,
                          ("instruction may be justified, but outcome has not been verified",), _PROHIBITED)

    return Assessment(State.SUPPORTED, Recommendation.PROCEED,
                      ("action, rationale, authority, applicability, utility, and relevant learning/repetition needs are supported",),
                      _PROHIBITED)

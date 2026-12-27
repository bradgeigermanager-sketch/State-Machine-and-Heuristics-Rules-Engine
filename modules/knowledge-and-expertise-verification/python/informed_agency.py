"""Evaluate whether advice supports informed agency without conflating advice and authority."""
from dataclasses import dataclass, field
from enum import Enum
from typing import List


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Agency(str, Enum):
    ENABLED = "ENABLED"
    PARTIALLY_ENABLED = "PARTIALLY_ENABLED"
    UNDERMINED = "UNDERMINED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Pressure(str, Enum):
    NONE_IDENTIFIED = "NONE_IDENTIFIED"
    PRESENT_FOR_REVIEW = "PRESENT_FOR_REVIEW"
    SUBSTANTIATED = "SUBSTANTIATED"
    CONFLICTED = "CONFLICTED"


class Authority(str, Enum):
    ESTABLISHED = "ESTABLISHED"
    NOT_ESTABLISHED = "NOT_ESTABLISHED"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"
    CONFLICTED = "CONFLICTED"


class Voluntariness(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONSTRAINED = "CONSTRAINED"
    NOT_ESTABLISHED = "NOT_ESTABLISHED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    CONFLICTED = "CONFLICTED"


class Response(str, Enum):
    PROCEED = "PROCEED"
    CLARIFY_AUTHORITY = "CLARIFY_AUTHORITY"
    DISCLOSE_AND_REASSESS = "DISCLOSE_AND_REASSESS"
    RESTORE_OPTIONS = "RESTORE_OPTIONS"
    SEEK_INDEPENDENT_REVIEW = "SEEK_INDEPENDENT_REVIEW"
    PAUSE_IF_SAFE = "PAUSE_IF_SAFE"
    CORRECT_AND_NOTIFY = "CORRECT_AND_NOTIFY"
    URGENT_LIMITED_PROTECTION = "URGENT_LIMITED_PROTECTION"


@dataclass
class AgencyRecord:
    act_type: str = "advice"  # information, advice, instruction, authorization, decision, persuasion
    decision_owner_identified: bool = False
    authority_basis_verified: bool = False
    scope_defined: bool = False
    facts_separated_from_assumptions: bool = False
    material_reasons_explained: bool = False
    material_alternatives_presented: bool = False
    material_risks_and_tradeoffs_disclosed: bool = False
    uncertainty_disclosed: bool = False
    competence_limits_disclosed: bool = False
    conflicts_disclosed: bool = False
    questions_and_disagreement_permitted: bool = False
    reasonable_consideration_time: bool = False
    source_access_or_independent_review_available: bool = False
    recipient_understanding_checked: bool = False
    pressure_indicators: bool = False
    pressure_substantiated: bool = False
    material_omission_or_deception: bool = False
    retaliation_for_declining: bool = False
    urgency_evidenced: bool = False
    protective_authority_verified: bool = False
    restriction_narrow_and_time_limited: bool = False
    urgent_review_defined: bool = False
    material_error_discovered: bool = False
    correction_issued: bool = False
    affected_recipients_notified: bool = False
    reliance_evidenced: bool = False
    conflicting_evidence: bool = False


@dataclass
class AgencyEvaluation:
    evidence_state: State
    agency: Agency
    pressure: Pressure
    authority: Authority
    voluntariness: Voluntariness
    response: Response
    missing_elements: List[str] = field(default_factory=list)
    guardrails: List[str] = field(default_factory=list)


def evaluate_agency(record: AgencyRecord) -> AgencyEvaluation:
    guardrails = [
        "advice does not itself confer instruction, decision, or authorization power",
        "expertise does not itself confer authority over the recipient",
        "acceptance does not prove understanding or voluntariness",
        "refusal does not prove incompetence, hostility, or bad faith",
        "compliance does not prove agreement or endorsement",
        "pressure indicators prompt inquiry but do not alone prove deception or coercion",
        "a valid emergency restriction does not justify broader or indefinite restrictions",
    ]
    if record.conflicting_evidence:
        return AgencyEvaluation(State.CONFLICTED, Agency.CONFLICTED, Pressure.CONFLICTED,
                                Authority.CONFLICTED, Voluntariness.CONFLICTED,
                                Response.SEEK_INDEPENDENT_REVIEW, [], guardrails)

    authority = (Authority.ESTABLISHED if record.authority_basis_verified and record.scope_defined
                 else Authority.NOT_ESTABLISHED)
    if record.act_type in {"instruction", "authorization", "decision"} and authority != Authority.ESTABLISHED:
        authority = Authority.NOT_ESTABLISHED
        authority_response = Response.CLARIFY_AUTHORITY
    else:
        authority_response = None

    if record.pressure_substantiated or record.retaliation_for_declining or record.material_omission_or_deception:
        pressure = Pressure.SUBSTANTIATED
        agency = Agency.UNDERMINED
        response = Response.RESTORE_OPTIONS
        state = State.SUPPORTED
    elif record.pressure_indicators:
        pressure = Pressure.PRESENT_FOR_REVIEW
        agency = Agency.UNKNOWN
        response = Response.DISCLOSE_AND_REASSESS
        state = State.UNKNOWN
    else:
        pressure = Pressure.NONE_IDENTIFIED
        agency = Agency.UNKNOWN
        response = Response.PROCEED
        state = State.UNKNOWN

    if authority_response:
        response = authority_response

    if record.urgency_evidenced:
        if (record.protective_authority_verified and record.restriction_narrow_and_time_limited
                and record.urgent_review_defined):
            response = Response.URGENT_LIMITED_PROTECTION
        elif response not in {Response.RESTORE_OPTIONS, Response.SEEK_INDEPENDENT_REVIEW}:
            response = Response.PAUSE_IF_SAFE

    if record.material_error_discovered and not (
        record.correction_issued and record.affected_recipients_notified
    ):
        response = Response.CORRECT_AND_NOTIFY

    required = {
        "decision owner": record.decision_owner_identified,
        "defined scope": record.scope_defined,
        "facts distinguished from assumptions": record.facts_separated_from_assumptions,
        "material reasons": record.material_reasons_explained,
        "material alternatives": record.material_alternatives_presented,
        "risks and trade-offs": record.material_risks_and_tradeoffs_disclosed,
        "uncertainty": record.uncertainty_disclosed,
        "competence limits": record.competence_limits_disclosed,
        "conflicts": record.conflicts_disclosed,
        "questions and disagreement": record.questions_and_disagreement_permitted,
        "consideration time": record.reasonable_consideration_time,
        "source access or independent review": record.source_access_or_independent_review_available,
        "recipient understanding": record.recipient_understanding_checked,
    }
    missing = [name for name, ok in required.items() if not ok]

    if not record.pressure_indicators and not record.pressure_substantiated and not missing:
        agency = Agency.ENABLED
        state = State.SUPPORTED
    elif not record.pressure_substantiated and not record.retaliation_for_declining and not record.material_omission_or_deception:
        agency = Agency.PARTIALLY_ENABLED if not missing else Agency.UNKNOWN

    if record.act_type == "advice" and not record.authority_basis_verified:
        # Advice may be offered without coercive authority; it must not be represented as binding.
        if response == Response.PROCEED:
            response = Response.PROCEED

    if record.pressure_substantiated or record.retaliation_for_declining:
        voluntariness = Voluntariness.CONSTRAINED
    elif record.questions_and_disagreement_permitted and record.reasonable_consideration_time:
        voluntariness = Voluntariness.SUPPORTED
    else:
        voluntariness = Voluntariness.NOT_ESTABLISHED

    return AgencyEvaluation(state, agency, pressure, authority, voluntariness,
                            response, missing, guardrails)

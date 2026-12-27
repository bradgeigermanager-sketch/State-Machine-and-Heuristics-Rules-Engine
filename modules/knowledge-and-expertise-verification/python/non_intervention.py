"""Conservative evaluator for silence, non-objection, and non-intervention claims."""
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class Status(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Claim(str, Enum):
    SUPPORT = "SUPPORT"
    ENDORSEMENT = "ENDORSEMENT"
    CONSENT = "CONSENT"
    AUTHORIZATION = "AUTHORIZATION"
    AWARENESS = "AWARENESS"
    CAPACITY = "CAPACITY"
    OPPORTUNITY = "OPPORTUNITY"
    DUTY = "DUTY"
    DELIBERATE_OMISSION = "DELIBERATE_OMISSION"
    BREACH = "BREACH"
    OPPOSITION = "OPPOSITION"


@dataclass
class NonInterventionRecord:
    non_action_observed: bool = False
    affirmative_position_evidence: bool = False
    position_evidence_locator: Optional[str] = None
    contrary_position_evidence: bool = False
    awareness_evidence: bool = False
    opportunity_evidence: bool = False
    capacity_evidence: bool = False
    duty_basis_identified: bool = False
    duty_applicable: bool = False
    authority_or_role_evidence: bool = False
    deliberate_choice_evidence: bool = False
    mental_state_required: bool = False
    mental_state_evidence: bool = False
    causation_required: bool = False
    causation_evidence: bool = False
    procedure_satisfied: bool = False
    exceptions_reviewed: bool = False
    conflicts: bool = False
    explicit_opposition_evidence: bool = False
    scope: str = ""


@dataclass
class Evaluation:
    status: Status
    permitted_inferences: List[str] = field(default_factory=list)
    prohibited_inferences: List[str] = field(default_factory=list)
    missing_elements: List[str] = field(default_factory=list)


def evaluate_claim(record: NonInterventionRecord, claim: Claim) -> Evaluation:
    prohibited = [
        "non-intervention alone does not establish support or endorsement",
        "silence alone does not establish awareness, consent, authorization, or agreement",
        "absence of prevention alone does not establish capacity, opportunity, duty, or responsibility",
        "non-action alone does not establish deliberate choice, motive, or causation",
    ]
    if record.conflicts:
        return Evaluation(Status.CONFLICTED, prohibited_inferences=prohibited,
                          missing_elements=["resolve material evidence conflicts"])
    if claim in (Claim.SUPPORT, Claim.ENDORSEMENT, Claim.CONSENT, Claim.AUTHORIZATION):
        if record.affirmative_position_evidence and record.position_evidence_locator:
            return Evaluation(Status.SUPPORTED,
                              permitted_inferences=[f"{claim.value} supported only within the scope of the located affirmative evidence"],
                              prohibited_inferences=prohibited)
        if record.contrary_position_evidence:
            return Evaluation(Status.REFUTED, prohibited_inferences=prohibited)
        return Evaluation(Status.UNKNOWN, prohibited_inferences=prohibited,
                          missing_elements=["affirmative position evidence and locator"])
    if claim == Claim.AWARENESS:
        ok = record.awareness_evidence
        return Evaluation(Status.SUPPORTED if ok else Status.UNKNOWN,
                          prohibited_inferences=prohibited,
                          missing_elements=[] if ok else ["evidence of awareness at the relevant time"])
    if claim == Claim.OPPORTUNITY:
        ok = record.opportunity_evidence
        return Evaluation(Status.SUPPORTED if ok else Status.UNKNOWN,
                          prohibited_inferences=prohibited,
                          missing_elements=[] if ok else ["evidence of meaningful opportunity"])
    if claim == Claim.CAPACITY:
        ok = record.capacity_evidence
        return Evaluation(Status.SUPPORTED if ok else Status.UNKNOWN,
                          prohibited_inferences=prohibited,
                          missing_elements=[] if ok else ["evidence of practical and lawful capacity"])
    if claim == Claim.DUTY:
        ok = record.duty_basis_identified and record.duty_applicable and record.authority_or_role_evidence
        return Evaluation(Status.SUPPORTED if ok else Status.UNKNOWN,
                          prohibited_inferences=prohibited,
                          missing_elements=[] if ok else ["identified applicable duty and actor's role/authority"])
    if claim == Claim.DELIBERATE_OMISSION:
        ok = record.deliberate_choice_evidence
        return Evaluation(Status.SUPPORTED if ok else Status.UNKNOWN,
                          prohibited_inferences=prohibited,
                          missing_elements=[] if ok else ["evidence that non-action was a deliberate choice"])
    if claim == Claim.BREACH:
        required = {
            "observed non-action in defined scope": record.non_action_observed and bool(record.scope),
            "applicable duty": record.duty_basis_identified and record.duty_applicable,
            "actor role or authority": record.authority_or_role_evidence,
            "awareness where evidenced/required": record.awareness_evidence,
            "meaningful opportunity": record.opportunity_evidence,
            "practical and lawful capacity": record.capacity_evidence,
            "deliberate omission where required by theory": record.deliberate_choice_evidence,
            "required mental state": (not record.mental_state_required) or record.mental_state_evidence,
            "required causation": (not record.causation_required) or record.causation_evidence,
            "fair procedure": record.procedure_satisfied,
            "exceptions and constraints reviewed": record.exceptions_reviewed,
        }
        missing = [name for name, satisfied in required.items() if not satisfied]
        return Evaluation(Status.SUPPORTED if not missing else Status.UNKNOWN,
                          permitted_inferences=["any supported finding is limited to the specifically established duty and scope"] if not missing else [],
                          prohibited_inferences=prohibited + ["a breach finding does not itself establish endorsement of the underlying conduct"],
                          missing_elements=missing)
    if claim == Claim.OPPOSITION:
        if record.explicit_opposition_evidence:
            return Evaluation(Status.SUPPORTED,
                              permitted_inferences=["opposition is supported only as to the evidenced object and scope"],
                              prohibited_inferences=prohibited)
        return Evaluation(Status.UNKNOWN, prohibited_inferences=prohibited,
                          missing_elements=["affirmative evidence of opposition"])
    return Evaluation(Status.UNKNOWN, prohibited_inferences=prohibited,
                      missing_elements=["claim not evaluated"])


def infer_endorsement_from_non_intervention(record: NonInterventionRecord) -> Evaluation:
    """Explicit convenience guard: non-action is never affirmative endorsement evidence."""
    return evaluate_claim(record, Claim.ENDORSEMENT)

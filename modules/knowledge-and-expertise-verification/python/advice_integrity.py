"""Conservative checks for factual/reasoning defects and deceptive-advice claims."""
from dataclasses import dataclass, field
from enum import Enum
from typing import List


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Quality(str, Enum):
    SOUND_WITHIN_SCOPE = "SOUND_WITHIN_SCOPE"
    QUALIFIED = "QUALIFIED"
    DEFECTIVE = "DEFECTIVE"
    NOT_ASSESSED = "NOT_ASSESSED"


class Intent(str, Enum):
    NOT_ASSESSED = "NOT_ASSESSED"
    UNKNOWN = "UNKNOWN"
    GOOD_FAITH_SUPPORTED = "GOOD_FAITH_SUPPORTED"
    KNOWING_MISREPRESENTATION_SUPPORTED = "KNOWING_MISREPRESENTATION_SUPPORTED"
    CONFLICTED = "CONFLICTED"


class Response(str, Enum):
    ACCEPT_WITHIN_SCOPE = "ACCEPT_WITHIN_SCOPE"
    QUALIFY = "QUALIFY"
    VERIFY = "VERIFY"
    CORRECT = "CORRECT"
    SEEK_INDEPENDENT_REVIEW = "SEEK_INDEPENDENT_REVIEW"
    PAUSE = "PAUSE"
    WITHDRAW = "WITHDRAW"
    INVESTIGATE = "INVESTIGATE"


@dataclass
class AdviceRecord:
    supportive_presentation: bool = False
    factual_premises_verified: bool = False
    sources_inspected_and_located: bool = False
    reasoning_checked: bool = False
    contrary_evidence_considered: bool = False
    material_omissions_checked: bool = False
    uncertainty_disclosed: bool = False
    scope_defined: bool = False
    adviser_competence_supported: bool = False
    authority_supported: bool = False
    conflicts_disclosed_and_assessed: bool = False
    material_factual_error: bool = False
    material_reasoning_error: bool = False
    material_omission: bool = False
    misrepresentation_evidenced: bool = False
    knowledge_or_intent_evidenced: bool = False
    intent_conflicted: bool = False
    independent_review_needed: bool = False
    independent_review_completed: bool = False
    high_stakes_or_irreversible: bool = False
    material_conditions_changed: bool = False
    reliance_evidenced: bool = False


@dataclass
class AdviceEvaluation:
    evidence_state: State
    quality: Quality
    intent: Intent
    response: Response
    defects: List[str] = field(default_factory=list)
    missing_checks: List[str] = field(default_factory=list)
    prohibited_inferences: List[str] = field(default_factory=list)


def evaluate_advice(record: AdviceRecord) -> AdviceEvaluation:
    prohibited = [
        "supportive tone does not establish accuracy, sound reasoning, competence, or good faith",
        "factual or reasoning error alone does not establish deception, dishonesty, negligence, or hostile intent",
        "conflict of interest alone does not establish falsity or corruption",
        "a correct outcome does not prove the reasoning was sound",
        "a harmful outcome alone does not prove the advice was unreasonable when given",
        "receipt or availability of advice does not establish reliance",
    ]
    if record.intent_conflicted:
        intent = Intent.CONFLICTED
    elif record.misrepresentation_evidenced and record.knowledge_or_intent_evidenced:
        intent = Intent.KNOWING_MISREPRESENTATION_SUPPORTED
    elif record.knowledge_or_intent_evidenced:
        intent = Intent.UNKNOWN
    else:
        intent = Intent.NOT_ASSESSED

    defects = []
    if record.material_factual_error:
        defects.append("material factual error")
    if record.material_reasoning_error:
        defects.append("material reasoning error")
    if record.material_omission:
        defects.append("material omission")
    if record.misrepresentation_evidenced:
        defects.append("misrepresentation evidence")

    missing = []
    checks = {
        "verified factual premises": record.factual_premises_verified,
        "inspected and traceable sources": record.sources_inspected_and_located,
        "reasoning review": record.reasoning_checked,
        "contrary evidence review": record.contrary_evidence_considered,
        "material omission review": record.material_omissions_checked,
        "uncertainty disclosure": record.uncertainty_disclosed,
        "defined scope": record.scope_defined,
        "competence within scope": record.adviser_competence_supported,
        "authority within scope": record.authority_supported,
        "conflict disclosure and assessment": record.conflicts_disclosed_and_assessed,
    }
    missing = [label for label, ok in checks.items() if not ok]

    if record.material_factual_error or record.material_reasoning_error or record.material_omission or record.misrepresentation_evidenced:
        quality = Quality.DEFECTIVE
        response = Response.CORRECT
        evidence_state = State.SUPPORTED
    elif record.independent_review_needed and not record.independent_review_completed:
        quality = Quality.NOT_ASSESSED
        response = Response.SEEK_INDEPENDENT_REVIEW
        evidence_state = State.UNKNOWN
    elif record.material_conditions_changed:
        quality = Quality.QUALIFIED
        response = Response.VERIFY
        evidence_state = State.UNKNOWN
    elif missing:
        quality = Quality.NOT_ASSESSED
        response = Response.PAUSE if record.high_stakes_or_irreversible else Response.VERIFY
        evidence_state = State.UNKNOWN
    else:
        quality = Quality.SOUND_WITHIN_SCOPE
        response = Response.ACCEPT_WITHIN_SCOPE
        evidence_state = State.SUPPORTED

    if record.intent_conflicted:
        evidence_state = State.CONFLICTED if intent == Intent.CONFLICTED else evidence_state
    if record.independent_review_needed and not record.independent_review_completed and record.high_stakes_or_irreversible:
        response = Response.PAUSE

    return AdviceEvaluation(evidence_state, quality, intent, response, defects, missing, prohibited)


def assess_deception(record: AdviceRecord) -> State:
    """A defect alone is insufficient; require misrepresentation and evidence of knowing/intentional conduct."""
    if record.intent_conflicted:
        return State.CONFLICTED
    if record.misrepresentation_evidenced and record.knowledge_or_intent_evidenced:
        return State.SUPPORTED
    if record.knowledge_or_intent_evidenced and not record.misrepresentation_evidenced:
        return State.UNKNOWN
    return State.UNKNOWN

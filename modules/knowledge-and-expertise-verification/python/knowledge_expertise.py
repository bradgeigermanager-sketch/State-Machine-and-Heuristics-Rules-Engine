"""Evidence-aware knowledge, familiarity, competence, and expertise decisions.

This is a deliberately small policy engine, not an ontology reasoner or credential evaluator.
Missing or inapplicable evidence is UNKNOWN; contradictory applicable evidence is CONFLICTED.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Optional


class Status(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class ConverseClass(str, Enum):
    VALID = "VALID"
    CONDITIONAL = "CONDITIONAL"
    INVALID = "INVALID"
    ORTHOGONAL = "ORTHOGONAL"


@dataclass(frozen=True)
class Evidence:
    domain: str
    level: str
    result: str
    age_days: int
    source: str = ""
    verified: bool = True

    def __post_init__(self):
        if self.age_days < 0:
            raise ValueError("age_days cannot be negative")
        if self.result not in {"pass", "fail"}:
            raise ValueError("result must be 'pass' or 'fail'")


@dataclass(frozen=True)
class Expectation:
    topic: str
    required_level: Optional[str]
    evidence_standard: Optional[str]
    reasonable_opportunity: Optional[bool]
    basis: Optional[str] = None


# Each rule lists every guard required for its conditional inference.
_CONVERSE_RULES = {
    "CP-01": (ConverseClass.CONDITIONAL,
              ("demonstrated", "scope_match", "level_match", "current", "proportionate")),
    "CP-02": (ConverseClass.INVALID, ()),
    "CP-03": (ConverseClass.CONDITIONAL,
              ("performance_demonstrated", "knowledge_necessary_to_task", "assessment_valid")),
    "CP-04": (ConverseClass.CONDITIONAL,
              ("expertise_supported", "standard_defines_competence")),
    "CP-05": (ConverseClass.ORTHOGONAL, ()),
    "CP-06": (ConverseClass.INVALID, ()),
    "CP-07": (ConverseClass.CONDITIONAL,
              ("verified", "scope_match", "reliable", "current", "non_conflicting")),
    "CP-08": (ConverseClass.CONDITIONAL,
              ("failed", "valid", "fair", "reliable", "scope_match")),
    "CP-09": (ConverseClass.CONDITIONAL,
              ("expectation_imposed", "reasonable_access", "opportunity_to_demonstrate")),
}


def classify_converse(rule_id: str) -> ConverseClass:
    """Return the declared logical classification; unknown identifiers are errors."""
    try:
        return _CONVERSE_RULES[rule_id][0]
    except KeyError:
        raise KeyError(f"unknown converse rule: {rule_id}") from None


def evaluate_converse(rule_id: str, guards: dict) -> Status:
    """Evaluate a converse rule without treating missing guards as satisfied.

    INVALID and ORTHOGONAL rules never create the proposed converse conclusion.
    Conditional rules return UNKNOWN unless every required guard is explicitly true.
    CP-08 is the only rule whose guarded result is REFUTED: it evaluates a scoped
    failed assessment, not a general statement about the subject.
    """
    classification, required = _CONVERSE_RULES.get(
        rule_id, (None, None)
    )
    if classification is None:
        raise KeyError(f"unknown converse rule: {rule_id}")
    if classification in {ConverseClass.INVALID, ConverseClass.ORTHOGONAL}:
        return Status.UNKNOWN
    if not all(guards.get(name) is True for name in required):
        return Status.UNKNOWN
    if rule_id == "CP-08":
        return Status.REFUTED
    return Status.SUPPORTED


def evaluate_evidence(
    evidence: Iterable[Evidence],
    requested_domain: str,
    requested_level: str,
    max_age_days: int,
) -> Status:
    """Evaluate only verified evidence matching exact domain and level."""
    if max_age_days < 0:
        raise ValueError("max_age_days cannot be negative")
    applicable = [
        item for item in evidence
        if item.verified
        and item.domain == requested_domain
        and item.level == requested_level
        and item.age_days <= max_age_days
    ]
    if not applicable:
        return Status.UNKNOWN
    outcomes = {item.result for item in applicable}
    if outcomes == {"pass", "fail"}:
        return Status.CONFLICTED
    if outcomes == {"pass"}:
        return Status.SUPPORTED
    return Status.REFUTED


def evaluate_expectation_fairness(expectation: Expectation) -> Status:
    """Assess whether an expectation is sufficiently specified and fairly enabled."""
    if (
        not expectation.topic
        or not expectation.required_level
        or not expectation.evidence_standard
        or expectation.reasonable_opportunity is not True
        or not expectation.basis
    ):
        return Status.UNKNOWN
    return Status.SUPPORTED


def authority_is_granted(explicit_grant: bool, expertise_status: Status) -> bool:
    """Expertise is never an authorization source; explicit grant is independently required."""
    del expertise_status
    return explicit_grant

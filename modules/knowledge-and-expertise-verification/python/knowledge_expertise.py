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
    del expertise_status  # Deliberately irrelevant to authorization.
    return explicit_grant

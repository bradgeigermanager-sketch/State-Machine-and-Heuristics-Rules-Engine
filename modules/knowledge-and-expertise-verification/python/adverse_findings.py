"""Guarded assessment of alleged non-compliance with an established expectation.

This module evaluates whether evidence supports a narrowly scoped breach finding.
It does not infer intent, blameworthiness, sanction, or legal liability.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class EvidenceState(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class FindingState(str, Enum):
    BREACH_SUPPORTED = "BREACH_SUPPORTED"
    NO_BREACH_SUPPORTED = "NO_BREACH_SUPPORTED"
    NOT_ASSESSABLE = "NOT_ASSESSABLE"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


@dataclass(frozen=True)
class ExpectationRecord:
    expectation_id: str
    explicit: bool
    established: bool
    applicable: bool
    communicated: bool
    scope_defined: bool
    criterion_defined: bool
    basis: Optional[str]
    effective_from: datetime
    effective_until: Optional[datetime] = None


@dataclass(frozen=True)
class OpportunityRecord:
    reasonable_opportunity: bool
    access_available: bool
    training_or_instruction_adequate: bool
    relevant_accommodations_considered: bool
    transition_phase_resolved: bool


@dataclass(frozen=True)
class ConductRecord:
    criterion_result: EvidenceState
    reliable: bool
    provenance_recorded: bool
    within_scope: bool
    observed_at: datetime
    description: str


@dataclass(frozen=True)
class ReviewRecord:
    valid_method: bool
    impartial_assessor: bool
    subject_response_considered: bool
    material_exceptions_considered: bool
    material_conflict_unresolved: bool = False
    causation_required: bool = False
    causation_result: EvidenceState = EvidenceState.UNKNOWN


@dataclass(frozen=True)
class Finding:
    state: FindingState
    expectation_id: str
    breach_supported: bool
    culpability_determined: bool
    reasons: tuple[str, ...]
    limitations: tuple[str, ...]


def _aware(value: datetime, field: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")


def evaluate_alleged_breach(
    expectation: ExpectationRecord,
    opportunity: OpportunityRecord,
    conduct: ConductRecord,
    review: ReviewRecord,
    assessed_at: datetime,
) -> Finding:
    """Return a bounded finding only when all required fairness/evidence gates pass."""
    _aware(assessed_at, "assessed_at")
    _aware(expectation.effective_from, "effective_from")
    _aware(conduct.observed_at, "observed_at")
    if expectation.effective_until is not None:
        _aware(expectation.effective_until, "effective_until")
        if expectation.effective_until <= expectation.effective_from:
            raise ValueError("effective_until must follow effective_from")

    reasons = []
    limitations = (
        "This result does not determine intent, negligence, culpability, sanction, or legal liability.",
        "A supported breach is limited to the named expectation, criterion, subject, and relevant time.",
        "No conclusion may be generalized to overall knowledge, competence, character, or expertise.",
    )

    if not expectation.explicit:
        return Finding(FindingState.NOT_ASSESSABLE, expectation.expectation_id, False, False,
            ("An implied or presumed expectation cannot independently support an adverse breach finding.",), limitations)
    if not expectation.established or not expectation.applicable:
        return Finding(FindingState.NOT_ASSESSABLE, expectation.expectation_id, False, False,
            ("The expectation is not established as applicable to this subject and event.",), limitations)
    if not expectation.communicated or not expectation.scope_defined or not expectation.criterion_defined or not expectation.basis:
        return Finding(FindingState.NOT_ASSESSABLE, expectation.expectation_id, False, False,
            ("Notice, scope, criterion, or authoritative basis is incomplete.",), limitations)
    if conduct.observed_at < expectation.effective_from or (
        expectation.effective_until is not None and conduct.observed_at >= expectation.effective_until
    ):
        return Finding(FindingState.NOT_ASSESSABLE, expectation.expectation_id, False, False,
            ("The alleged conduct falls outside the expectation's effective interval.",), limitations)
    if not opportunity.transition_phase_resolved:
        return Finding(FindingState.UNKNOWN, expectation.expectation_id, False, False,
            ("The applicable transition or adjustment phase is unresolved.",), limitations)
    if not all((opportunity.reasonable_opportunity, opportunity.access_available,
                opportunity.training_or_instruction_adequate,
                opportunity.relevant_accommodations_considered)):
        return Finding(FindingState.NOT_ASSESSABLE, expectation.expectation_id, False, False,
            ("A fair opportunity, access, instruction, or relevant accommodation has not been established.",), limitations)
    if not all((review.valid_method, review.impartial_assessor,
                review.subject_response_considered, review.material_exceptions_considered)):
        return Finding(FindingState.NOT_ASSESSABLE, expectation.expectation_id, False, False,
            ("Assessment validity, impartiality, response, or material-exception review is incomplete.",), limitations)
    if review.material_conflict_unresolved or conduct.criterion_result == EvidenceState.CONFLICTED:
        return Finding(FindingState.CONFLICTED, expectation.expectation_id, False, False,
            ("Material evidence conflicts remain unresolved.",), limitations)
    if not conduct.reliable or not conduct.provenance_recorded or not conduct.within_scope:
        return Finding(FindingState.UNKNOWN, expectation.expectation_id, False, False,
            ("Conduct evidence is unreliable, lacks provenance, or does not match the defined scope.",), limitations)
    if review.causation_required:
        if review.causation_result == EvidenceState.CONFLICTED:
            return Finding(FindingState.CONFLICTED, expectation.expectation_id, False, False,
                ("Required causation evidence is conflicted.",), limitations)
        if review.causation_result != EvidenceState.SUPPORTED:
            return Finding(FindingState.UNKNOWN, expectation.expectation_id, False, False,
                ("A required causal link is not established.",), limitations)
    if conduct.criterion_result == EvidenceState.SUPPORTED:
        reasons.append("Reliable, provenance-backed evidence supports that the defined criterion was not met.")
        return Finding(FindingState.BREACH_SUPPORTED, expectation.expectation_id, True, False,
            tuple(reasons), limitations)
    if conduct.criterion_result == EvidenceState.REFUTED:
        reasons.append("The available applicable evidence refutes the alleged failure to meet the criterion.")
        return Finding(FindingState.NO_BREACH_SUPPORTED, expectation.expectation_id, False, False,
            tuple(reasons), limitations)
    return Finding(FindingState.UNKNOWN, expectation.expectation_id, False, False,
        ("Evidence is insufficient to establish whether the criterion was met.",), limitations)

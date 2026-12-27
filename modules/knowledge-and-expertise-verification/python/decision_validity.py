"""Reusable validity gates for consequential decisions across domains.

Procedural validity and substantive correctness are separate dimensions.
This module records decisions and review outcomes; it does not itself grant
authority, execute sanctions, or determine legal validity.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Sequence


class DecisionKind(str, Enum):
    AUTHORIZATION = "AUTHORIZATION"
    ELIGIBILITY = "ELIGIBILITY"
    ACCESS = "ACCESS"
    GRANT = "GRANT"
    DENIAL = "DENIAL"
    SUSPENSION = "SUSPENSION"
    TERMINATION = "TERMINATION"
    EXCEPTION = "EXCEPTION"
    APPEAL = "APPEAL"
    REVERSAL = "REVERSAL"
    RENEWAL = "RENEWAL"
    OTHER = "OTHER"


class DecisionState(str, Enum):
    VALID_FOR_RELIANCE = "VALID_FOR_RELIANCE"
    INVALID = "INVALID"
    INCOMPLETE = "INCOMPLETE"
    CONFLICTED = "CONFLICTED"
    EXPIRED = "EXPIRED"
    SUPERSEDED = "SUPERSEDED"
    REQUIRES_REVIEW = "REQUIRES_REVIEW"


class TruthState(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


@dataclass(frozen=True)
class DecisionEvidence:
    evidence_id: str
    requirement_id: str
    state: TruthState
    reliable: bool
    provenance: bool
    in_scope: bool
    current: bool
    limitations: str = ""


@dataclass(frozen=True)
class DecisionRequirement:
    requirement_id: str
    description: str
    mandatory: bool = True
    applies: bool = True


@dataclass(frozen=True)
class DecisionRecord:
    decision_id: str
    kind: DecisionKind
    subject_id: str
    scope: str
    purpose: str
    decision_maker: str
    authority_basis: str
    authorized_to_decide: bool
    impartiality_checked: bool
    notice_given: bool
    response_opportunity: bool
    applicable_rules_identified: bool
    effective_from: str
    effective_until: Optional[str]
    requirements: tuple[DecisionRequirement, ...]
    evidence: tuple[DecisionEvidence, ...]
    substantive_result: TruthState
    recorded_at: str
    supersedes_decision_id: Optional[str] = None
    unresolved_conflict: bool = False


@dataclass(frozen=True)
class DecisionEvaluation:
    state: DecisionState
    procedural_validity: TruthState
    substantive_support: TruthState
    missing_requirements: tuple[str, ...]
    failed_requirements: tuple[str, ...]
    unsupported_requirements: tuple[str, ...]
    limitations: tuple[str, ...]


def evaluate_decision(record: DecisionRecord, as_of: str) -> DecisionEvaluation:
    """Evaluate a decision record without conflating process and merits.

    ISO-8601 timestamps are compared lexically; callers must normalize them
    to a common timezone and canonical representation before evaluation.
    """
    limitations = (
        "Procedural validity does not prove substantive correctness.",
        "This evaluator does not grant permissions, execute decisions, or determine legal validity.",
        "A decision applies only to its named subject, purpose, scope, and effective interval.",
        "Consequences, culpability, and enforcement require separate authority and review.",
    )
    if not all((record.decision_id, record.subject_id, record.scope,
                record.purpose, record.decision_maker, record.authority_basis,
                record.effective_from, record.recorded_at, as_of)):
        return DecisionEvaluation(DecisionState.INCOMPLETE, TruthState.UNKNOWN,
            record.substantive_result, (), (), ("decision identity, scope, purpose, authority or timestamps",), limitations)
    if record.effective_until and record.effective_until <= record.effective_from:
        return DecisionEvaluation(DecisionState.INVALID, TruthState.REFUTED,
            record.substantive_result, (), ("effective interval is empty or reversed",), (), limitations)
    if as_of < record.effective_from:
        return DecisionEvaluation(DecisionState.INCOMPLETE, TruthState.UNKNOWN,
            record.substantive_result, ("decision not yet effective",), (), (), limitations)
    if record.effective_until and as_of >= record.effective_until:
        return DecisionEvaluation(DecisionState.EXPIRED, TruthState.UNKNOWN,
            record.substantive_result, (), (), (), limitations)
    if record.unresolved_conflict:
        return DecisionEvaluation(DecisionState.CONFLICTED, TruthState.CONFLICTED,
            TruthState.CONFLICTED, (), (), (), limitations)

    failed = []
    missing = []
    unsupported = []
    if not record.authorized_to_decide:
        failed.append("decision-maker authority")
    if not record.impartiality_checked:
        missing.append("impartiality review")
    if not record.notice_given:
        missing.append("notice")
    if not record.response_opportunity:
        missing.append("opportunity to respond")
    if not record.applicable_rules_identified:
        missing.append("applicable rule identification")

    for req in record.requirements:
        if not req.applies:
            continue
        matching = [e for e in record.evidence if e.requirement_id == req.requirement_id]
        if not matching:
            if req.mandatory:
                missing.append(req.requirement_id)
            continue
        if any(e.state == TruthState.CONFLICTED for e in matching):
            return DecisionEvaluation(DecisionState.CONFLICTED, TruthState.CONFLICTED,
                record.substantive_result, tuple(missing), tuple(failed), tuple(unsupported), limitations)
        usable = [e for e in matching if e.reliable and e.provenance and e.in_scope and e.current]
        if not usable:
            unsupported.append(req.requirement_id)
            continue
        if req.mandatory and not any(e.state == TruthState.SUPPORTED for e in usable):
            if any(e.state == TruthState.REFUTED for e in usable):
                failed.append(req.requirement_id)
            else:
                unsupported.append(req.requirement_id)

    if failed:
        return DecisionEvaluation(DecisionState.INVALID, TruthState.REFUTED,
            record.substantive_result, tuple(missing), tuple(failed), tuple(unsupported), limitations)
    if missing or unsupported:
        return DecisionEvaluation(DecisionState.INCOMPLETE, TruthState.UNKNOWN,
            record.substantive_result, tuple(missing), (), tuple(unsupported), limitations)
    if record.substantive_result == TruthState.CONFLICTED:
        return DecisionEvaluation(DecisionState.CONFLICTED, TruthState.SUPPORTED,
            TruthState.CONFLICTED, (), (), (), limitations)
    if record.substantive_result == TruthState.UNKNOWN:
        return DecisionEvaluation(DecisionState.REQUIRES_REVIEW, TruthState.SUPPORTED,
            TruthState.UNKNOWN, (), (), (), limitations)
    return DecisionEvaluation(DecisionState.VALID_FOR_RELIANCE, TruthState.SUPPORTED,
        record.substantive_result, (), (), (), limitations)


@dataclass(frozen=True)
class ReviewEvent:
    review_id: str
    target_decision_id: str
    kind: DecisionKind
    reviewer: str
    authority_basis: str
    independent: bool
    evidence_state: TruthState
    outcome: str
    recorded_at: str
    superseding_decision_id: Optional[str] = None


@dataclass(frozen=True)
class DecisionHistory:
    original_decision_id: str
    events: tuple[ReviewEvent, ...]


def validate_review_event(event: ReviewEvent, original_decision_id: str) -> tuple[bool, tuple[str, ...]]:
    errors = []
    if not event.review_id or not event.target_decision_id or event.target_decision_id != original_decision_id:
        errors.append("review must identify the exact original decision")
    if not event.reviewer or not event.authority_basis:
        errors.append("reviewer and review authority basis are required")
    if not event.independent:
        errors.append("independent review is required for consequential review outcomes")
    if not event.recorded_at or not event.outcome:
        errors.append("review timestamp and outcome are required")
    if event.kind not in (DecisionKind.APPEAL, DecisionKind.REVERSAL, DecisionKind.RENEWAL):
        errors.append("review event kind must be appeal, reversal, or renewal")
    if event.kind == DecisionKind.REVERSAL and not event.superseding_decision_id:
        errors.append("reversal must point to a superseding decision record")
    return not errors, tuple(errors)


def append_review(history: DecisionHistory, event: ReviewEvent) -> DecisionHistory:
    """Append-only history: reject malformed events and never mutate prior events."""
    valid, errors = validate_review_event(event, history.original_decision_id)
    if not valid:
        raise ValueError("; ".join(errors))
    if any(existing.review_id == event.review_id for existing in history.events):
        raise ValueError("review_id must be unique within the decision history")
    return DecisionHistory(history.original_decision_id, history.events + (event,))

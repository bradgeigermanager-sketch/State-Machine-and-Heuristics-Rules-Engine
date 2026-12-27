"""Expectation-aware transition-period evaluator.

No transition period or duration is inferred from context alone. The caller supplies
an explicit, authoritative record and an evaluation time. This is a policy engine,
not a legal determination or a scheduler.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class PeriodState(str, Enum):
    NOT_ESTABLISHED = "NOT_ESTABLISHED"
    SCHEDULED = "SCHEDULED"
    ACTIVE = "ACTIVE"
    REVIEW_DUE = "REVIEW_DUE"
    CLOSED = "CLOSED"
    CONFLICTED = "CONFLICTED"


class ExpectationPhase(str, Enum):
    IMMEDIATE = "IMMEDIATE"
    DEFERRED = "DEFERRED"
    STAGED = "STAGED"
    REDUCED = "REDUCED"
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    RESTRICTED = "RESTRICTED"
    RESIDUAL = "RESIDUAL"
    UNKNOWN = "UNKNOWN"


class PeriodKind(str, Enum):
    ONBOARDING = "ONBOARDING"
    WARM_UP = "WARM_UP"
    ACCLIMATION = "ACCLIMATION"
    TRAINING = "TRAINING"
    PROBATION = "PROBATION"
    GRACE = "GRACE"
    COOLDOWN = "COOLDOWN"
    COOLING_OFF = "COOLING_OFF"
    SUSPENSION = "SUSPENSION"
    REENTRY = "REENTRY"
    HANDOVER = "HANDOVER"
    OFFBOARDING = "OFFBOARDING"


@dataclass(frozen=True)
class TransitionPeriod:
    kind: PeriodKind
    basis: str
    purpose: str
    starts_at: datetime
    affected_expectations: tuple[str, ...]
    planned_ends_at: Optional[datetime] = None
    closure_condition: Optional[str] = None
    review_at: Optional[datetime] = None
    communicated: bool = False
    authoritative: bool = False
    conflicted: bool = False

    def __post_init__(self):
        if self.starts_at.tzinfo is None:
            raise ValueError("starts_at must be timezone-aware")
        for value in (self.planned_ends_at, self.review_at):
            if value is not None and value.tzinfo is None:
                raise ValueError("period timestamps must be timezone-aware")
        if self.planned_ends_at and self.planned_ends_at <= self.starts_at:
            raise ValueError("planned_ends_at must be after starts_at")
        if not self.affected_expectations:
            raise ValueError("at least one affected expectation is required")


@dataclass(frozen=True)
class PhaseRule:
    expectation_id: str
    phase: ExpectationPhase
    basis: str
    communicated: bool
    milestone: Optional[str] = None
    threshold: Optional[str] = None
    minimum_safe_baseline: bool = False


@dataclass(frozen=True)
class TransitionEvaluation:
    period_state: PeriodState
    phase: ExpectationPhase
    reason: str


def evaluate_transition(
    period: Optional[TransitionPeriod],
    rule: Optional[PhaseRule],
    expectation_id: str,
    now: datetime,
    *,
    explicit_conflict: bool = False,
) -> TransitionEvaluation:
    """Evaluate one expectation; period status and phase remain separate dimensions."""
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")

    if explicit_conflict or (period is not None and period.conflicted):
        return TransitionEvaluation(
            PeriodState.CONFLICTED, ExpectationPhase.UNKNOWN,
            "Conflicting applicable transition records require resolution.",
        )

    # A separately established immediate safety baseline can apply without a transition.
    if rule and rule.expectation_id == expectation_id and rule.minimum_safe_baseline:
        return TransitionEvaluation(
            PeriodState.NOT_ESTABLISHED, ExpectationPhase.IMMEDIATE,
            "Minimum safe baseline is independently applicable.",
        )

    if period is None or not period.authoritative:
        return TransitionEvaluation(
            PeriodState.NOT_ESTABLISHED, ExpectationPhase.UNKNOWN,
            "No authoritative transition-period record establishes timing or duration.",
        )

    if expectation_id not in period.affected_expectations:
        return TransitionEvaluation(
            PeriodState.NOT_ESTABLISHED, ExpectationPhase.UNKNOWN,
            "This expectation is outside the recorded period scope.",
        )

    if now < period.starts_at:
        state = PeriodState.SCHEDULED
    elif period.planned_ends_at and now >= period.planned_ends_at:
        state = PeriodState.CLOSED
    else:
        state = PeriodState.ACTIVE

    if period.planned_ends_at is None and not period.closure_condition:
        return TransitionEvaluation(
            state, ExpectationPhase.UNKNOWN,
            "No planned end or objective closure condition establishes the period duration.",
        )

    if state == PeriodState.CLOSED:
        if rule and rule.expectation_id == expectation_id and rule.phase == ExpectationPhase.RESIDUAL:
            if rule.communicated and rule.basis:
                return TransitionEvaluation(
                    state, ExpectationPhase.RESIDUAL,
                    "Explicit residual obligation survives period closure.",
                )
        return TransitionEvaluation(
            state, ExpectationPhase.UNKNOWN,
            "Period has closed; no current phase is inferred without a new rule.",
        )

    if period.review_at and now >= period.review_at and state == PeriodState.ACTIVE:
        state = PeriodState.REVIEW_DUE

    if rule is None or rule.expectation_id != expectation_id:
        return TransitionEvaluation(
            state, ExpectationPhase.UNKNOWN,
            "No expectation-specific phase rule is recorded.",
        )
    if not rule.basis or not rule.communicated:
        return TransitionEvaluation(
            state, ExpectationPhase.UNKNOWN,
            "Phase rule lacks a basis or was not communicated.",
        )
    if rule.phase == ExpectationPhase.STAGED and not rule.milestone:
        return TransitionEvaluation(
            state, ExpectationPhase.UNKNOWN,
            "Staged phase requires an observable milestone.",
        )
    if rule.phase == ExpectationPhase.REDUCED and not rule.threshold:
        return TransitionEvaluation(
            state, ExpectationPhase.UNKNOWN,
            "Reduced phase requires an explicit temporary threshold.",
        )
    if state == PeriodState.SCHEDULED and rule.phase not in {
        ExpectationPhase.DEFERRED, ExpectationPhase.IMMEDIATE
    }:
        return TransitionEvaluation(
            state, ExpectationPhase.UNKNOWN,
            "A future period cannot activate an unstaged current phase.",
        )

    return TransitionEvaluation(
        state, rule.phase,
        "Expectation-specific, communicated phase rule applies within its recorded scope.",
    )

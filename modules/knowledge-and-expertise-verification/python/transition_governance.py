"""Governance for implicit expectations, interruptions, extensions and overlaps.

This module is deliberately conservative: contextual signals can trigger review,
but do not silently become binding expectations or adverse findings.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional, Sequence


class ExpectationBasisState(str, Enum):
    EXPLICIT = "EXPLICIT"
    IMPLIED_SUPPORTED = "IMPLIED_SUPPORTED"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    UNSUPPORTED = "UNSUPPORTED"
    CONFLICTED = "CONFLICTED"


class AdjustmentKind(str, Enum):
    INTERRUPTION = "INTERRUPTION"
    RESUMPTION = "RESUMPTION"
    EXTENSION = "EXTENSION"
    SCOPE_CHANGE = "SCOPE_CHANGE"
    EARLY_CLOSURE = "EARLY_CLOSURE"


class ResolutionState(str, Enum):
    SELECTED = "SELECTED"
    CONFLICTED = "CONFLICTED"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class ExpectationDeclaration:
    expectation_id: str
    explicit: bool = False
    role_or_policy_basis: Optional[str] = None
    communicated: bool = False
    reasonable_access: bool = False
    consistent_practice: bool = False
    reasonable_opportunity: bool = False
    scope_defined: bool = False
    conflicting_evidence: bool = False


@dataclass(frozen=True)
class ExpectationBasisEvaluation:
    state: ExpectationBasisState
    binding_for_assessment: bool
    may_support_adverse_finding: bool
    reasons: tuple[str, ...]


def evaluate_expectation_basis(declaration: ExpectationDeclaration) -> ExpectationBasisEvaluation:
    """Assess expectation status, not whether a person breached it or is culpable."""
    if declaration.conflicting_evidence:
        return ExpectationBasisEvaluation(
            ExpectationBasisState.CONFLICTED, False, False,
            ("Conflicting evidence about the expectation requires review.",),
        )
    if declaration.explicit:
        complete = all((
            declaration.role_or_policy_basis,
            declaration.communicated,
            declaration.scope_defined,
            declaration.reasonable_opportunity,
        ))
        if complete:
            return ExpectationBasisEvaluation(
                ExpectationBasisState.EXPLICIT, True, False,
                ("The expectation is sufficiently established for prospective assessment; this does not establish breach, fault, or culpability.",),
            )
        return ExpectationBasisEvaluation(
            ExpectationBasisState.REVIEW_REQUIRED, False, False,
            ("An explicit label is present, but basis, notice, scope or opportunity is incomplete.",),
        )

    signals = (
        bool(declaration.role_or_policy_basis),
        declaration.communicated,
        declaration.reasonable_access,
        declaration.consistent_practice,
        declaration.reasonable_opportunity,
        declaration.scope_defined,
    )
    if all(signals):
        return ExpectationBasisEvaluation(
            ExpectationBasisState.IMPLIED_SUPPORTED, True, False,
            ("Multiple documented contextual signals support prospective clarification and alignment; the implied expectation cannot alone support an adverse finding.",),
        )
    if any(signals):
        return ExpectationBasisEvaluation(
            ExpectationBasisState.REVIEW_REQUIRED, False, False,
            ("Some contextual signals exist, but the implied expectation is not sufficiently established.",),
        )
    return ExpectationBasisEvaluation(
        ExpectationBasisState.UNSUPPORTED, False, False,
        ("No adequate basis establishes this expectation.",),
    )


@dataclass(frozen=True)
class PeriodAdjustment:
    kind: AdjustmentKind
    occurred_at: datetime
    basis: str
    reason: str
    affected_expectations: tuple[str, ...]
    approved_by: Optional[str] = None
    communicated: bool = False
    revised_ends_at: Optional[datetime] = None
    pause_clock: bool = False

    def __post_init__(self):
        if self.occurred_at.tzinfo is None:
            raise ValueError("occurred_at must be timezone-aware")
        if self.revised_ends_at is not None and self.revised_ends_at.tzinfo is None:
            raise ValueError("revised_ends_at must be timezone-aware")
        if self.revised_ends_at is not None and self.revised_ends_at <= self.occurred_at:
            raise ValueError("revised_ends_at must follow occurred_at")
        if not self.affected_expectations:
            raise ValueError("adjustment must identify at least one affected expectation")


@dataclass(frozen=True)
class AdjustmentEvaluation:
    accepted: bool
    changes_period_clock: bool
    effective_end: Optional[datetime]
    requires_quantification: bool
    reasons: tuple[str, ...]


def evaluate_adjustments(original_end: Optional[datetime],
                         adjustments: Sequence[PeriodAdjustment],
                         expectation_id: str) -> AdjustmentEvaluation:
    """Apply only explicit, scoped and approved adjustments; never auto-reset time."""
    if original_end is not None and original_end.tzinfo is None:
        raise ValueError("original_end must be timezone-aware")
    end = original_end
    accepted_any = False
    clock_changed = False
    requires_quantification = False
    reasons = []
    for event in sorted(adjustments, key=lambda item: item.occurred_at):
        if expectation_id not in event.affected_expectations:
            continue
        if not event.basis or not event.reason or not event.communicated or not event.approved_by:
            reasons.append(f"{event.kind.value} at {event.occurred_at.isoformat()} is recorded but not effective: approval, basis, reason and notice are required.")
            continue
        if event.kind == AdjustmentKind.EXTENSION:
            if event.revised_ends_at is None or (end is not None and event.revised_ends_at <= end):
                reasons.append("Extension lacks a later, explicit revised end; original timing remains unchanged.")
                continue
            if end is not None and event.occurred_at >= end:
                reasons.append("A retrospective extension cannot revive an elapsed period without a separately authorized reopening.")
                continue
            end = event.revised_ends_at
            accepted_any = True
            clock_changed = True
            reasons.append("Approved, communicated extension applied to the named expectation only.")
        elif event.kind == AdjustmentKind.INTERRUPTION:
            accepted_any = True
            if event.pause_clock:
                requires_quantification = True
                reasons.append("A pause is authorized for the named expectation, but the adjusted end remains unknown until the paused duration is quantified and recorded.")
            else:
                reasons.append("Interruption recorded; no automatic pause or deadline reset.")
        elif event.kind == AdjustmentKind.RESUMPTION:
            accepted_any = True
            reasons.append("Resumption recorded; prior elapsed time is preserved and no fresh full period is presumed.")
        elif event.kind == AdjustmentKind.SCOPE_CHANGE:
            accepted_any = True
            reasons.append("Scope change recorded; only expectations explicitly listed in the change are affected.")
        elif event.kind == AdjustmentKind.EARLY_CLOSURE:
            if end is not None and event.occurred_at >= end:
                reasons.append("Early-closure event does not precede the current end.")
                continue
            end = event.occurred_at
            accepted_any = True
            clock_changed = True
            reasons.append("Approved early closure applied as the effective end.")
    if not reasons:
        reasons.append("No applicable, effective adjustments were supplied.")
    return AdjustmentEvaluation(accepted_any, clock_changed, end, requires_quantification, tuple(reasons))


@dataclass(frozen=True)
class RuleCandidate:
    period_id: str
    expectation_id: str
    phase: str
    basis: str
    authoritative: bool
    communicated: bool
    precedence: int = 0
    specificity: int = 0


@dataclass(frozen=True)
class RuleResolution:
    state: ResolutionState
    selected: Optional[RuleCandidate]
    considered: tuple[str, ...]
    reason: str


def resolve_overlapping_rules(candidates: Sequence[RuleCandidate],
                              expectation_id: str) -> RuleResolution:
    """Resolve overlaps only with declared authority and precedence, never recency alone."""
    applicable = [
        c for c in candidates
        if c.expectation_id == expectation_id and c.authoritative
        and c.communicated and c.basis
    ]
    if not applicable:
        return RuleResolution(ResolutionState.UNKNOWN, None, (),
                              "No authoritative, communicated, expectation-specific rule applies.")
    top_rank = max((c.precedence, c.specificity) for c in applicable)
    top = [c for c in applicable if (c.precedence, c.specificity) == top_rank]
    phases = {c.phase for c in top}
    ids = tuple(c.period_id for c in top)
    if len(phases) > 1:
        return RuleResolution(ResolutionState.CONFLICTED, None, ids,
                              "Equally ranked applicable rules prescribe different phases; explicit resolution is required.")
    selected = sorted(top, key=lambda c: c.period_id)[0]
    return RuleResolution(ResolutionState.SELECTED, selected, ids,
                          "Highest declared authority-precedence and specificity determine the phase.")

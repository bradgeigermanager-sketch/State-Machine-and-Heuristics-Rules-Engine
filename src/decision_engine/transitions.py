"""Declarative lifecycle transition registry."""
from dataclasses import dataclass
from .models import CaseState, DecisionOutcome, EventType


@dataclass(frozen=True, slots=True)
class TransitionRule:
    rule_id: str
    source: CaseState
    event: EventType
    destination: CaseState | None
    outcome: DecisionOutcome = DecisionOutcome.PENDING
    required_roles: frozenset[str] = frozenset()


TRANSITIONS: tuple[TransitionRule, ...] = (
    TransitionRule("SM-CREATED-INTAKE-001", CaseState.CREATED, EventType.START_INTAKE, CaseState.INTAKE),
    TransitionRule("SM-INTAKE-ANALYSIS-001", CaseState.INTAKE, EventType.SUBMIT_INTAKE, CaseState.ANALYSIS),
    TransitionRule("SM-ANALYSIS-REVIEW-001", CaseState.ANALYSIS, EventType.REQUEST_REVIEW, CaseState.REVIEW),
    TransitionRule("SM-REVIEW-APPROVE-001", CaseState.REVIEW, EventType.APPROVE, CaseState.COMPLETED, DecisionOutcome.APPROVED, frozenset({"reviewer"})),
    TransitionRule("SM-REVIEW-REJECT-001", CaseState.REVIEW, EventType.REJECT, CaseState.COMPLETED, DecisionOutcome.REJECTED, frozenset({"reviewer"})),
    TransitionRule("SM-INTAKE-BLOCK-001", CaseState.INTAKE, EventType.BLOCK, CaseState.BLOCKED),
    TransitionRule("SM-ANALYSIS-BLOCK-001", CaseState.ANALYSIS, EventType.BLOCK, CaseState.BLOCKED),
    TransitionRule("SM-REVIEW-BLOCK-001", CaseState.REVIEW, EventType.BLOCK, CaseState.BLOCKED),
    TransitionRule("SM-BLOCKED-RESUME-001", CaseState.BLOCKED, EventType.RESUME, None),
    TransitionRule("SM-COMPLETED-ARCHIVE-001", CaseState.COMPLETED, EventType.ARCHIVE, CaseState.ARCHIVED),
)


def validate_registry() -> None:
    pairs = [(rule.source, rule.event) for rule in TRANSITIONS]
    if len(pairs) != len(set(pairs)):
        raise ValueError("Transition registry contains duplicate source/event pairs.")
    rule_ids = [rule.rule_id for rule in TRANSITIONS]
    if len(rule_ids) != len(set(rule_ids)):
        raise ValueError("Transition registry contains duplicate rule identifiers.")
    if any(rule.event == EventType.RESUME and rule.destination is not None for rule in TRANSITIONS):
        raise ValueError("RESUME must use a dynamic destination from blocked_from_state.")
    if any(rule.event in (EventType.CASE_CREATED, EventType.CORRECT) for rule in TRANSITIONS):
        raise ValueError("Creation and correction are handled outside ordinary transitions.")


validate_registry()

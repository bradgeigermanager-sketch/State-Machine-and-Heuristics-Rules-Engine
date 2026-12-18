"""Typed domain contracts for the decision workflow state machine."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping
from uuid import UUID, uuid4


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _freeze(value: Any) -> Any:
    """Recursively freeze event payload containers to protect stored history."""
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, set):
        return frozenset(_freeze(item) for item in value)
    return deepcopy(value)


class CaseState(StrEnum):
    CREATED = "CREATED"
    INTAKE = "INTAKE"
    ANALYSIS = "ANALYSIS"
    REVIEW = "REVIEW"
    COMPLETED = "COMPLETED"
    BLOCKED = "BLOCKED"
    ARCHIVED = "ARCHIVED"


class DecisionOutcome(StrEnum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"
    NO_DECISION = "NO_DECISION"


class EventType(StrEnum):
    CASE_CREATED = "CASE_CREATED"
    START_INTAKE = "START_INTAKE"
    SUBMIT_INTAKE = "SUBMIT_INTAKE"
    REQUEST_REVIEW = "REQUEST_REVIEW"
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    BLOCK = "BLOCK"
    RESUME = "RESUME"
    ARCHIVE = "ARCHIVE"
    CORRECT = "CORRECT"


@dataclass(frozen=True, slots=True)
class Case:
    case_id: UUID
    state: CaseState = CaseState.CREATED
    decision_outcome: DecisionOutcome = DecisionOutcome.PENDING
    version: int = 0
    created_at: datetime = field(default_factory=utc_now)
    blocked_from_state: CaseState | None = None

    def __post_init__(self) -> None:
        if self.version < 0:
            raise ValueError("Case version cannot be negative.")
        if self.created_at.tzinfo is None or self.created_at.utcoffset() is None:
            raise ValueError("created_at must include a timezone.")
        if self.state == CaseState.BLOCKED and self.blocked_from_state is None:
            raise ValueError("A blocked case must retain its prior state.")
        if self.state != CaseState.BLOCKED and self.blocked_from_state is not None:
            raise ValueError("blocked_from_state is only valid while BLOCKED.")
        if self.state not in (CaseState.COMPLETED, CaseState.ARCHIVED):
            if self.decision_outcome != DecisionOutcome.PENDING:
                raise ValueError("A non-completed case cannot have a final decision outcome.")


@dataclass(frozen=True, slots=True)
class CaseEvent:
    case_id: UUID
    event_type: EventType
    actor_id: str
    expected_version: int
    event_id: UUID = field(default_factory=uuid4)
    sequence_number: int = 0
    occurred_at: datetime = field(default_factory=utc_now)
    recorded_at: datetime | None = None
    reason: str | None = None
    payload: Mapping[str, Any] = field(default_factory=dict)
    policy_version: str = "1.0.0"
    rule_ids: tuple[str, ...] = ()
    input_version_ids: tuple[str, ...] = ()
    correlation_id: str | None = None
    idempotency_key: str | None = None
    correction_of: UUID | None = None

    def __post_init__(self) -> None:
        if not self.actor_id.strip():
            raise ValueError("actor_id must be non-empty.")
        object.__setattr__(self, "payload", _freeze(self.payload))
        if self.expected_version < 0:
            raise ValueError("expected_version cannot be negative.")
        if self.sequence_number < 0:
            raise ValueError("sequence_number cannot be negative.")
        if self.occurred_at.tzinfo is None or self.occurred_at.utcoffset() is None:
            raise ValueError("occurred_at must include a timezone.")
        if self.recorded_at is not None and (
            self.recorded_at.tzinfo is None or self.recorded_at.utcoffset() is None
        ):
            raise ValueError("recorded_at must include a timezone.")
        if self.event_type == EventType.CORRECT and self.correction_of is None:
            raise ValueError("CORRECT events must identify correction_of.")
        if self.event_type != EventType.CORRECT and self.correction_of is not None:
            raise ValueError("correction_of is only valid for CORRECT events.")


@dataclass(frozen=True, slots=True)
class TransitionContext:
    actor_roles: frozenset[str] = frozenset()
    required_checks_complete: bool = False
    reviewer_ids: tuple[str, ...] = ()
    blocking_condition_resolved: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "actor_roles", frozenset(self.actor_roles))
        object.__setattr__(self, "reviewer_ids", tuple(self.reviewer_ids))


@dataclass(frozen=True, slots=True)
class TransitionResult:
    case: Case
    accepted: bool
    reason: str
    event: CaseEvent

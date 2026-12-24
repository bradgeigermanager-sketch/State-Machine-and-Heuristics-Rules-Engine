"""Small immutable input/output models used by the reference runtime."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping


@dataclass(frozen=True)
class Event:
    event_id: str
    event_type: str
    payload: Mapping[str, Any] = field(default_factory=dict)
    schema_version: str = "1.0.0"
    occurred_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    producer: str = "runtime-test"
    correlation_id: str | None = None
    causation_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class GuardResult:
    value: bool | None
    reason: str | None = None

    @classmethod
    def unknown(cls, reason: str = "insufficient information") -> "GuardResult":
        return cls(None, reason)


@dataclass
class DispatchResult:
    outcome: str
    instance_id: str
    event_id: str
    source_configuration: list[str]
    target_configuration: list[str] | None = None
    candidate_transition_ids: list[str] = field(default_factory=list)
    selected_transition_ids: list[str] = field(default_factory=list)
    completion_transition_ids: list[str] = field(default_factory=list)
    microstep_count: int = 0
    guard_results: list[dict[str, Any]] = field(default_factory=list)
    action_results: list[dict[str, Any]] = field(default_factory=list)
    invariant_results: list[dict[str, Any]] = field(default_factory=list)
    branches: list[dict[str, Any]] = field(default_factory=list)
    failure_category: str | None = None
    detail: str | None = None
    context_version_before: int = 0
    context_version_after: int = 0
    recorded_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

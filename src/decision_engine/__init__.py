"""Executable state-machine foundation."""
from .engine import apply_event
from .event_store import InMemoryEventStore
from .models import Case, CaseEvent, CaseState, DecisionOutcome, EventType, TransitionContext, TransitionResult

__all__ = [
    "apply_event", "InMemoryEventStore", "Case", "CaseEvent", "CaseState",
    "DecisionOutcome", "EventType", "TransitionContext", "TransitionResult",
]

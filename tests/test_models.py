from uuid import uuid4
import pytest
from decision_engine.models import Case, CaseEvent, CaseState, EventType


def test_blocked_case_requires_prior_state():
    with pytest.raises(ValueError):
        Case(case_id=uuid4(), state=CaseState.BLOCKED)


def test_event_requires_timezone_aware_timestamp():
    from datetime import datetime
    with pytest.raises(ValueError):
        CaseEvent(case_id=uuid4(), event_type=EventType.START_INTAKE,
                  actor_id="actor", expected_version=0,
                  occurred_at=datetime(2026, 1, 1))


def test_event_payload_is_deeply_immutable():
    event = CaseEvent(case_id=uuid4(), event_type=EventType.START_INTAKE,
                      actor_id="actor", expected_version=0,
                      payload={"nested": {"items": ["a", "b"]}})
    with pytest.raises(TypeError):
        event.payload["new"] = "value"
    with pytest.raises(TypeError):
        event.payload["nested"]["new"] = "value"
    with pytest.raises(AttributeError):
        event.payload["nested"]["items"].append("c")

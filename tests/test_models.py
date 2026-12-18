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

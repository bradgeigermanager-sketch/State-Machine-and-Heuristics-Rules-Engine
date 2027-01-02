"""Thread-safe in-memory append-only event store for the MVP.

This adapter is intentionally non-durable. Production persistence must provide
transactional append + aggregate-version compare-and-swap semantics.
"""
from __future__ import annotations

from dataclasses import replace
from threading import RLock
from uuid import UUID, uuid4

from .engine import apply_event
from .exceptions import CaseNotFound, IdempotencyConflict
from .models import Case, CaseEvent, CaseState, EventType, TransitionContext, TransitionResult, utc_now
from .transitions import TRANSITIONS


def _command_signature(event: CaseEvent, context: TransitionContext | None = None) -> tuple:
    """Capture command fields and trusted review context for safe idempotent retries."""
    context = context or TransitionContext()
    return (
        event.event_type,
        event.actor_id,
        dict(event.payload),
        event.expected_version,
        event.reason,
        event.correction_of,
        event.policy_version,
        event.rule_ids,
        event.input_version_ids,
        event.correlation_id,
        tuple(sorted(context.actor_roles)),
        context.required_checks_complete,
        tuple(sorted(set(context.reviewer_ids))),
        context.blocking_condition_resolved,
    )


class InMemoryEventStore:
    def __init__(self) -> None:
        self._lock = RLock()
        self._cases: dict[UUID, Case] = {}
        self._events: dict[UUID, list[CaseEvent]] = {}
        self._idempotency: dict[tuple[UUID, str], tuple[tuple, CaseEvent, Case]] = {}

    def create_case(self, actor_id: str, case_id: UUID | None = None) -> tuple[Case, CaseEvent]:
        with self._lock:
            case_id = case_id or uuid4()
            if case_id in self._cases:
                raise ValueError(f"Case already exists: {case_id}")
            creation_time = utc_now()
            initial = Case(case_id=case_id, state=CaseState.CREATED, version=0, created_at=creation_time)
            event = CaseEvent(
                case_id=case_id,
                event_type=EventType.CASE_CREATED,
                actor_id=actor_id,
                expected_version=0,
                sequence_number=1,
                occurred_at=creation_time,
                recorded_at=creation_time,
                idempotency_key=f"create:{case_id}",
            )
            created = replace(initial, version=1)
            self._cases[case_id] = created
            self._events[case_id] = [event]
            signature = _command_signature(event)
            self._idempotency[(case_id, event.idempotency_key)] = (signature, event, created)
            return created, event

    def append(self, event: CaseEvent, context: TransitionContext | None = None) -> TransitionResult:
        with self._lock:
            case = self._cases.get(event.case_id)
            if case is None:
                raise CaseNotFound(str(event.case_id))

            command_signature = _command_signature(event, context)
            if event.idempotency_key:
                prior = self._idempotency.get((event.case_id, event.idempotency_key))
                if prior is not None:
                    prior_signature, prior_event, prior_case = prior
                    if prior_signature != command_signature:
                        raise IdempotencyConflict("Idempotency key was reused for a different command.")
                    return TransitionResult(prior_case, True, "Duplicate command safely replayed; no new event appended.", prior_event)

            if any(existing.event_id == event.event_id for existing in self._events[event.case_id]):
                raise IdempotencyConflict("event_id has already been appended to this case.")

            if event.event_type == EventType.CORRECT and not any(
                existing.event_id == event.correction_of for existing in self._events[event.case_id]
            ):
                raise IdempotencyConflict("Correction target must be an existing event in this case.")

            result = apply_event(case, event, context)
            persisted_payload = dict(event.payload)
            if event.event_type in (EventType.APPROVE, EventType.REJECT):
                trusted_context = context or TransitionContext()
                persisted_payload.update({
                    "reviewer_ids": sorted(set(trusted_context.reviewer_ids)),
                    "required_checks_complete": trusted_context.required_checks_complete,
                    "authorized_roles": sorted(trusted_context.actor_roles),
                })
            matching_rules = [
                rule for rule in TRANSITIONS
                if rule.source == case.state and rule.event == event.event_type
            ]
            rule_ids = event.rule_ids or tuple(rule.rule_id for rule in matching_rules)
            persisted_event = replace(
                event,
                sequence_number=len(self._events[event.case_id]) + 1,
                recorded_at=utc_now(),
                payload=persisted_payload,
                rule_ids=rule_ids,
            )
            self._events[event.case_id].append(persisted_event)
            self._cases[event.case_id] = result.case
            if persisted_event.idempotency_key:
                self._idempotency[(event.case_id, persisted_event.idempotency_key)] = (
                    command_signature, persisted_event, result.case
                )
            return TransitionResult(result.case, True, result.reason, persisted_event)

    def get_case(self, case_id: UUID) -> Case:
        with self._lock:
            try:
                return self._cases[case_id]
            except KeyError as exc:
                raise CaseNotFound(str(case_id)) from exc

    def get_events(self, case_id: UUID) -> tuple[CaseEvent, ...]:
        with self._lock:
            if case_id not in self._events:
                raise CaseNotFound(str(case_id))
            return tuple(self._events[case_id])

    def replay(self, case_id: UUID) -> Case:
        """Rebuild aggregate state from its immutable event sequence."""
        with self._lock:
            events = tuple(self._events.get(case_id, ()))
        if not events or events[0].event_type != EventType.CASE_CREATED:
            raise CaseNotFound(str(case_id))
        state = Case(case_id=case_id, state=CaseState.CREATED, version=1, created_at=events[0].occurred_at)
        for stored in events[1:]:
            if stored.event_type in (EventType.APPROVE, EventType.REJECT):
                context = TransitionContext(
                    actor_roles=frozenset(stored.payload.get("authorized_roles", ())),
                    required_checks_complete=bool(stored.payload.get("required_checks_complete", False)),
                    reviewer_ids=tuple(stored.payload.get("reviewer_ids", ())),
                )
            elif stored.event_type == EventType.RESUME:
                context = TransitionContext(blocking_condition_resolved=True)
            else:
                context = TransitionContext()
            state = apply_event(state, stored, context).case
        return state

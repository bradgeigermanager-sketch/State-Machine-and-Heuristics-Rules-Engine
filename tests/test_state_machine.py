from uuid import uuid4

import pytest

from decision_engine import (
    CaseEvent, CaseState, DecisionOutcome, EventType, InMemoryEventStore,
    TransitionContext,
)
from decision_engine.exceptions import GuardRejected, IdempotencyConflict, InvalidTransition, StaleVersion
from decision_engine.models import Case, utc_now


def command(case, event_type, *, actor="system", payload=None, key=None, reason=None, correction_of=None):
    return CaseEvent(
        case_id=case.case_id,
        event_type=event_type,
        actor_id=actor,
        expected_version=case.version,
        payload=payload or {},
        idempotency_key=key,
        reason=reason,
        correction_of=correction_of,
        occurred_at=utc_now(),
    )


def progress_to_review(store):
    case, _ = store.create_case("intake-bot")
    for event_type in (EventType.START_INTAKE, EventType.SUBMIT_INTAKE, EventType.REQUEST_REVIEW):
        result = store.append(command(case, event_type))
        case = result.case
    return case


def test_valid_lifecycle_and_approved_outcome():
    store = InMemoryEventStore()
    case = progress_to_review(store)
    event = command(case, EventType.APPROVE, actor="reviewer-a")
    result = store.append(event, TransitionContext(
        actor_roles=frozenset({"reviewer"}), required_checks_complete=True,
        reviewer_ids=("reviewer-a", "reviewer-b"),
    ))
    assert result.case.state == CaseState.COMPLETED
    assert result.case.decision_outcome == DecisionOutcome.APPROVED
    assert "SM-REVIEW-APPROVE-001" in result.event.rule_ids


def test_reject_is_distinct_from_approval():
    store = InMemoryEventStore()
    case = progress_to_review(store)
    result = store.append(
        command(case, EventType.REJECT, actor="reviewer-a"),
        TransitionContext(actor_roles=frozenset({"reviewer"}), required_checks_complete=True,
                          reviewer_ids=("reviewer-a", "reviewer-b")),
    )
    assert result.case.state == CaseState.COMPLETED
    assert result.case.decision_outcome == DecisionOutcome.REJECTED


def test_illegal_transition_does_not_mutate_case():
    case = Case(case_id=uuid4())
    event = command(case, EventType.REQUEST_REVIEW)
    from decision_engine import apply_event
    with pytest.raises(InvalidTransition):
        apply_event(case, event)
    assert case.state == CaseState.CREATED
    assert case.version == 0


def test_approval_requires_reviewer_role_and_two_reviewers():
    store = InMemoryEventStore()
    case = progress_to_review(store)
    with pytest.raises(GuardRejected):
        store.append(command(case, EventType.APPROVE), TransitionContext())
    with pytest.raises(GuardRejected):
        store.append(command(case, EventType.APPROVE), TransitionContext(
            actor_roles=frozenset({"reviewer"}), required_checks_complete=True,
            reviewer_ids=("reviewer-a",),
        ))


def test_stale_version_is_rejected():
    store = InMemoryEventStore()
    case, _ = store.create_case("user")
    store.append(command(case, EventType.START_INTAKE))
    with pytest.raises(StaleVersion):
        store.append(command(case, EventType.START_INTAKE))


def test_block_and_resume_restore_prior_state():
    store = InMemoryEventStore()
    case, _ = store.create_case("user")
    case = store.append(command(case, EventType.START_INTAKE)).case
    case = store.append(command(case, EventType.BLOCK, reason="missing evidence")).case
    assert case.state == CaseState.BLOCKED
    assert case.blocked_from_state == CaseState.INTAKE
    with pytest.raises(GuardRejected):
        store.append(command(case, EventType.RESUME))
    case = store.append(command(case, EventType.RESUME),
                        TransitionContext(blocking_condition_resolved=True)).case
    assert case.state == CaseState.INTAKE
    assert case.blocked_from_state is None


def test_correction_appends_and_preserves_lifecycle():
    store = InMemoryEventStore()
    case, _ = store.create_case("user")
    original = store.append(command(case, EventType.START_INTAKE, key="start-1"))
    corrected = store.append(command(
        original.case, EventType.CORRECT, reason="Corrected source reference",
        payload={"corrected_source_id": "source-v2"}, correction_of=original.event.event_id,
    ))
    assert corrected.case.state == CaseState.INTAKE
    assert corrected.case.version == original.case.version + 1
    events = store.get_events(case.case_id)
    assert len(events) == 3
    assert events[1].event_id == original.event.event_id
    assert events[2].correction_of == original.event.event_id


def test_idempotent_retry_does_not_append_duplicate():
    store = InMemoryEventStore()
    case, _ = store.create_case("user")
    event = command(case, EventType.START_INTAKE, key="request-123")
    first = store.append(event)
    second = store.append(event)
    assert first.case == second.case
    assert len(store.get_events(case.case_id)) == 2


def test_reusing_idempotency_key_for_different_command_fails():
    store = InMemoryEventStore()
    case, _ = store.create_case("user")
    store.append(command(case, EventType.START_INTAKE, key="same-key"))
    changed = CaseEvent(case_id=case.case_id, event_type=EventType.START_INTAKE,
                        actor_id="other", expected_version=case.version,
                        idempotency_key="same-key")
    with pytest.raises(IdempotencyConflict):
        store.append(changed)


def test_archive_and_replay_preserve_aggregate():
    store = InMemoryEventStore()
    case = progress_to_review(store)
    case = store.append(command(case, EventType.REJECT, actor="reviewer-a"),
                        TransitionContext(actor_roles=frozenset({"reviewer"}), required_checks_complete=True,
                                          reviewer_ids=("reviewer-a", "reviewer-b"))).case
    case = store.append(command(case, EventType.ARCHIVE)).case
    assert case.state == CaseState.ARCHIVED
    assert store.replay(case.case_id) == case


def test_approval_idempotency_uses_original_command_not_enriched_audit_payload():
    store = InMemoryEventStore()
    case = progress_to_review(store)
    event = command(case, EventType.APPROVE, actor="reviewer-a", key="approve-1")
    context = TransitionContext(actor_roles=frozenset({"reviewer"}), required_checks_complete=True,
                                reviewer_ids=("reviewer-a", "reviewer-b"))
    first = store.append(event, context)
    second = store.append(event, context)
    assert first.case == second.case
    assert len(store.get_events(case.case_id)) == 5
    assert second.event.payload["reviewer_ids"] == ("reviewer-a", "reviewer-b")


def test_correction_must_reference_an_existing_event_in_same_case():
    store = InMemoryEventStore()
    case, _ = store.create_case("user")
    invalid = command(case, EventType.CORRECT, correction_of=uuid4())
    with pytest.raises(IdempotencyConflict):
        store.append(invalid)


def test_resume_restores_analysis_state_not_a_hardcoded_intake_state():
    store = InMemoryEventStore()
    case, _ = store.create_case("user")
    case = store.append(command(case, EventType.START_INTAKE)).case
    case = store.append(command(case, EventType.SUBMIT_INTAKE)).case
    case = store.append(command(case, EventType.BLOCK, reason="review source gap")).case
    case = store.append(command(case, EventType.RESUME),
                        TransitionContext(blocking_condition_resolved=True)).case
    assert case.state == CaseState.ANALYSIS



def test_idempotency_key_reuse_with_different_correction_target_fails():
    store = InMemoryEventStore()
    case, _ = store.create_case("user")
    first_event = store.append(command(case, EventType.START_INTAKE)).event
    current = store.get_case(case.case_id)
    second_event = store.append(command(current, EventType.SUBMIT_INTAKE)).event
    current = store.get_case(case.case_id)

    correction = command(current, EventType.CORRECT, actor="reviewer",
                         payload={"note": "correction"}, key="correction-key",
                         reason="Corrected reference", correction_of=first_event.event_id)
    store.append(correction)
    altered = CaseEvent(
        case_id=case.case_id,
        event_type=EventType.CORRECT,
        actor_id="reviewer",
        expected_version=correction.expected_version,
        payload={"note": "correction"},
        idempotency_key="correction-key",
        reason="Corrected reference",
        correction_of=second_event.event_id,
    )
    with pytest.raises(IdempotencyConflict):
        store.append(altered)


def test_idempotency_key_reuse_with_different_reason_fails():
    store = InMemoryEventStore()
    case, _ = store.create_case("user")
    original = command(case, EventType.START_INTAKE, key="start-key", reason="initial request")
    store.append(original)
    altered = CaseEvent(
        case_id=case.case_id,
        event_type=EventType.START_INTAKE,
        actor_id=original.actor_id,
        expected_version=original.expected_version,
        payload=dict(original.payload),
        idempotency_key=original.idempotency_key,
        reason="different justification",
    )
    with pytest.raises(IdempotencyConflict):
        store.append(altered)



def test_approval_idempotency_rejects_changed_trusted_review_context():
    store = InMemoryEventStore()
    case = progress_to_review(store)
    event = command(case, EventType.APPROVE, actor="reviewer-a", key="approval-context")
    original_context = TransitionContext(
        actor_roles=frozenset({"reviewer"}),
        required_checks_complete=True,
        reviewer_ids=("reviewer-a", "reviewer-b"),
    )
    store.append(event, original_context)
    changed_context = TransitionContext(
        actor_roles=frozenset({"reviewer"}),
        required_checks_complete=True,
        reviewer_ids=("reviewer-a", "reviewer-c"),
    )
    with pytest.raises(IdempotencyConflict):
        store.append(event, changed_context)

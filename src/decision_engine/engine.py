"""Pure transition evaluator. Persistence and authentication belong in adapters."""
from dataclasses import replace
from .exceptions import GuardRejected, InvalidTransition, StaleVersion
from .models import Case, CaseEvent, CaseState, EventType, TransitionContext, TransitionResult
from .transitions import TRANSITIONS


def apply_event(case: Case, event: CaseEvent, context: TransitionContext | None = None) -> TransitionResult:
    """Validate and apply one event without mutating the supplied case.

    The caller must persist the returned case and event atomically. This function
    intentionally does not authenticate identities; it checks roles supplied by
    a trusted authorization adapter.
    """
    context = context or TransitionContext()
    if event.case_id != case.case_id:
        raise InvalidTransition("Event belongs to a different case.")
    if event.expected_version != case.version:
        raise StaleVersion(f"Expected version {event.expected_version}; current version is {case.version}.")

    if event.event_type == EventType.CORRECT:
        if event.correction_of is None:
            raise GuardRejected("A correction must identify the prior event.")
        updated = replace(case, version=case.version + 1)
        return TransitionResult(updated, True, "Correction appended; lifecycle and outcome unchanged.", event)

    matches = [rule for rule in TRANSITIONS if rule.source == case.state and rule.event == event.event_type]
    if len(matches) != 1:
        raise InvalidTransition(f"Transition not permitted: {case.state.value} + {event.event_type.value}.")
    rule = matches[0]

    if not rule.required_roles.issubset(context.actor_roles):
        raise GuardRejected(f"Transition requires role(s): {', '.join(sorted(rule.required_roles))}.")

    if event.event_type in (EventType.APPROVE, EventType.REJECT):
        reviewers = {reviewer.strip() for reviewer in context.reviewer_ids if reviewer.strip()}
        if not context.required_checks_complete:
            raise GuardRejected("Required review checks are not complete.")
        if len(reviewers) < 2:
            raise GuardRejected("At least two distinct reviewers are required.")
        if event.actor_id not in reviewers:
            raise GuardRejected("The acting reviewer must be included in the review record.")

    if event.event_type == EventType.RESUME:
        if not context.blocking_condition_resolved:
            raise GuardRejected("The blocking condition must be resolved before resumption.")
        destination = case.blocked_from_state
        if destination is None:
            raise GuardRejected("Blocked case is missing its prior lifecycle state.")
    else:
        destination = rule.destination
        if destination is None:
            raise InvalidTransition("Transition rule has no static destination.")

    if event.event_type == EventType.BLOCK:
        updated = replace(case, state=destination, blocked_from_state=case.state, version=case.version + 1)
    elif event.event_type == EventType.RESUME:
        updated = replace(case, state=destination, blocked_from_state=None, version=case.version + 1)
    else:
        updated = replace(case, state=destination, decision_outcome=rule.outcome, version=case.version + 1)

    return TransitionResult(updated, True, f"Transition accepted by {rule.rule_id}.", event)

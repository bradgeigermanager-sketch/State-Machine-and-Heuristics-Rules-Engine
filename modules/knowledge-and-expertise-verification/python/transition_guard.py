"""Fail-closed transition guards and append-only transition lifecycle ledger.

Evaluation is advisory authorization gating only. It never mutates application
state, executes side effects, or substitutes for an operation-time permission
check by the system that owns the protected resource.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional, Tuple

from decision_validity import DecisionState, DecisionEvaluation, TruthState


class GuardState(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class TransitionState(str, Enum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    DEFER = "DEFER"
    CONFLICT = "CONFLICT"
    STALE = "STALE"


class LifecycleState(str, Enum):
    PROPOSED = "PROPOSED"
    EVALUATED = "EVALUATED"
    AUTHORIZED = "AUTHORIZED"
    COMMITTED = "COMMITTED"
    VERIFIED = "VERIFIED"
    FAILED = "FAILED"
    COMPENSATING = "COMPENSATING"
    COMPENSATED = "COMPENSATED"
    RECOVERY_REQUIRED = "RECOVERY_REQUIRED"
    ABORTED = "ABORTED"


@dataclass(frozen=True)
class GuardRequirement:
    guard_id: str
    description: str
    mandatory: bool = True


@dataclass(frozen=True)
class GuardObservation:
    guard_id: str
    state: GuardState
    evidence_id: str = ""
    provenance: str = ""
    limitation: str = ""


@dataclass(frozen=True)
class AuthorizationContext:
    actor_id: str
    actions: Tuple[str, ...]
    resources: Tuple[str, ...]
    purpose: str
    starts_at: str
    expires_at: str
    revoked_at: Optional[str] = None
    evidence_state: TruthState = TruthState.UNKNOWN


@dataclass(frozen=True)
class TransitionPolicy:
    transition_id: str
    from_state: str
    to_state: str
    required_guards: Tuple[GuardRequirement, ...]
    minimum_approvals: int = 1
    require_independent_approval: bool = False
    require_decision_record: bool = True
    reversible: bool = True
    compensation_transition_id: Optional[str] = None
    recovery_plan_id: Optional[str] = None
    not_before: Optional[str] = None
    deadline: Optional[str] = None


@dataclass(frozen=True)
class TransitionRequest:
    request_id: str
    entity_id: str
    action: str
    resource: str
    purpose: str
    actor_id: str
    from_state: str
    to_state: str
    expected_revision: int
    actual_revision: int
    requested_at: str
    authorization: AuthorizationContext
    approval_count: int
    independent_approval: bool
    decision: Optional[DecisionEvaluation]
    observations: Tuple[GuardObservation, ...]
    invariant_observations: Tuple[GuardObservation, ...] = ()


@dataclass(frozen=True)
class TransitionEvaluation:
    state: TransitionState
    request_id: str
    reasons: Tuple[str, ...]
    missing_guards: Tuple[str, ...]
    failed_guards: Tuple[str, ...]
    compensation_mode: str
    evaluated_at: str
    state_change_performed: bool = False


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamps must include an explicit timezone")
    return parsed


def _decision_gate(decision: Optional[DecisionEvaluation]) -> Tuple[GuardState, str]:
    if decision is None:
        return GuardState.UNKNOWN, "decision record is missing"
    if decision.state == DecisionState.VALID_FOR_RELIANCE:
        return GuardState.PASS, ""
    if decision.state in (DecisionState.INVALID, DecisionState.EXPIRED):
        return GuardState.FAIL, "decision record is invalid or expired"
    if decision.state == DecisionState.CONFLICTED:
        return GuardState.CONFLICTED, "decision record contains unresolved conflict"
    return GuardState.UNKNOWN, "decision record is incomplete or requires review"


def evaluate_transition(policy: TransitionPolicy, request: TransitionRequest,
                        evaluated_at: str) -> TransitionEvaluation:
    """Evaluate guards without performing the requested state transition."""
    reasons = []
    missing = []
    failed = []
    try:
        now = _parse_time(evaluated_at)
        requested = _parse_time(request.requested_at)
        auth_start = _parse_time(request.authorization.starts_at)
        auth_end = _parse_time(request.authorization.expires_at)
        if request.authorization.revoked_at:
            revoked = _parse_time(request.authorization.revoked_at)
        else:
            revoked = None
        before = _parse_time(policy.not_before) if policy.not_before else None
        deadline = _parse_time(policy.deadline) if policy.deadline else None
    except (ValueError, TypeError) as exc:
        return TransitionEvaluation(TransitionState.DEFER, request.request_id,
            ("invalid or timezone-naive timestamp: " + str(exc),), (), (),
            "COMPENSATE" if policy.reversible else "RECOVERY", evaluated_at)

    if requested > now:
        missing.append("request timestamp is in the future")
    if policy.minimum_approvals < 1:
        failed.append("policy must require at least one approval")
    if request.expected_revision != request.actual_revision:
        return TransitionEvaluation(TransitionState.STALE, request.request_id,
            ("optimistic concurrency check failed; refresh state and reevaluate",),
            (), (), "COMPENSATE" if policy.reversible else "RECOVERY", evaluated_at)
    if request.from_state != policy.from_state or request.to_state != policy.to_state:
        failed.append("transition does not match the registered from/to state pair")
    if not all((policy.transition_id, request.request_id, request.entity_id,
                request.actor_id, request.action, request.resource, request.purpose)):
        missing.append("transition identity, actor, action, resource, or purpose")
    if request.actor_id != request.authorization.actor_id:
        failed.append("authorization subject does not match acting subject")
    if request.action not in request.authorization.actions:
        failed.append("authorization does not include requested action")
    if request.resource not in request.authorization.resources:
        failed.append("authorization does not include requested resource")
    if request.purpose != request.authorization.purpose:
        failed.append("authorization purpose does not match request")
    if request.authorization.evidence_state == TruthState.CONFLICTED:
        reasons.append("authorization evidence is conflicted")
    elif request.authorization.evidence_state == TruthState.REFUTED:
        failed.append("authorization grant is refuted")
    elif request.authorization.evidence_state != TruthState.SUPPORTED:
        missing.append("supported authorization evidence")
    if now < auth_start or now >= auth_end:
        failed.append("authorization is outside its effective interval")
    if revoked is not None and now >= revoked:
        failed.append("authorization was revoked before the requested transition")
    if before is not None and now < before:
        missing.append("transition warm-up or cooling-off period has not elapsed")
    if deadline is not None and now > deadline:
        failed.append("transition deadline has elapsed")
    if request.approval_count < policy.minimum_approvals:
        missing.append("minimum approval count")
    if policy.require_independent_approval and not request.independent_approval:
        missing.append("independent approval")
    if policy.require_decision_record:
        decision_state, reason = _decision_gate(request.decision)
        if decision_state == GuardState.FAIL:
            failed.append(reason)
        elif decision_state == GuardState.CONFLICTED:
            reasons.append(reason)
        elif decision_state == GuardState.UNKNOWN:
            missing.append(reason)

    observed = {item.guard_id: item for item in request.observations}
    if len(observed) != len(request.observations):
        reasons.append("duplicate guard observations create an unresolved conflict")
    for requirement in policy.required_guards:
        if not requirement.mandatory:
            continue
        item = observed.get(requirement.guard_id)
        if item is None or item.state == GuardState.UNKNOWN:
            missing.append(requirement.guard_id)
        elif item.state == GuardState.FAIL:
            failed.append(requirement.guard_id)
        elif item.state == GuardState.CONFLICTED:
            reasons.append("conflicted guard: " + requirement.guard_id)
    for item in request.invariant_observations:
        if item.state == GuardState.FAIL:
            failed.append("invariant violated: " + item.guard_id)
        elif item.state == GuardState.UNKNOWN:
            missing.append("invariant unverified: " + item.guard_id)
        elif item.state == GuardState.CONFLICTED:
            reasons.append("invariant evidence conflicted: " + item.guard_id)

    compensation = "COMPENSATE" if policy.reversible and policy.compensation_transition_id else "RECOVERY"
    if policy.reversible and not policy.compensation_transition_id:
        missing.append("registered compensation transition for reversible operation")
    if not policy.reversible and not policy.recovery_plan_id:
        missing.append("recovery plan for irreversible operation")

    if reasons:
        state = TransitionState.CONFLICT
    elif failed:
        state = TransitionState.DENY
    elif missing:
        state = TransitionState.DEFER
    else:
        state = TransitionState.ALLOW
    return TransitionEvaluation(state, request.request_id, tuple(reasons),
        tuple(missing), tuple(failed), compensation, evaluated_at, False)


@dataclass(frozen=True)
class LifecycleEvent:
    event_id: str
    request_id: str
    from_lifecycle: LifecycleState
    to_lifecycle: LifecycleState
    occurred_at: str
    actor_id: str
    authority_basis: str
    reason: str


_ALLOWED = {
    LifecycleState.PROPOSED: {LifecycleState.EVALUATED, LifecycleState.ABORTED},
    LifecycleState.EVALUATED: {LifecycleState.AUTHORIZED, LifecycleState.ABORTED},
    LifecycleState.AUTHORIZED: {LifecycleState.COMMITTED, LifecycleState.ABORTED},
    LifecycleState.COMMITTED: {LifecycleState.VERIFIED, LifecycleState.FAILED},
    LifecycleState.FAILED: {LifecycleState.COMPENSATING, LifecycleState.RECOVERY_REQUIRED},
    LifecycleState.COMPENSATING: {LifecycleState.COMPENSATED, LifecycleState.RECOVERY_REQUIRED},
    LifecycleState.VERIFIED: set(),
    LifecycleState.COMPENSATED: set(),
    LifecycleState.RECOVERY_REQUIRED: set(),
    LifecycleState.ABORTED: set(),
}


@dataclass(frozen=True)
class TransitionHistory:
    request_id: str
    events: Tuple[LifecycleEvent, ...] = ()


def append_lifecycle_event(history: TransitionHistory, event: LifecycleEvent) -> TransitionHistory:
    """Append an allowed lifecycle edge; prior events are immutable."""
    if not event.event_id or not event.actor_id or not event.authority_basis or not event.reason:
        raise ValueError("event ID, actor, authority basis, and reason are required")
    _parse_time(event.occurred_at)
    if event.request_id != history.request_id:
        raise ValueError("event must target the exact transition request")
    if any(old.event_id == event.event_id for old in history.events):
        raise ValueError("event_id must be unique")
    current = history.events[-1].to_lifecycle if history.events else LifecycleState.PROPOSED
    if event.from_lifecycle != current:
        raise ValueError("event from_lifecycle does not match current lifecycle state")
    if event.to_lifecycle not in _ALLOWED[current]:
        raise ValueError("prohibited lifecycle transition")
    return TransitionHistory(history.request_id, history.events + (event,))

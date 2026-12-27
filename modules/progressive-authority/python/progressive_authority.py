"""Progressive authority lifecycle and fail-closed transition guards.

Standard-library-only reference implementation. This module evaluates lifecycle
transitions and produces audit events; enforcement points must still call
authorize_operation() for each protected operation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Iterable, Optional


class State(str, Enum):
    REQUESTED = "REQUESTED"
    PREPARATION = "PREPARATION"
    PROVISIONAL = "PROVISIONAL"
    READINESS_DEMONSTRATED = "READINESS_DEMONSTRATED"
    QUALIFIED = "QUALIFIED"
    AUTHORIZED = "AUTHORIZED"
    MONITORED = "MONITORED"
    RESTRICTED = "RESTRICTED"
    SUSPENDED = "SUSPENDED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
    REVOKED = "REVOKED"


class DenialCode(str, Enum):
    INVALID_TRANSITION = "INVALID_TRANSITION"
    IDENTITY_UNVERIFIED = "IDENTITY_UNVERIFIED"
    PREREQUISITES_INCOMPLETE = "PREREQUISITES_INCOMPLETE"
    WARMUP_INCOMPLETE = "WARMUP_INCOMPLETE"
    EVIDENCE_INCOMPLETE = "EVIDENCE_INCOMPLETE"
    EVIDENCE_STALE = "EVIDENCE_STALE"
    EVIDENCE_DISPUTED = "EVIDENCE_DISPUTED"
    ASSESSOR_NOT_INDEPENDENT = "ASSESSOR_NOT_INDEPENDENT"
    NOT_QUALIFIED = "NOT_QUALIFIED"
    APPROVAL_REQUIRED = "APPROVAL_REQUIRED"
    APPROVER_UNAUTHORIZED = "APPROVER_UNAUTHORIZED"
    SELF_APPROVAL_PROHIBITED = "SELF_APPROVAL_PROHIBITED"
    GRANT_SCOPE_INVALID = "GRANT_SCOPE_INVALID"
    GRANT_EXPIRED = "GRANT_EXPIRED"
    GRANT_INACTIVE = "GRANT_INACTIVE"
    PROVISIONAL_SCOPE_EXCEEDED = "PROVISIONAL_SCOPE_EXCEEDED"
    REVISION_CONFLICT = "REVISION_CONFLICT"


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    criterion: str
    subject_id: str
    source: str
    collected_at: datetime
    valid_until: Optional[datetime] = None
    verified: bool = False
    disputed: bool = False
    withdrawn: bool = False

    def is_current(self, now: datetime) -> bool:
        return (
            self.verified
            and not self.disputed
            and not self.withdrawn
            and self.collected_at <= now
            and (self.valid_until is None or now < self.valid_until)
        )


@dataclass(frozen=True)
class Grant:
    grant_id: str
    subject_id: str
    permissions: frozenset[str]
    resources: frozenset[str]
    purpose: str
    approver_id: str
    approver_authorized: bool
    effective_from: datetime
    expires_at: datetime
    policy_id: str
    revoked: bool = False

    def valid_at(self, now: datetime) -> bool:
        return (
            not self.revoked
            and self.approver_authorized
            and self.effective_from <= now < self.expires_at
            and bool(self.permissions)
            and bool(self.resources)
            and bool(self.purpose.strip())
        )


@dataclass(frozen=True)
class Policy:
    policy_id: str
    required_evidence: frozenset[str]
    minimum_warmup: timedelta = timedelta(0)
    provisional_permissions: frozenset[str] = frozenset()
    max_grant_duration: timedelta = timedelta(days=30)
    require_independent_assessor: bool = True
    prohibit_self_approval: bool = True


@dataclass
class Record:
    subject_id: str
    state: State = State.REQUESTED
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    provisional_started_at: Optional[datetime] = None
    evidence: list[Evidence] = field(default_factory=list)
    qualification_assessor_id: Optional[str] = None
    qualified: bool = False
    grants: list[Grant] = field(default_factory=list)
    revision: int = 0


@dataclass(frozen=True)
class AuditEvent:
    subject_id: str
    event: str
    from_state: State
    to_state: State
    actor_id: str
    occurred_at: datetime
    reason: str
    revision: int


@dataclass(frozen=True)
class Decision:
    allowed: bool
    code: Optional[DenialCode] = None
    detail: str = ""


class ProgressiveAuthority:
    """Policy-driven reference state machine with optimistic revision checks."""

    _NEXT = {
        State.REQUESTED: {State.PREPARATION, State.REJECTED},
        State.PREPARATION: {State.PROVISIONAL, State.REJECTED},
        State.PROVISIONAL: {State.READINESS_DEMONSTRATED, State.RESTRICTED, State.SUSPENDED, State.REJECTED},
        State.READINESS_DEMONSTRATED: {State.QUALIFIED, State.RESTRICTED, State.SUSPENDED, State.REJECTED},
        State.QUALIFIED: {State.AUTHORIZED, State.RESTRICTED, State.SUSPENDED, State.REJECTED},
        State.AUTHORIZED: {State.MONITORED, State.RESTRICTED, State.SUSPENDED, State.EXPIRED, State.REVOKED},
        State.MONITORED: {State.RESTRICTED, State.SUSPENDED, State.EXPIRED, State.REVOKED},
        State.RESTRICTED: {State.PREPARATION, State.PROVISIONAL, State.SUSPENDED, State.REVOKED},
        State.SUSPENDED: {State.PREPARATION, State.RESTRICTED, State.REVOKED},
        State.REJECTED: set(),
        State.EXPIRED: {State.PREPARATION, State.REVOKED},
        State.REVOKED: set(),
    }

    def __init__(self, policy: Policy):
        self.policy = policy
        self.audit: list[AuditEvent] = []

    def _deny(self, code: DenialCode, detail: str) -> Decision:
        return Decision(False, code, detail)

    def _evidence_status(self, record: Record, now: datetime) -> Decision:
        current = [e for e in record.evidence if e.subject_id == record.subject_id]
        if any(e.disputed for e in current):
            return self._deny(DenialCode.EVIDENCE_DISPUTED, "Disputed evidence requires adjudication.")
        usable = {e.criterion for e in current if e.is_current(now)}
        missing = self.policy.required_evidence - usable
        if missing:
            stale = {e.criterion for e in current if e.criterion in missing}
            code = DenialCode.EVIDENCE_STALE if stale else DenialCode.EVIDENCE_INCOMPLETE
            return self._deny(code, "Missing or unusable criteria: " + ", ".join(sorted(missing)))
        return Decision(True)

    def transition(
        self, record: Record, target: State, *, actor_id: str, reason: str,
        now: Optional[datetime] = None, expected_revision: Optional[int] = None,
        identity_verified: bool = False, prerequisites_satisfied: bool = False,
        assessor_id: Optional[str] = None, grant: Optional[Grant] = None,
    ) -> Decision:
        now = now or datetime.now(timezone.utc)
        if expected_revision is not None and expected_revision != record.revision:
            return self._deny(DenialCode.REVISION_CONFLICT, "Record changed since it was read.")
        if target not in self._NEXT.get(record.state, set()):
            return self._deny(DenialCode.INVALID_TRANSITION, f"{record.state.value} -> {target.value} is not allowed.")

        if record.state == State.REQUESTED and target == State.PREPARATION:
            if not identity_verified:
                return self._deny(DenialCode.IDENTITY_UNVERIFIED, "Identity verification is required.")
        elif record.state == State.PREPARATION and target == State.PROVISIONAL:
            if not prerequisites_satisfied:
                return self._deny(DenialCode.PREREQUISITES_INCOMPLETE, "Preparation prerequisites are incomplete.")
        elif record.state == State.PROVISIONAL and target == State.READINESS_DEMONSTRATED:
            if record.provisional_started_at is None or now - record.provisional_started_at < self.policy.minimum_warmup:
                return self._deny(DenialCode.WARMUP_INCOMPLETE, "Minimum observation interval has not elapsed.")
            evidence = self._evidence_status(record, now)
            if not evidence.allowed:
                return evidence
        elif record.state == State.READINESS_DEMONSTRATED and target == State.QUALIFIED:
            evidence = self._evidence_status(record, now)
            if not evidence.allowed:
                return evidence
            if self.policy.require_independent_assessor and (not assessor_id or assessor_id == record.subject_id):
                return self._deny(DenialCode.ASSESSOR_NOT_INDEPENDENT, "An independent assessor is required.")
            record.qualification_assessor_id = assessor_id
            record.qualified = True
        elif record.state == State.QUALIFIED and target == State.AUTHORIZED:
            if not record.qualified:
                return self._deny(DenialCode.NOT_QUALIFIED, "Qualification record is absent.")
            if grant is None:
                return self._deny(DenialCode.APPROVAL_REQUIRED, "An explicit authorization grant is required.")
            if not grant.approver_authorized:
                return self._deny(DenialCode.APPROVER_UNAUTHORIZED, "Approver lacks grant authority.")
            if self.policy.prohibit_self_approval and grant.approver_id == record.subject_id:
                return self._deny(DenialCode.SELF_APPROVAL_PROHIBITED, "Subject cannot approve their own grant.")
            if (
                grant.subject_id != record.subject_id or not grant.permissions
                or not grant.resources or not grant.purpose.strip()
                or grant.expires_at <= grant.effective_from
                or grant.expires_at - grant.effective_from > self.policy.max_grant_duration
                or grant.policy_id != self.policy.policy_id
            ):
                return self._deny(DenialCode.GRANT_SCOPE_INVALID, "Grant scope, purpose, policy, or duration is invalid.")
            if not grant.valid_at(now):
                return self._deny(DenialCode.GRANT_EXPIRED, "Grant is not currently valid.")
            record.grants.append(grant)
        elif record.state == State.AUTHORIZED and target == State.MONITORED:
            if not any(g.valid_at(now) for g in record.grants):
                return self._deny(DenialCode.GRANT_INACTIVE, "No active grant exists.")
        elif target in {State.PREPARATION, State.PROVISIONAL} and record.state in {State.RESTRICTED, State.SUSPENDED, State.EXPIRED}:
            # Re-entry never restores a previous grant; a new grant is required.
            record.qualified = False
            record.grants.clear()
            if target == State.PROVISIONAL:
                record.provisional_started_at = now

        previous = record.state
        record.state = target
        if target == State.PROVISIONAL:
            record.provisional_started_at = now
        record.revision += 1
        self.audit.append(AuditEvent(
            record.subject_id, "STATE_TRANSITION", previous, target, actor_id,
            now, reason, record.revision
        ))
        return Decision(True)

    def authorize_operation(
        self, record: Record, *, permission: str, resource: str,
        purpose: str, now: Optional[datetime] = None,
    ) -> Decision:
        """Re-evaluate grant validity on every protected operation."""
        now = now or datetime.now(timezone.utc)
        if record.state not in {State.AUTHORIZED, State.MONITORED}:
            return self._deny(DenialCode.GRANT_INACTIVE, "Principal is not in an authorized state.")
        for grant in reversed(record.grants):
            if (
                grant.valid_at(now)
                and permission in grant.permissions
                and resource in grant.resources
                and purpose == grant.purpose
            ):
                return Decision(True)
        return self._deny(DenialCode.GRANT_EXPIRED, "No current grant covers this operation.")

    def provisional_permission_allowed(self, permission: str) -> bool:
        return permission in self.policy.provisional_permissions

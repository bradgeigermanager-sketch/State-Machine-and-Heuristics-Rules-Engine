---

## The Model: Identity + Device + Physical Action = One Custody Event

```
Custody Event
├── WHO — Identity (IAM): user_id, role, clearance, auth method
├── WHAT — Object: case_id / precedent_id / verbose bundle / document
├── WHERE — Device + Physical: device_id, IP, geo, room, cabinet, badge tap
├── WHEN — Timestamp: server time + device time + NTP skew
├── HOW — Action: READ / WRITE / TRANSFER / APPROVE / RETIRE / DELETE (digital)
│         + Physical equivalent: OPENED / HANDED / MOVED / SIGNED / SEALED / DESTROYED
├── WHY — Reason + Case link: why this action was needed
├── PROOF — Hash: prev_hash + this_event_hash (chain), signature
└── WITNESS — Second person / second device if required (dual control)
```

**Rule: No custody event is valid without WHO + WHAT + WHERE + WHEN + HOW + WHY.** Missing any one = incomplete, flagged, cannot be used as proof.

---

## Part 1: IAM — Identity, Roles, Permissions

### Roles — Least Privilege

| Role | Can do | Cannot do |
| --- | --- | --- |
| **VIEWER** | Read pattern, read verdict, read explanation | Cannot read verbose, cannot approve, cannot store |
| **REVIEWER** | VIEWER + Read verbose (if clearance), Submit review, Refute CA | Cannot promote precedent, cannot retire, cannot change rules |
| **APPROVER** | REVIEWER + Promote precedent, Approve re-learn, Clear quarantine | Cannot change IAM, cannot delete audit, cannot override STOP without 2nd approver |
| **ADMIN** | APPROVER + Manage IAM, Change rules (with approval), Manage devices | Cannot delete audit chain, cannot edit history, cannot approve own changes |
| **AUDITOR** | Read everything (pattern + verbose + audit + IAM log), Verify chain | Cannot write, cannot approve, cannot change anything |
| **SYSTEM** | Run grounding, rules, adversarial, extractor (no human actions) | Cannot approve, cannot promote, cannot retire, cannot access verbose without case link |

**Separation of duties:** The person who *creates* a precedent cannot *approve* it. The person who *requests* a rule change cannot *approve* it. The person who *retires* a precedent cannot have *created* it.

### File: `src/governance/iam.py`

```python
# src/governance/iam.py
# IAM: Identity, Roles, Permissions, Device Binding, Session.
# Least privilege + separation of duties + device binding.

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timezone

class Role(str, Enum):
    VIEWER = "VIEWER"
    REVIEWER = "REVIEWER"
    APPROVER = "APPROVER"
    ADMIN = "ADMIN"
    AUDITOR = "AUDITOR"
    SYSTEM = "SYSTEM"

class Action(str, Enum):
    # Digital
    READ_PATTERN = "READ_PATTERN"
    READ_VERBOSE = "READ_VERBOSE"
    READ_AUDIT = "READ_AUDIT"
    READ_IAM_LOG = "READ_IAM_LOG"
    SUBMIT_REVIEW = "SUBMIT_REVIEW"
    PROMOTE_PRECEDENT = "PROMOTE_PRECEDENT"
    APPROVE_RELEARN = "APPROVE_RELEARN"
    CLEAR_QUARANTINE = "CLEAR_QUARANTINE"
    RETIRE_PRECEDENT = "RETIRE_PRECEDENT"
    CHANGE_RULES = "CHANGE_RULES"
    MANAGE_IAM = "MANAGE_IAM"
    MANAGE_DEVICES = "MANAGE_DEVICES"
    DELETE_AUDIT = "DELETE_AUDIT"  # NO ONE has this — audit is append-only
    OVERRIDE_STOP = "OVERRIDE_STOP"  # Requires 2 approvers

# Role -> allowed actions (least privilege)
ROLE_PERMISSIONS: dict[Role, set[Action]] = {
    Role.VIEWER: {Action.READ_PATTERN},
    Role.REVIEWER: {Action.READ_PATTERN, Action.READ_VERBOSE, Action.SUBMIT_REVIEW, Action.READ_AUDIT},
    Role.APPROVER: {Action.READ_PATTERN, Action.READ_VERBOSE, Action.READ_AUDIT,
                    Action.SUBMIT_REVIEW, Action.PROMOTE_PRECEDENT, Action.APPROVE_RELEARN,
                    Action.CLEAR_QUARANTINE, Action.RETIRE_PRECEDENT},
    Role.ADMIN: {Action.READ_PATTERN, Action.READ_VERBOSE, Action.READ_AUDIT, Action.READ_IAM_LOG,
                 Action.SUBMIT_REVIEW, Action.PROMOTE_PRECEDENT, Action.APPROVE_RELEARN,
                 Action.CLEAR_QUARANTINE, Action.RETIRE_PRECEDENT, Action.CHANGE_RULES,
                 Action.MANAGE_IAM, Action.MANAGE_DEVICES},
    Role.AUDITOR: {Action.READ_PATTERN, Action.READ_VERBOSE, Action.READ_AUDIT, Action.READ_IAM_LOG},
    Role.SYSTEM: {Action.READ_PATTERN, Action.READ_VERBOSE, Action.READ_AUDIT},  # SYSTEM reads only, never approves
}

@dataclass
class Identity:
    user_id: str
    name: str
    role: Role
    jurisdiction_clearance: list[str] = field(default_factory=list)  # ["EU"] — can only see EU verbose
    auth_method: str = ""  # "password+mfa" / "hardware_key" / "badge+pin"
    device_ids: list[str] = field(default_factory=list)  # devices this user is allowed to use
    is_active: bool = True
    created_by: str = ""
    created_at: str = ""

@dataclass
class Device:
    device_id: str
    device_type: str = ""  # "laptop" / "tablet" / "phone" / "server" / "kiosk" / "recorder"
    owner_user_id: str = ""
    # Physical location — where device is registered
    physical_location: str = ""  # "Office 204, Sheridan, WY" / "Courtroom 3"
    # Device health — must be healthy to access verbose
    is_managed: bool = False  # MDM enrolled?
    disk_encrypted: bool = False
    last_seen: str = ""
    is_trusted: bool = False  # trusted = managed + encrypted + recent

@dataclass
class Session:
    session_id: str
    user_id: str
    device_id: str
    started_at: str = ""
    # Physical context at login — badge tap, room, etc.
    physical_context: str = ""  # "Badge tap at Office 204, 09:12"
    ip: str = ""
    geo: str = ""
    # Session must be bound to device + physical context
    is_valid: bool = True

def check_permission(identity: Identity, action: Action, target_jurisdiction: str | None = None) -> tuple[bool, str]:
    """Check role + jurisdiction + active. Returns (allowed, reason)."""
    if not identity.is_active:
        return False, f"IAM DENY: user {identity.user_id} is inactive."
    allowed = ROLE_PERMISSIONS.get(identity.role, set())
    if action not in allowed:
        return False, f"IAM DENY: role {identity.role.value} cannot do {action.value}."
    # Jurisdiction clearance — for verbose / precedent actions, must have clearance
    if target_jurisdiction and action in (Action.READ_VERBOSE, Action.PROMOTE_PRECEDENT, Action.APPROVE_RELEARN):
        if target_jurisdiction.upper() not in [j.upper() for j in identity.jurisdiction_clearance] and "GLOBAL" not in identity.jurisdiction_clearance:
            return False, f"IAM DENY: user {identity.user_id} has no clearance for jurisdiction {target_jurisdiction}."
    return True, f"IAM ALLOW: {identity.role.value} can do {action.value}."

def check_separation_of_duties(requester_id: str, creator_id: str, action: Action) -> tuple[bool, str]:
    """Separation: creator cannot approve own work."""
    if action in (Action.PROMOTE_PRECEDENT, Action.APPROVE_RELEARN, Action.CLEAR_QUARANTINE, Action.CHANGE_RULES, Action.RETIRE_PRECEDENT):
        if requester_id == creator_id:
            return False, f"SEPARATION DENY: {requester_id} created this, cannot approve own work. Need different approver."
    return True, "Separation OK: approver != creator."

def check_device(session: Session, device: Device, identity: Identity) -> tuple[bool, str]:
    """Device binding: session device must be registered to user, and trusted for verbose."""
    if session.device_id != device.device_id:
        return False, "DEVICE DENY: session device does not match."
    if device.device_id not in identity.device_ids:
        return False, f"DEVICE DENY: device {device.device_id} not registered to user {identity.user_id}."
    if not device.is_trusted:
        return False, f"DEVICE DENY: device {device.device_id} not trusted (managed={device.is_managed}, encrypted={device.disk_encrypted})."
    return True, "Device OK: bound + trusted."
```

---

## Part 2: Logging + Provenance + Custody — Digital + Physical Paired

### Digital Action → Physical Equivalent

| Digital Action | Physical Equivalent | What to log physically |
| --- | --- | --- |
| `READ_VERBOSE` | **Opened file cabinet / opened folder** | Room, cabinet, badge tap, who was present |
| `WRITE / STORE` | **Filed document / placed in cabinet** | Where filed, who filed, seal / stamp |
| `TRANSFER` | **Handed folder to someone** | From who → To who, where handed, signature |
| `APPROVE` | **Signed approval form** | Signature, date, where signed |
| `RETIRE` | **Sealed / archived box** | Box ID, where archived, seal number |
| `DELETE` (never for audit) | **Shredded / destroyed** | Destruction certificate, witness, method |
| `LOGIN` | **Entered room / badged in** | Badge tap, room, time |
| `LOGOUT` | **Left room / badged out** | Badge tap, time |
| `RECORDING_START` | **Started recorder in room** | Recorder ID, room, participants present |
| `RECORDING_STOP` | **Stopped recorder** | Duration, file hash, where stored |

**If physical equivalent is missing, custody is incomplete.** Example: "User read verbose" with no badge tap / room = we don't know if they were in office or on a personal phone in a cafe.

### File: `src/governance/custody.py`

```python
# src/governance/custody.py
# Custody: every action = digital + physical, hash-chained, append-only.
# No edit, no delete. Chain break = tamper.

import hashlib
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum

class CustodyAction(str, Enum):
    READ = "READ"
    WRITE = "WRITE"
    TRANSFER = "TRANSFER"
    APPROVE = "APPROVE"
    RETIRE = "RETIRE"
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"
    RECORDING_START = "RECORDING_START"
    RECORDING_STOP = "RECORDING_STOP"
    DELETE_REQUEST = "DELETE_REQUEST"  # Request only — never actual delete of audit

@dataclass
class PhysicalContext:
    # Where physically
    room: str = ""  # "Office 204" / "Courtroom 3" / "Remote — home"
    building: str = ""
    geo: str = ""  # lat/lon or city
    # How physical presence proved
    badge_tap: str = ""  # "Badge 1234 tapped at 09:12:03"
    witness_user_id: str = ""  # second person present, if required
    # Physical object
    cabinet: str = ""  # "Cabinet A-3"
    box_id: str = ""  # "Box 2026-042"
    seal_number: str = ""  # physical seal
    signature: str = ""  # "Signed by J. Smith"

@dataclass
class CustodyEvent:
    event_id: str  # e.g. "CUST-2026-0001"
    timestamp: str  # ISO, server time
    device_time: str = ""  # device-reported time, to detect clock skew
    # WHO
    user_id: str = ""
    role: str = ""
    auth_method: str = ""
    session_id: str = ""
    # WHAT
    object_id: str = ""  # case_id / precedent_id / document_id
    object_type: str = ""  # "precedent" / "verbose" / "case" / "audit"
    object_hash_before: str = ""
    object_hash_after: str = ""
    # WHERE — digital + physical
    device_id: str = ""
    ip: str = ""
    physical: PhysicalContext = field(default_factory=PhysicalContext)
    # HOW — digital + physical
    action: CustodyAction = CustodyAction.READ
    physical_action: str = ""  # "OPENED_FOLDER" / "HANDED_FOLDER" / "SIGNED_FORM" / "SEALED_BOX"
    # WHY
    reason: str = ""
    case_link: str = ""  # which case justified this access
    # PROOF — hash chain
    prev_hash: str = ""
    event_hash: str = ""
    # Dual control
    second_approver_id: str = ""  # if action requires 2 people
    # Completeness
    is_complete: bool = True
    incomplete_reasons: list[str] = field(default_factory=list)

    def compute_hash(self) -> str:
        payload = {
            "event_id": self.event_id, "timestamp": self.timestamp,
            "user_id": self.user_id, "object_id": self.object_id,
            "action": self.action.value, "physical_action": self.physical_action,
            "reason": self.reason, "prev_hash": self.prev_hash,
            "device_id": self.device_id, "physical_room": self.physical.room,
            "object_hash_after": self.object_hash_after,
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

    def check_completeness(self) -> list[str]:
        """WHO + WHAT + WHERE + WHEN + HOW + WHY — missing any = incomplete."""
        missing = []
        if not self.user_id: missing.append("WHO: user_id missing")
        if not self.object_id: missing.append("WHAT: object_id missing")
        if not self.device_id: missing.append("WHERE: device_id missing")
        if not self.timestamp: missing.append("WHEN: timestamp missing")
        if not self.reason.strip(): missing.append("WHY: reason missing")
        if not self.physical_action.strip(): missing.append("HOW: physical_action missing — digital action has no physical equivalent")
        if not self.physical.room.strip() and self.action in (CustodyAction.READ, CustodyAction.WRITE, CustodyAction.TRANSFER):
            missing.append("WHERE (physical): room missing for READ/WRITE/TRANSFER — custody incomplete")
        return missing

class CustodyLog:
    """Append-only, hash-chained log. No edit, no delete."""
    def __init__(self):
        self.events: list[CustodyEvent] = []
        self._last_hash: str = "GENESIS"

    def append(self, event: CustodyEvent) -> CustodyEvent:
        # Completeness check — incomplete events are still logged, but flagged
        missing = event.check_completeness()
        event.is_complete = len(missing) == 0
        event.incomplete_reasons = missing
        # Hash chain
        event.prev_hash = self._last_hash
        event.event_hash = event.compute_hash()
        self._last_hash = event.event_hash
        self.events.append(event)
        return event

    def verify_chain(self) -> tuple[bool, str]:
        """Verify hash chain — any break = tamper."""
        prev = "GENESIS"
        for e in self.events:
            if e.prev_hash != prev:
                return False, f"CHAIN BREAK at {e.event_id}: prev_hash {e.prev_hash[:12]} != expected {prev[:12]}"
            if e.event_hash != e.compute_hash():
                return False, f"TAMPER at {e.event_id}: event_hash does not match recomputed hash. Event was edited."
            prev = e.event_hash
        return True, f"Chain OK: {len(self.events)} events, no tamper."

    def for_object(self, object_id: str) -> list[CustodyEvent]:
        return [e for e in self.events if e.object_id == object_id]

    def for_user(self, user_id: str) -> list[CustodyEvent]:
        return [e for e in self.events if e.user_id == user_id]

    def incomplete_events(self) -> list[CustodyEvent]:
        return [e for e in self.events if not e.is_complete]

    def to_dict(self) -> list[dict]:
        out = []
        for e in self.events:
            d = asdict(e)
            d["action"] = e.action.value
            out.append(d)
        return out
```

---

## Part 3: Operations — How It All Wires Together

### Operation: Read Verbose (Pattern is open, Verbose is restricted)

```python
# op_read_verbose.py
from src.governance.iam import Identity, Device, Session, Action, check_permission, check_device
from src.governance.custody import CustodyLog, CustodyEvent, CustodyAction, PhysicalContext
from datetime import datetime, timezone

def read_verbose(
    identity: Identity, device: Device, session: Session,
    precedent_id: str, jurisdiction: str,
    physical: PhysicalContext, reason: str, case_link: str,
    custody_log: CustodyLog,
) -> tuple[bool, str, object | None]:
    # 1. IAM — role + jurisdiction
    ok, msg = check_permission(identity, Action.READ_VERBOSE, target_jurisdiction=jurisdiction)
    if not ok:
        return False, msg, None
    # 2. Device — bound + trusted
    ok, msg = check_device(session, device, identity)
    if not ok:
        return False, msg, None
    # 3. Reason required — no "just browsing" verbose
    if not reason.strip():
        return False, "CUSTODY DENY: reason required to read verbose. Why do you need it?", None
    # 4. Log custody — digital + physical paired
    event = CustodyEvent(
        event_id=f"CUST-{len(custody_log.events)+1:06d}",
        timestamp=datetime.now(timezone.utc).isoformat(),
        device_time=datetime.now(timezone.utc).isoformat(),
        user_id=identity.user_id, role=identity.role.value, auth_method=identity.auth_method,
        session_id=session.session_id,
        object_id=precedent_id, object_type="verbose",
        device_id=device.device_id, ip=session.ip,
        physical=physical,
        action=CustodyAction.READ,
        physical_action="OPENED_FOLDER",  # digital READ = physical OPENED_FOLDER
        reason=reason, case_link=case_link,
    )
    custody_log.append(event)
    if not event.is_complete:
        return False, f"CUSTODY INCOMPLETE: {event.incomplete_reasons}. Provide physical context (room, badge) and retry.", None
    # 5. Return verbose (caller loads from store)
    return True, f"ALLOW: verbose {precedent_id} read, logged as {event.event_id}, physical={physical.room}, badge={physical.badge_tap}", event
```

### Operation: Transfer Custody (Hand folder to someone)

```python
# op_transfer.py — digital TRANSFER = physical HANDED_FOLDER
def transfer_custody(
    from_identity: Identity, to_user_id: str,
    object_id: str, custody_log: CustodyLog,
    physical: PhysicalContext, reason: str,
) -> CustodyEvent:
    # Transfer requires: from_user logs TRANSFER, to_user logs READ (acceptance)
    # Both events share same physical context (same room, same time, witness)
    event = CustodyEvent(
        event_id=f"CUST-{len(custody_log.events)+1:06d}",
        timestamp=datetime.now(timezone.utc).isoformat(),
        user_id=from_identity.user_id, role=from_identity.role.value,
        object_id=object_id, object_type="precedent",
        physical=physical,
        action=CustodyAction.TRANSFER,
        physical_action=f"HANDED_FOLDER to {to_user_id}",
        reason=reason,
        second_approver_id=to_user_id,  # recipient is witness / second party
    )
    custody_log.append(event)
    return event
```

### Operation: Approve with Dual Control (OVERRIDE_STOP needs 2 approvers)

```python
# op_approve.py
from src.governance.iam import check_permission, check_separation_of_duties, Action

def approve_with_dual_control(
    approver1: Identity, approver2: Identity,
    creator_id: str, action: Action, object_id: str,
    custody_log: CustodyLog, physical: PhysicalContext, reason: str,
) -> tuple[bool, str]:
    # 1. Both must have permission
    for approver in (approver1, approver2):
        ok, msg = check_permission(approver, action)
        if not ok:
            return False, f"Approver {approver.user_id}: {msg}"
    # 2. Separation: neither approver can be creator
    for approver in (approver1, approver2):
        ok, msg = check_separation_of_duties(approver.user_id, creator_id, action)
        if not ok:
            return False, msg
    # 3. Approvers must be different people
    if approver1.user_id == approver2.user_id:
        return False, "DUAL CONTROL DENY: approver1 and approver2 must be different people."
    # 4. Log both approvals as custody events
    for approver in (approver1, approver2):
        custody_log.append(CustodyEvent(
            event_id=f"CUST-{len(custody_log.events)+1:06d}",
            timestamp=datetime.now(timezone.utc).isoformat(),
            user_id=approver.user_id, role=approver.role.value,
            object_id=object_id, object_type="approval",
            physical=physical,
            action=CustodyAction.APPROVE,
            physical_action="SIGNED_FORM",
            reason=reason,
            second_approver_id=approver2.user_id if approver == approver1 else approver1.user_id,
        ))
    return True, f"APPROVED by {approver1.user_id} + {approver2.user_id} (dual control), logged."
```

---

## Test — IAM + Custody + Chain

```python
# test_iam_custody.py
from src.governance.iam import Identity, Device, Session, Role, check_permission
from src.governance.custody import CustodyLog, PhysicalContext
from op_read_verbose import read_verbose
from op_approve import approve_with_dual_control
from src.governance.iam import Action

log = CustodyLog()

# Identities
reviewer = Identity(user_id="U-101", name="A. Reviewer", role=Role.REVIEWER,
    jurisdiction_clearance=["EU"], auth_method="password+mfa", device_ids=["DEV-001"], is_active=True)
approver1 = Identity(user_id="U-201", name="B. Approver", role=Role.APPROVER,
    jurisdiction_clearance=["EU"], auth_method="hardware_key", device_ids=["DEV-002"])
approver2 = Identity(user_id="U-202", name="C. Approver", role=Role.APPROVER,
    jurisdiction_clearance=["EU"], auth_method="hardware_key", device_ids=["DEV-003"])
viewer = Identity(user_id="U-301", name="D. Viewer", role=Role.VIEWER, jurisdiction_clearance=["EU"], device_ids=["DEV-004"])

device = Device(device_id="DEV-001", device_type="laptop", owner_user_id="U-101",
    physical_location="Office 204, Sheridan", is_managed=True, disk_encrypted=True, is_trusted=True)
session = Session(session_id="S-001", user_id="U-101", device_id="DEV-001",
    physical_context="Badge tap Office 204", ip="10.0.0.5")

# 1. IAM: VIEWER cannot read verbose
ok, msg = check_permission(viewer, Action.READ_VERBOSE, target_jurisdiction="EU")
print(f"VIEWER read verbose: {ok} — {msg}")  # False

# 2. IAM: REVIEWER can read EU verbose, not RU
ok, msg = check_permission(reviewer, Action.READ_VERBOSE, target_jurisdiction="EU")
print(f"REVIEWER read EU verbose: {ok}")  # True
ok, msg = check_permission(reviewer, Action.READ_VERBOSE, target_jurisdiction="RU")
print(f"REVIEWER read RU verbose: {ok} — {msg}")  # False, no RU clearance

# 3. Custody: READ verbose with full physical context -> ALLOW + logged
physical = PhysicalContext(room="Office 204", building="Sheridan HQ", badge_tap="Badge 1234 @ 09:12:03", witness_user_id="U-201")
ok, msg, event = read_verbose(reviewer, device, session, "PREC-2026-001", "EU", physical,
    reason="Human review of drifted precedent", case_link="CUR-99", custody_log=log)
print(f"READ verbose: {ok} — {msg}")

# 4. Custody: READ verbose with NO physical context -> INCOMPLETE, denied
physical_empty = PhysicalContext()
ok, msg, _ = read_verbose(reviewer, device, session, "PREC-2026-001", "EU", physical_empty,
    reason="Review", case_link="CUR-99", custody_log=log)
print(f"READ no physical: {ok} — {msg}")  # False, incomplete

# 5. Dual control: same approver twice -> DENY
ok, msg = approve_with_dual_control(approver1, approver1, creator_id="U-101",
    action=Action.OVERRIDE_STOP, object_id="CASE-1", custody_log=log,
    physical=physical, reason="Override STOP")
print(f"Dual same person: {ok} — {msg}")  # False

# 6. Dual control: creator approving own -> DENY
ok, msg = approve_with_dual_control(approver1, approver2, creator_id="U-201",
    action=Action.PROMOTE_PRECEDENT, object_id="PREC-1", custody_log=log,
    physical=physical, reason="Promote")
print(f"Creator approving own: {ok} — {msg}")  # False, separation

# 7. Chain verify
ok, msg = log.verify_chain()
print(f"Chain: {ok} — {msg}")
print(f"Incomplete events: {len(log.incomplete_events())}")
for e in log.for_object("PREC-2026-001"):
    print(f"  {e.event_id} {e.action.value} by {e.user_id} physical={e.physical_action} room={e.physical.room} complete={e.is_complete}")

# 8. Tamper: edit an event, chain breaks
if log.events:
    log.events[0].reason = "EDITED AFTER"
    ok, msg = log.verify_chain()
    print(f"After tamper: {ok} — {msg}")  # False, TAMPER
```

---

## Logging Rules — What Gets Logged, What Doesn't

| Log | What | Retention | Who can read |
| --- | --- | --- | --- |
| **Custody Log** | WHO / WHAT / WHERE / WHEN / HOW / WHY for every read / write / transfer / approve / retire | Forever (append-only) | AUDITOR + ADMIN (logged) |
| **IAM Log** | Login, logout, role change, device register, permission deny | Forever | AUDITOR + ADMIN |
| **Grounding Log** | Grounding score, failures, report card per case | Forever (linked to case) | REVIEWER + AUDITOR |
| **LLM Log** | LLM input, output, extracted claims, blocked claims | 90 days (then anonymized) | REVIEWER + AUDITOR |
| **System Log** | Errors, timeouts, health, cost | 30 days | ADMIN |
| **Never log** | Passwords, API keys, PII in pattern, full recordings content (log hash + ref, not content) | — | — |

**Rule: Log the hash + reference, not the content.** Verbose content lives in store, custody log only stores `object_hash_after`. That way log can be audited without leaking verbose.

---

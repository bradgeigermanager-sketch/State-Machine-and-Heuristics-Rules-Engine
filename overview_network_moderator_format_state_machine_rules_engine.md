The generalized version: a **reusable spec + starter codebase**. You can drop this into any domain — moderation, fraud, retail, support — by just changing the entity types, events, and policies.

No platform-specific code. Everything is plain Python + JSON, no external dependencies.

### 1. JSON Schema — the 5 primitives

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Generalized Moderation / Policy System v3",
  "definitions": {
    "Event": {
      "type": "object",
      "required": ["event_id", "event_type", "occurred_at", "actor", "payload"],
      "properties": {
        "event_id": {"type": "string"},
        "event_type": {"type": "string"},
        "occurred_at": {"type": "string", "format": "date-time"},
        "source": {"type": "string"},
        "actor": {"$ref": "#/definitions/EntityRef"},
        "target": {"$ref": "#/definitions/EntityRef"},
        "payload": {"type": "object"},
        "context": {"type": "object"}
      }
    },
    "EntityRef": {
      "type": "object",
      "required": ["entity_type", "entity_id"],
      "properties": {
        "entity_type": {"type": "string"},
        "entity_id": {"type": "string"},
        "attributes": {"type": "object"}
      }
    },
    "Entity": {
      "type": "object",
      "required": ["entity_id", "entity_type", "state"],
      "properties": {
        "entity_id": {"type": "string"},
        "entity_type": {"type": "string"},
        "state": {"type": "string", "enum": ["NEW", "ACTIVE", "WARNED", "RESTRICTED", "SUSPENDED", "BANNED"]},
        "trust_level": {"type": "string", "enum": ["allowlisted", "trusted", "normal", "low", "untrusted"]},
        "risk_score": {"type": "number", "minimum": 0, "maximum": 1},
        "attributes": {"type": "object"},
        "history": {
          "type": "object",
          "properties": {
            "strikes": {"type": "integer"},
            "last_violation_at": {"type": ["string", "null"]},
            "last_good_action_at": {"type": ["string", "null"]}
          }
        },
        "cluster_ids": {"type": "array", "items": {"type": "string"}}
      }
    },
    "Cluster": {
      "type": "object",
      "required": ["cluster_id", "state", "members"],
      "properties": {
        "cluster_id": {"type": "string"},
        "cluster_type": {"type": "string"},
        "state": {"type": "string", "enum": ["SUSPECTED", "CONFIRMED", "ON_WATCH", "QUARANTINED", "BLOCKED", "DISSOLVED"]},
        "members": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["entity_id", "link_score"],
            "properties": {
              "entity_id": {"type": "string"},
              "link_score": {"type": "number"},
              "link_reasons": {"type": "array", "items": {"type": "string"}}
            }
          }
        },
        "aggregate": {"type": "object"},
        "created_at": {"type": "string"},
        "expires_at": {"type": ["string", "null"]}
      }
    },
    "Policy": {
      "type": "object",
      "required": ["id", "version", "priority", "when", "then"],
      "properties": {
        "id": {"type": "string"},
        "version": {"type": "integer"},
        "priority": {"type": "integer"},
        "enabled": {"type": "boolean"},
        "when": {
          "type": "object",
          "properties": {
            "event_type": {"type": "array", "items": {"type": "string"}},
            "conditions": {"type": "array", "items": {"type": "object"}}
          }
        },
        "then": {
          "type": "object",
          "properties": {
            "decision": {"type": "string"},
            "severity": {"type": "string"},
            "confidence": {"type": "number"},
            "actions": {"type": "array", "items": {"type": "string"}},
            "state_transition": {"type": "object"}
          }
        },
        "exceptions": {"type": "array", "items": {"type": "object"}}
      }
    },
    "Case": {
      "type": "object",
      "required": ["case_id", "entity_id", "decision", "state"],
      "properties": {
        "case_id": {"type": "string"},
        "entity_id": {"type": "string"},
        "cluster_id": {"type": ["string", "null"]},
        "policy_id": {"type": ["string", "null"]},
        "decision": {"type": "string"},
        "reason": {"type": "string"},
        "confidence": {"type": "number"},
        "state": {"type": "string", "enum": ["NEW", "TRIAGED", "OPEN", "HELD", "IN_REVIEW", "RESOLVED", "REJECTED", "APPEALED", "CLOSED"]},
        "actions_taken": {"type": "array", "items": {"type": "string"}},
        "created_at": {"type": "string"},
        "reviewed_by": {"type": ["string", "null"]}
      }
    }
  }
}
```

### 2. Python starter — core types

```python
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Optional

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

# ---------- Enums ----------

class EntityState(str, Enum):
    NEW = "NEW"
    ACTIVE = "ACTIVE"
    WARNED = "WARNED"
    RESTRICTED = "RESTRICTED"
    SUSPENDED = "SUSPENDED"
    BANNED = "BANNED"

class ClusterState(str, Enum):
    SUSPECTED = "SUSPECTED"
    CONFIRMED = "CONFIRMED"
    ON_WATCH = "ON_WATCH"
    QUARANTINED = "QUARANTINED"
    BLOCKED = "BLOCKED"
    DISSOLVED = "DISSOLVED"

class CaseState(str, Enum):
    NEW = "NEW"
    TRIAGED = "TRIAGED"
    OPEN = "OPEN"
    HELD = "HELD"
    IN_REVIEW = "IN_REVIEW"
    RESOLVED = "RESOLVED"
    REJECTED = "REJECTED"
    APPEALED = "APPEALED"
    CLOSED = "CLOSED"

class TrustLevel(str, Enum):
    ALLOWLISTED = "allowlisted"
    TRUSTED = "trusted"
    NORMAL = "normal"
    LOW = "low"
    UNTRUSTED = "untrusted"

# ---------- Data models ----------

@dataclass
class Event:
    event_id: str
    event_type: str
    occurred_at: str
    actor_type: str
    actor_id: str
    payload: dict = field(default_factory=dict)
    context: dict = field(default_factory=dict)
    target_type: Optional[str] = None
    target_id: Optional[str] = None
    source: str = "manual"
    actor_attributes: dict = field(default_factory=dict)

@dataclass
class Entity:
    entity_id: str
    entity_type: str
    state: EntityState = EntityState.NEW
    trust_level: TrustLevel = TrustLevel.NORMAL
    risk_score: float = 0.0
    attributes: dict = field(default_factory=dict)
    strikes: int = 0
    last_violation_at: Optional[str] = None
    last_good_action_at: Optional[str] = None
    cluster_ids: list[str] = field(default_factory=list)

@dataclass
class ClusterMember:
    entity_id: str
    link_score: float
    link_reasons: list[str] = field(default_factory=list)

@dataclass
class Cluster:
    cluster_id: str
    cluster_type: str = "associate_group"
    state: ClusterState = ClusterState.SUSPECTED
    members: list[ClusterMember] = field(default_factory=list)
    strikes: int = 0
    created_at: str = field(default_factory=now_iso)
    expires_at: Optional[str] = None

    def member_ids(self) -> list[str]:
        return [m.entity_id for m in self.members]

@dataclass
class Decision:
    policy_id: Optional[str]
    decision: str  # allow, hold, hide, warn, restrict, suspend, ban, escalate
    severity: str = "low"  # low, medium, high, critical
    confidence: float = 1.0
    actions: list[str] = field(default_factory=list)
    reason: str = ""
    entity_transition: Optional[EntityState] = None
    cluster_strike_delta: int = 0
    cluster_transition: Optional[ClusterState] = None

@dataclass
class Case:
    case_id: str
    entity_id: str
    decision: str
    state: CaseState = CaseState.NEW
    cluster_id: Optional[str] = None
    policy_id: Optional[str] = None
    reason: str = ""
    confidence: float = 1.0
    actions_taken: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=now_iso)
    reviewed_by: Optional[str] = None
```

### 3. Policy engine — declarative conditions

```python
# ---------- Condition evaluation ----------

def get_path(obj: dict, path: str):
    """Get nested value like 'actor_attributes.account_age_days' or 'payload.links_count'."""
    cur = obj
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur

OPS: dict[str, Callable[[Any, Any], bool]] = {
    "equals": lambda a, b: a == b,
    "not_equals": lambda a, b: a != b,
    "in": lambda a, b: a in b if isinstance(b, (list, set, tuple)) else False,
    "not_in": lambda a, b: a not in b if isinstance(b, (list, set, tuple)) else True,
    "contains": lambda a, b: b in a if isinstance(a, (str, list, dict)) else False,
    "contains_any": lambda a, b: any(x in a for x in b) if isinstance(a, (str, list)) else False,
    ">": lambda a, b: a is not None and a > b,
    ">=": lambda a, b: a is not None and a >= b,
    "<": lambda a, b: a is not None and a < b,
    "<=": lambda a, b: a is not None and a <= b,
}

@dataclass
class Condition:
    field: str
    op: str
    value: Any

    def matches(self, flat: dict) -> bool:
        actual = get_path(flat, self.field)
        fn = OPS.get(self.op)
        if fn is None:
            return False
        try:
            return fn(actual, self.value)
        except Exception:
            return False

@dataclass
class Policy:
    id: str
    version: int = 1
    priority: int = 100  # lower = runs earlier
    enabled: bool = True
    event_types: list[str] = field(default_factory=list)
    conditions: list[Condition] = field(default_factory=list)
    decision: str = "hold"
    severity: str = "low"
    confidence: float = 1.0
    actions: list[str] = field(default_factory=list)
    reason: str = ""
    entity_transition: Optional[EntityState] = None
    cluster_strike_delta: int = 0
    cluster_transition: Optional[ClusterState] = None
    # Exceptions: list of conditions that, if ALL match, skip this policy
    exceptions: list[Condition] = field(default_factory=list)

    def matches(self, event: Event, entity: Entity) -> bool:
        if not self.enabled:
            return False
        if self.event_types and event.event_type not in self.event_types:
            return False

        flat = {
            "event_type": event.event_type,
            "source": event.source,
            "actor": {"entity_type": event.actor_type, "entity_id": event.actor_id},
            "actor_attributes": event.actor_attributes,
            "entity": {
                "state": entity.state.value,
                "trust_level": entity.trust_level.value,
                "risk_score": entity.risk_score,
                "strikes": entity.strikes,
                "attributes": entity.attributes,
            },
            "payload": event.payload,
            "context": event.context,
        }

        if self.exceptions and all(c.matches(flat) for c in self.exceptions):
            return False

        return all(c.matches(flat) for c in self.conditions)

    def to_decision(self) -> Decision:
        return Decision(
            policy_id=self.id,
            decision=self.decision,
            severity=self.severity,
            confidence=self.confidence,
            actions=list(self.actions),
            reason=self.reason or self.id,
            entity_transition=self.entity_transition,
            cluster_strike_delta=self.cluster_strike_delta,
            cluster_transition=self.cluster_transition,
        )

class PolicyEngine:
    def __init__(self, policies: list[Policy]):
        # Sort by priority: lower runs first, first match wins for hard decisions
        self.policies = sorted(policies, key=lambda p: p.priority)

    def evaluate(self, event: Event, entity: Entity) -> Optional[Decision]:
        for policy in self.policies:
            if policy.matches(event, entity):
                return policy.to_decision()
        return None
```

### 4. State engine — one transition table for all three machines

```python
# Entity transitions: (current_state, decision) -> next_state
ENTITY_TRANSITIONS: dict[tuple[EntityState, str], EntityState] = {
    (EntityState.NEW, "warn"): EntityState.WARNED,
    (EntityState.ACTIVE, "warn"): EntityState.WARNED,
    (EntityState.WARNED, "warn"): EntityState.WARNED,
    (EntityState.WARNED, "restrict"): EntityState.RESTRICTED,
    (EntityState.ACTIVE, "restrict"): EntityState.RESTRICTED,
    (EntityState.RESTRICTED, "restrict"): EntityState.RESTRICTED,
    (EntityState.RESTRICTED, "suspend"): EntityState.SUSPENDED,
    (EntityState.WARNED, "suspend"): EntityState.SUSPENDED,
    (EntityState.ACTIVE, "suspend"): EntityState.SUSPENDED,
    (EntityState.SUSPENDED, "ban"): EntityState.BANNED,
    (EntityState.RESTRICTED, "ban"): EntityState.BANNED,
    (EntityState.WARNED, "ban"): EntityState.BANNED,
    (EntityState.ACTIVE, "ban"): EntityState.BANNED,
}

# Cluster transitions: (current_state, decision) -> next_state
CLUSTER_TRANSITIONS: dict[tuple[ClusterState, str], ClusterState] = {
    (ClusterState.SUSPECTED, "confirm"): ClusterState.CONFIRMED,
    (ClusterState.CONFIRMED, "watch"): ClusterState.ON_WATCH,
    (ClusterState.ON_WATCH, "quarantine"): ClusterState.QUARANTINED,
    (ClusterState.CONFIRMED, "quarantine"): ClusterState.QUARANTINED,
    (ClusterState.QUARANTINED, "block"): ClusterState.BLOCKED,
    (ClusterState.ON_WATCH, "block"): ClusterState.BLOCKED,
    (ClusterState.SUSPECTED, "dissolve"): ClusterState.DISSOLVED,
    (ClusterState.CONFIRMED, "dissolve"): ClusterState.DISSOLVED,
}

class StateEngine:
    @staticmethod
    def next_entity_state(current: EntityState, decision: Decision) -> EntityState:
        if decision.entity_transition is not None:
            return decision.entity_transition
        return ENTITY_TRANSITIONS.get((current, decision.decision), current)

    @staticmethod
    def next_cluster_state(current: ClusterState, decision: Decision) -> ClusterState:
        if decision.cluster_transition is not None:
            return decision.cluster_transition
        # Map generic decisions to cluster transitions
        mapping = {
            "quarantine": "quarantine",
            "block": "block",
            "watch": "watch",
        }
        key = mapping.get(decision.decision)
        if key is None:
            return current
        return CLUSTER_TRANSITIONS.get((current, key), current)
```

### 5. Cluster / associate sweep — scored linking

```python
@dataclass
class Signal:
    name: str
    weight: float
    check: Callable[[str, str], bool]

class ClusterEngine:
    def __init__(
        self,
        signals: list[Signal],
        suspected_threshold: float = 30,
        confirmed_threshold: float = 50,
        link_ttl_days: int = 90,
    ):
        self.signals = signals
        self.suspected_threshold = suspected_threshold
        self.confirmed_threshold = confirmed_threshold
        self.link_ttl_days = link_ttl_days

    def score_pair(self, a_id: str, b_id: str) -> tuple[float, list[str]]:
        score = 0.0
        reasons: list[str] = []
        for sig in self.signals:
            try:
                if sig.check(a_id, b_id):
                    score += sig.weight
                    reasons.append(sig.name)
            except Exception:
                continue
        return score, reasons

    def sweep(self, actor_id: str, candidates: list[str], existing: list[Cluster]) -> list[Cluster]:
        """Return new/updated clusters for actor_id. Does not auto-block."""
        results: list[Cluster] = []
        for cand in candidates:
            if cand == actor_id:
                continue
            score, reasons = self.score_pair(actor_id, cand)
            if score < self.suspected_threshold:
                continue

            state = (
                ClusterState.CONFIRMED
                if score >= self.confirmed_threshold
                else ClusterState.SUSPECTED
            )
            cluster = Cluster(
                cluster_id=f"cluster_{actor_id}_{cand}",
                state=state,
                members=[
                    ClusterMember(entity_id=actor_id, link_score=score, link_reasons=reasons),
                    ClusterMember(entity_id=cand, link_score=score, link_reasons=reasons),
                ],
            )
            results.append(cluster)
        return results

    def dissolve(self, cluster: Cluster, reason: str) -> Cluster:
        cluster.state = ClusterState.DISSOLVED
        return cluster
```

Example signals — plug in your own data source:

```python
def same_bio_link(a: str, b: str) -> bool:
    # Replace with real lookup: compare bio link / website
    return False

def same_content_hash(a: str, b: str) -> bool:
    # Replace with real lookup: same image hash / same unique phrase in last 7d
    return False

def coordinated_timing(a: str, b: str) -> bool:
    # Replace with real lookup: posted same link within 2 min, 3+ times
    return False

SIGNALS = [
    Signal("same_bio_link", 40, same_bio_link),
    Signal("same_content_hash", 30, same_content_hash),
    Signal("coordinated_timing", 30, coordinated_timing),
    Signal("same_handle_pattern", 15, lambda a, b: False),
    Signal("high_follow_overlap", 15, lambda a, b: False),
]
```

### 6. Orchestrator — puts it all together

```python
class Moderator:
    def __init__(
        self,
        policies: list[Policy],
        cluster_engine: ClusterEngine,
        action_handler: Callable[[str, Event, Decision], None],
        shadow_mode: bool = False,
    ):
        self.policy_engine = PolicyEngine(policies)
        self.cluster_engine = cluster_engine
        self.action_handler = action_handler
        self.shadow_mode = shadow_mode
        self.entities: dict[str, Entity] = {}
        self.clusters: dict[str, Cluster] = {}
        self.cases: dict[str, Case] = {}
        self._case_counter = 0

    def get_or_create_entity(self, event: Event) -> Entity:
        ent = self.entities.get(event.actor_id)
        if ent is None:
            ent = Entity(
                entity_id=event.actor_id,
                entity_type=event.actor_type,
                state=EntityState.NEW,
                attributes=dict(event.actor_attributes),
            )
            self.entities[event.actor_id] = ent
        return ent

    def handle_event(self, event: Event) -> Case:
        entity = self.get_or_create_entity(event)

        # 1. Hard states first
        if entity.state == EntityState.BANNED:
            return self._make_case(event, entity, Decision(
                policy_id="system_banned", decision="drop",
                severity="high", actions=["log_only"], reason="Entity is BANNED"
            ))

        # 2. Policy engine
        decision = self.policy_engine.evaluate(event, entity)

        if decision is None:
            decision = Decision(policy_id=None, decision="allow", actions=["allow"], reason="No policy matched")
            # Promote NEW -> ACTIVE on first clean event
            if entity.state == EntityState.NEW:
                entity.state = EntityState.ACTIVE

        # 3. State transitions
        old_state = entity.state
        entity.state = StateEngine.next_entity_state(old_state, decision)

        if decision.decision in ("warn", "restrict", "suspend", "ban"):
            entity.strikes += 1
            entity.last_violation_at = now_iso()
        else:
            entity.last_good_action_at = now_iso()

        # 4. Cluster strike propagation (if entity belongs to a cluster)
        cluster_id = entity.cluster_ids[0] if entity.cluster_ids else None
        if cluster_id and cluster_id in self.clusters:
            cluster = self.clusters[cluster_id]
            cluster.strikes += decision.cluster_strike_delta
            if decision.cluster_transition:
                cluster.state = StateEngine.next_cluster_state(cluster.state, decision)

        # 5. Create case (audit trail)
        case = self._make_case(event, entity, decision, cluster_id)

        # 6. Execute actions — unless shadow mode
        if not self.shadow_mode:
            for action in decision.actions:
                self.action_handler(action, event, decision)
        else:
            self.action_handler("log_only", event, decision)

        return case

    def _make_case(self, event: Event, entity: Entity, decision: Decision, cluster_id=None) -> Case:
        self._case_counter += 1
        case = Case(
            case_id=f"case_{self._case_counter:06d}",
            entity_id=entity.entity_id,
            decision=decision.decision,
            state=CaseState.TRIAGED if decision.decision != "allow" else CaseState.CLOSED,
            cluster_id=cluster_id,
            policy_id=decision.policy_id,
            reason=decision.reason,
            confidence=decision.confidence,
            actions_taken=list(decision.actions),
        )
        self.cases[case.case_id] = case
        return case

    def appeal(self, case_id: str, approved: bool, reviewer: str) -> Optional[Case]:
        case = self.cases.get(case_id)
        if not case:
            return None
        case.state = CaseState.RESOLVED if approved else CaseState.REJECTED
        case.reviewed_by = reviewer
        if approved:
            ent = self.entities.get(case.entity_id)
            if ent and ent.strikes > 0:
                ent.strikes -= 1
            if ent and ent.state == EntityState.RESTRICTED:
                ent.state = EntityState.WARNED
        return case
```

### 7. Example policies — social media personal mod

```python
POLICIES = [
    # Priority 1: allowlist always wins
    Policy(
        id="allow_friends", priority=1, version=1,
        conditions=[Condition("entity.trust_level", "equals", "allowlisted")],
        decision="allow", actions=["allow"], reason="Allowlisted"
    ),
    # Priority 2: safety-critical — never auto-delete, hold + escalate
    Policy(
        id="safety_critical", priority=2, version=1,
        event_types=["dm_created", "comment_created", "post_created"],
        conditions=[Condition("payload.content", "contains_any", ["self-harm keywords here"])],
        decision="escalate", severity="critical", confidence=0.95,
        actions=["hide_from_public", "notify_owner", "show_resources"],
        reason="Safety-critical keywords",
    ),
    # Priority 10: first DM + link + new account
    Policy(
        id="first_dm_with_link", priority=10, version=2,
        event_types=["dm_created"],
        conditions=[
            Condition("context.is_first_interaction", "equals", True),
            Condition("payload.links_count", ">=", 1),
            Condition("actor_attributes.account_age_days", "<", 7),
        ],
        decision="hold", severity="medium", confidence=0.92,
        actions=["hide_from_public", "notify_owner", "auto_reply"],
        entity_transition=EntityState.WARNED,
        cluster_strike_delta=1,
        reason="First DM + link + new account",
        exceptions=[Condition("entity.trust_level", "equals", "trusted")],
    ),
    # Priority 20: spam phrase
    Policy(
        id="spam_phrase", priority=20, version=1,
        event_types=["comment_created", "dm_created", "post_created"],
        conditions=[
            Condition("payload.content", "contains_any", ["buy followers", "crypto giveaway", "DM me for promo"])
        ],
        decision="hide", severity="medium", confidence=0.90,
        actions=["hide_from_public", "warn"],
        entity_transition=EntityState.WARNED,
        cluster_strike_delta=1,
        reason="Spam phrase",
    ),
    # Priority 30: velocity — handled by caller passing payload.comments_in_5m
    Policy(
        id="velocity_spam", priority=30, version=1,
        event_types=["comment_created"],
        conditions=[Condition("payload.comments_in_5m", ">=", 10)],
        decision="restrict", severity="medium", confidence=0.85,
        actions=["rate_limit", "cooldown_24h"],
        entity_transition=EntityState.RESTRICTED,
        cluster_strike_delta=2,
        reason="10+ comments in 5 minutes",
    ),
]
```

### 8. Example policies — same engine, different domain (retail fraud)

```python
RETAIL_POLICIES = [
    Policy(
        id="high_value_refund_hold", priority=10, version=1,
        event_types=["refund_requested"],
        conditions=[Condition("payload.amount", ">=", 500)],
        decision="hold", severity="medium", actions=["hold_for_review", "notify_manager"],
        reason="Refund >= $500",
    ),
    Policy(
        id="vip_fasttrack", priority=5, version=1,
        event_types=["ticket_created", "refund_requested"],
        conditions=[Condition("entity.trust_level", "equals", "trusted")],
        decision="allow", actions=["fast_track"],
        reason="VIP customer",
    ),
]
```

### 9. Running it — minimal example

```python
def my_action_handler(action: str, event: Event, decision: Decision):
    # Replace this with real platform calls:
    # Instagram API, Discord API, Shopify API, Zendesk API, etc.
    print(f"[{decision.decision}] {action} | actor={event.actor_id} | reason={decision.reason}")

if __name__ == "__main__":
    mod = Moderator(
        policies=POLICIES,
        cluster_engine=ClusterEngine(signals=SIGNALS),
        action_handler=my_action_handler,
        shadow_mode=False,  # True = log only, don't act
    )

    # Simulate: new account sends first DM with a link
    case = mod.handle_event(Event(
        event_id="evt_001",
        event_type="dm_created",
        occurred_at=now_iso(),
        actor_type="account",
        actor_id="user_456",
        actor_attributes={"account_age_days": 2},
        payload={"content": "hey check this out", "links_count": 1, "links": ["https://example.com"]},
        context={"is_first_interaction": True},
    ))
    print(f"Case {case.case_id}: {case.decision} | state={case.state}")

    # Simulate: same account spams comments
    for i in range(2):
        mod.handle_event(Event(
            event_id=f"evt_00{i+2}",
            event_type="comment_created",
            occurred_at=now_iso(),
            actor_type="account",
            actor_id="user_456",
            actor_attributes={"account_age_days": 2},
            payload={"content": "buy followers cheap", "links_count": 0},
            context={},
        ))

    # Appeal the first case
    mod.appeal(case.case_id, approved=True, reviewer="owner")
    print(f"After appeal: entity strikes={mod.entities['user_456'].strikes}, state={mod.entities['user_456'].state}")

    # Sweep for associates
    clusters = mod.cluster_engine.sweep("user_456", candidates=["user_789", "user_101"], existing=[])
    print(f"Found {len(clusters)} candidate clusters")
```

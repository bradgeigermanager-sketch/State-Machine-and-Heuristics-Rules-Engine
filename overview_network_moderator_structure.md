### The generalized core: 5 primitives

Everything in the previous versions was a special case of these five:

| Primitive | Generalized meaning | Social media example | Retail example | Support example |
| --- | --- | --- | --- | --- |
| **Entity** | Anything that can act or be acted on | User, account, post | Customer, store, order, product | Ticket, agent, customer |
| **Event** | Something that happened, at a time | Comment created, DM sent | Order placed, refund requested | Ticket opened, reply sent |
| **Cluster** | Group of entities linked by signals | Associate accounts | Fraud ring, same household, same device | Related tickets, same issue |
| **Policy** | A rule that maps conditions → decision | “Spam → hide” | “Refund > \$500 → hold for review” | “VIP customer → fast-track” |
| **Case** | A unit of work that tracks a decision over time | Moderation case | Refund case, fraud case | Support case |

If you build for these five, you don’t need a new system for each domain. You just plug in new entity types, events, and policies.

### 1. Generalized architecture — improved

```
┌─────────────────────────────────────────────────────────────┐
│                        INGESTION                           │
│  Normalize any source → Event                               │
└──────────────────────┬──────────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                      RESOLUTION                           │
│  Event → Entity → Cluster(s) → Context                      │
│  (who, what group, what history, what state)                │
└──────────────────────┬──────────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                      POLICY ENGINE                        │
│  Policies evaluated in priority order → Decision           │
│  Deterministic rules + Scoring + ML (optional)              │
└──────────────────────┬──────────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                      STATE ENGINE                         │
│  Apply Decision to Entity State + Cluster State + Case State│
│  Transitions, timers, decay, escalation                     │
└──────────────────────┬──────────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                      ACTION ENGINE                        │
│  Execute side effects: notify, hide, hold, mute, refund, etc│
└──────────────────────┬──────────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                      OBSERVABILITY                         │
│  Audit log, metrics, feedback loop, policy tuning           │
└─────────────────────────────────────────────────────────────┘
```

**Improvement over before:** Ingestion, Resolution, Policy, State, Action, and Observability are now **separate, replaceable layers**. You can swap the Action Engine for Discord, Instagram, Shopify, Zendesk, etc., without touching Policy.

### 2. Generalized Event — one shape for everything

```json
{
  "event_id": "evt_001",
  "event_type": "entity.action",
  "occurred_at": "2026-12-18T18:00:00Z",
  "source": "instagram | shopify | zendesk | manual",
  "actor": {
    "entity_type": "account | customer | agent",
    "entity_id": "user_456",
    "attributes": { "account_age_days": 2, "is_verified": false }
  },
  "target": {
    "entity_type": "post | order | ticket",
    "entity_id": "post_789",
    "attributes": { "value_usd": 120, "category": "electronics" }
  },
  "payload": {
    "content": "buy followers here!!!",
    "links": ["https://example.com"],
    "amount": 120
  },
  "context": {
    "channel": "dm | comment | web | email",
    "is_first_interaction": true,
    "session_id": "sess_123"
  }
}
```

Why this matters: a policy that says “first interaction + link = hold” now works for **DMs, refund requests, and support tickets** — you just change `event_type` and `channel`.

### 3. Generalized Entity — with state, attributes, and history

```json
{
  "entity_id": "user_456",
  "entity_type": "account",
  "state": "WARNED",
  "trust_level": "low | normal | trusted | allowlisted",
  "risk_score": 0.62,
  "attributes": {
    "created_at": "2026-12-01T00:00:00Z",
    "follower_count": 3,
    "country": "US"
  },
  "history": {
    "strikes": 1,
    "last_violation_at": "2026-12-17T00:00:00Z",
    "last_good_action_at": "2026-12-18T00:00:00Z"
  },
  "cluster_ids": ["cluster_12"],
  "policies_applied": ["policy_spam_v2", "policy_new_account_v1"]
}
```

**Improvement:** Separate **state** (where it is now) from **attributes** (facts about it) from **history** (what happened). Policies should read attributes/history, but only the State Engine should *write* state.

### 4. Generalized Cluster — link, not identity

A cluster is **not** “these are the same person.” It’s “these entities are linked by evidence, with a score.”

```json
{
  "cluster_id": "cluster_12",
  "cluster_type": "associate_group | fraud_ring | household | duplicate_accounts",
  "state": "CONFIRMED | ON_WATCH | QUARANTINED",
  "members": [
    { "entity_id": "user_456", "link_score": 78, "link_reasons": ["same_bio_link", "coordinated_timing"] },
    { "entity_id": "user_789", "link_score": 64, "link_reasons": ["same_content_hash"] }
  ],
  "aggregate": {
    "total_strikes": 2,
    "events_in_1h": 18,
    "risk_score": 0.81
  },
  "created_at": "2026-12-10T00:00:00Z",
  "expires_at": "2027-03-10T00:00:00Z"
}
```

#### Generalized link scoring

| Concept | Generalized rule |
| --- | --- |
| **Signal** | Any observable fact: same link, same content, same timing, same address, same device fingerprint |
| **Weight** | Each signal has a weight, not a yes/no |
| **Threshold** | `SUSPECTED` at 30, `CONFIRMED` at 50, `HIGH_CONFIDENCE` at 80 |
| **Decay** | Link score decays if no new signal in X days |
| **Correction** | Human “not associated” feedback lowers that signal’s weight globally |

This works for: associate accounts, duplicate customers, fraud rings, related support tickets, duplicate product listings.

### 5. Generalized Policy — declarative, versioned, testable

Old version: rules scattered in code.
Improved version: **policies as data**, with version, owner, and test cases.

```yaml
policy:
  id: policy_spam_v2
  version: 2
  domain: moderation | fraud | support | retail
  owner: you
  enabled: true
  priority: 100
  description: "First interaction + link + new entity = hold"

  when:
    event_type: ["dm_created", "comment_created", "ticket_created"]
    conditions:
      - field: context.is_first_interaction
        op: equals
        value: true
      - field: payload.links_count
        op: ">="
        value: 1
      - field: actor.attributes.account_age_days
        op: "<"
        value: 7

  then:
    decision: hold_for_review
    severity: medium
    confidence: 0.92
    actions:
      - hide_from_public
      - notify_owner
      - auto_reply_template: first_link_hold
    state_transition:
      entity: WARNED
      cluster: +1_strike
    ttl:
      hold_for_hours: 24

  exceptions:
    - if: actor.trust_level == "allowlisted"
      then: allow

  tests:
    - name: "new account DM with link should hold"
      event: {...}
      expected_decision: hold_for_review
    - name: "friend DM with link should allow"
      event: {...}
      expected_decision: allow
```

#### Policy evaluation — generalized order

1. **Allowlist / override** — explicit allow wins
2. **Hard deny** — explicit block wins
3. **Safety-critical** — threats, fraud, self-harm, legal — escalate immediately
4. **Cluster policies** — group-level rules
5. **Entity policies** — account / customer-level rules
6. **Content / payload policies** — keyword, amount, category
7. **Default** — allow / route to normal queue

#### Policy conflict resolution

| Conflict | Resolution |
| --- | --- |
| Allow vs. Block | **Block wins**, unless allowlist is explicit and higher priority |
| Hold vs. Allow | **Hold wins** if severity >= medium |
| Two blocks with different durations | **Longer / stricter wins**, but log both |
| ML says 0.6, rule says block | **Rule wins** — deterministic rules override scores |

### 6. Generalized State Machine — 3 layers, one pattern

Instead of three different state machines, use **one pattern, three instances**:

```
[State] --(Decision / Event / Timer)--> [Next State]
```

#### A. Entity State Machine (generic)

```
NEW → ACTIVE → WARNED → RESTRICTED → SUSPENDED → BANNED
          ↑         ↓              ↓
          └──── GOOD_BEHAVIOR ─────┘
                  (decay / appeal)
```

| Generalized state | Moderation | Retail / fraud | Support |
| --- | --- | --- | --- |
| **NEW** | New account | New customer | New ticket |
| **ACTIVE** | Normal | Normal customer | Open, normal |
| **WARNED** | 1 strike | Flagged, watch | Needs info |
| **RESTRICTED** | Muted / held | Hold refunds, manual review | Escalated |
| **SUSPENDED** | Temporarily blocked | Account frozen | On hold |
| **BANNED** | Permanently blocked | Banned, no orders | Closed / banned |

#### B. Cluster State Machine (generic)

```
SUSPECTED → CONFIRMED → ON_WATCH → QUARANTINED → BLOCKED
                ↑            ↓
                └── DISSOLVED (link was wrong)
```

Same pattern works for: associate group, fraud ring, duplicate accounts, related tickets.

#### C. Case State Machine (generic)

```
NEW → TRIAGED → [OPEN | HELD | ESCALATED] → IN_REVIEW → [RESOLVED | REJECTED | APPEALED] → CLOSED
```

Every decision creates or updates a **Case**. A Case is the audit trail. You never just “do an action” — you do it *through* a Case.

```json
{
  "case_id": "case_999",
  "entity_id": "user_456",
  "cluster_id": "cluster_12",
  "policy_id": "policy_spam_v2",
  "decision": "hold_for_review",
  "reason": "First DM + link + new account",
  "confidence": 0.92,
  "state": "IN_REVIEW",
  "actions_taken": ["hide_from_public", "notify_owner"],
  "created_at": "2026-12-18T18:00:00Z",
  "reviewed_by": null,
  "appeal": null
}
```

### 7. Generalized Action Engine — side effects, not logic

Actions should be **declarative** and **idempotent** — safe to retry.

| Generalized action | Moderation | Retail | Support |
| --- | --- | --- | --- |
| `allow` | Publish post | Approve order | Route to normal queue |
| `hide` | Hide comment | Hide listing | Hide internal note |
| `hold` | Hold for review | Hold refund | Hold ticket |
| `notify` | Notify owner | Notify manager | Notify agent |
| `warn` | Send warning | Send warning email | Send “need more info” |
| `restrict` | Mute 24h | Limit order value | Limit auto-replies |
| `suspend` | Block account | Freeze account | Close ticket |
| `escalate` | To human / platform | To fraud team | To senior agent |
| `auto_reply` | Template reply | Template email | Template reply |
| `log_only` | Shadow mode | Shadow mode | Shadow mode |

**Improvement:** Every action has a `reversible` flag. `hide`, `hold`, `mute` are reversible. `delete`, `ban` are not — they require human confirmation.

### 8. Timers, decay, and feedback — the part most systems forget

| Mechanism | What it does | Example |
| --- | --- | --- |
| **TTL / expiry** | State automatically expires | Mute 24h → back to WARNED |
| **Strike decay** | Old strikes lose weight | Strike halves every 14 days clean |
| **Link decay** | Cluster links expire | No signal in 90 days → dissolve |
| **Appeal window** | User can contest | 7 days to appeal a block |
| **Feedback loop** | Human decision retrains policy | “This was a false positive” → lower that signal’s weight |
| **Shadow mode** | Log what *would* happen, don’t act | Run new policy for 7 days before enabling |
| **A/B / canary** | Test policy on 10% of traffic | Compare false-positive rate |

### 9. Observability — how you know it’s working

| Metric | What to watch |
| --- | --- |
| **Precision** | Of actions taken, how many were correct? |
| **Recall** | Of bad events, how many did we catch? |
| **False-positive rate** | Good events incorrectly held / blocked |
| **Time-to-decision** | How long from event → action? |
| **Appeal overturn rate** | If > 20% overturned, policy is too strict |
| **Cluster false-link rate** | How often do we dissolve clusters? |
| **Human review queue size** | If it grows forever, thresholds are too low |

### 10. One generalized config — works across domains

```yaml
system:
  name: generalized_moderator
  version: 3

  entities:
    - account
    - customer
    - order
    - ticket

  clusters:
    enabled: true
    link_threshold: 50
    suspected_threshold: 30
    link_ttl_days: 90

  policies:
    - policy_spam_v2
    - policy_fraud_v1
    - policy_vip_fasttrack_v1

  state_machines:
    entity: entity_state_v1
    cluster: cluster_state_v1
    case: case_state_v1

  actions:
    reversible: [hide, hold, restrict, warn]
    requires_human: [suspend, ban, delete, refund_over_500]

  observability:
    shadow_mode: false
    log_all_decisions: true
    metrics_enabled: true
```

### What improved vs. the previous version?

1. **Domain-agnostic** — same engine for moderation, fraud, retail, support
2. **Policy as data** — versioned, testable, not hard-coded ifs
3. **One state pattern** — entity / cluster / case all use the same transition model
4. **Cluster as evidence, not identity** — scored links, decay, correction
5. **Reversible by default** — hide / hold first, ban / delete only with human
6. **Feedback loop built in** — appeals and false positives tune weights automatically
7. **Shadow mode + metrics** — you can prove a new policy is safe before turning it on

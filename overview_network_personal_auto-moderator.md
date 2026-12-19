A personal moderator goes from “reacting to one account” to “handling a coordinated group.”

The core idea: **don’t just moderate accounts, moderate *associate clusters*.** If one account in a cluster breaks a rule, the policy applies to the whole cluster — but with safeguards, so you don’t ban innocent look-alikes.

### The new mental model

Before:

```
1 account → 1 state → 1 set of actions
```

After:

```
1 account → belongs to 1+ clusters → cluster has a state
Account state + cluster state → final decision
```

```
Incoming event
  → Normalize
  → Resolve actor → find its clusters (associates)
  → Rules engine: check actor rules + cluster rules
  → State machine: update actor state + cluster state
  → Apply policy to actor AND, if threshold met, to associates
  → Log + appeal per-account, not just per-cluster
```

### 1. What is an “associate”?

Not “anyone who follows the same person.” You need **strong, observable signals**, otherwise you’ll false-positive whole friend groups.

#### Strong signals — high confidence

| Signal | Example | Why it’s strong |
| --- | --- | --- |
| **Same linked identity** | Same bio link, same website, same contact / handle pattern across platforms | User is declaring the link |
| **Coordinated timing** | 5 accounts post the same link / phrase within 2 minutes, repeatedly | Unlikely to be coincidence |
| **Shared content fingerprint** | Same image hash, same video, same unique typo / phrase | Content is copied, not just similar |
| **Interaction cluster** | Accounts constantly like / reply to / amplify only each other | Closed amplification loop |
| **Account recovery pattern** | New account appears 1 hour after old one is blocked, same bio, same follows | Classic alt / ban evasion |

#### Medium signals — useful, but not enough alone

| Signal | Example |
| --- | --- |
| Same display name pattern | `name_01`, `name_02`, `name_03` |
| Same profile photo / avatar | Same image, cropped differently |
| Same device / IP pattern | Only if platform gives you this — most don’t, and you shouldn’t try to infer it |
| Same follow graph | Follows the exact same 200 accounts |
| Same language / timezone + posting cadence | Weak alone, stronger in combination |

#### Weak signals — never use alone

- Follows the same celebrity
- Likes the same post once
- Same city in bio
- Same emoji in bio

**Rule of thumb:** Require **2+ medium signals OR 1 strong signal** to link accounts. Never link on 1 weak signal.

### 2. Associate sweep — how it works

A sweep is a **periodic job**, not something you run on every single event. Running it on every event is slow and noisy.

#### Sweep types

| Sweep type | When it runs | What it does |
| --- | --- | --- |
| **Inbound sweep** | When a new actor interacts with you | Check: who does this actor interact with? Who interacts with them? |
| **Cluster sweep** | Every 6–24 hours, or when a cluster hits a threshold | Re-score all members of a known cluster |
| **Post-incident sweep** | After a block / mute | Look for likely alts of the blocked account |
| **Outbound sweep** | Weekly | Find accounts that *you* follow / interact with that are now linked to a bad cluster — so you don’t accidentally trust them |

#### Sweep algorithm — simplified

```python
def sweep_for_associates(actor_id):
    candidates = find_candidates(actor_id)  # follows, interactors, same content, same bio link

    for candidate in candidates:
        score = 0
        reasons = []

        if same_bio_link(actor_id, candidate):
            score += 40; reasons.append("same_bio_link")
        if same_content_hash(actor_id, candidate, window="7d"):
            score += 30; reasons.append("same_content")
        if coordinated_timing(actor_id, candidate):
            score += 30; reasons.append("coordinated_timing")
        if same_handle_pattern(actor_id, candidate):
            score += 15; reasons.append("handle_pattern")
        if high_follow_overlap(actor_id, candidate):
            score += 15; reasons.append("follow_overlap")

        if score >= 50:
            link_associates(actor_id, candidate, score, reasons)
        elif score >= 30:
            mark_as_suspected_associate(actor_id, candidate, score, reasons)
        # <30: ignore, don't store
```

### 3. Cluster state machine — the big upgrade

Now you have two state machines that interact.

#### A. Account state (from before)

`CLEAN → WARNED → MUTED_24H → MUTED_7D → BLOCKED → APPEALED`

#### B. Cluster state (new)

```
        ┌──────────────┐
        │   SUSPECTED  │  ← 1-2 weak links, not confirmed
        └──────┬───────┘
               │ 2+ strong links OR coordinated violation
               ▼
        ┌──────────────┐
        │   CONFIRMED  │  ← treated as one actor for policy
        └──────┬───────┘
               │ member commits medium/high violation
               ▼
        ┌──────────────┐
        │  ON_WATCH    │  ← all members get stricter rules
        └──────┬───────┘
               │ member commits severe OR 2+ members violate in 24h
               ▼
        ┌──────────────┐
        │  QUARANTINED │  ← all members: hold + hide, require review
        └──────┬───────┘
               │ owner confirms / denies
               ▼
        ┌──────────────┐      ┌──────────────┐
        │   BLOCKED    │  OR  │   DISSOLVED  │
        └──────────────┘      └──────────────┘
```

| Cluster state | What it means for members |
| --- | --- |
| **SUSPECTED** | No action yet. Just log the link. |
| **CONFIRMED** | Members share strikes. 1 strike on any member = 1 strike on cluster. |
| **ON_WATCH** | Stricter thresholds: e.g. spam rule that normally needs 10 comments now needs 3. |
| **QUARANTINED** | All new content from members is held for review, not public. |
| **BLOCKED** | All members blocked, unless individually appealed. |
| **DISSOLVED** | Link was wrong. Unlink, clear cluster strikes, keep per-account history. |

### 4. Policy inheritance — “same policies” done safely

Don’t copy-paste the same punishment blindly. Use **inheritance with decay and caps**.

#### Inheritance rules

| Scenario | What happens to associates |
| --- | --- |
| Member gets a **warning** | Associates get **no action**, but cluster strike +1 |
| Member gets **muted 24h** | Associates get **stricter rules** for 24h, not an auto-mute |
| Member gets **muted 7d** | Associates get **held for review** for new DMs / comments |
| Member gets **blocked for spam/scam** | Associates get **quarantined** — held, not auto-blocked |
| Member gets **blocked for severe threat / doxxing** | Associates get **quarantined + human review** — never auto-block on association alone |
| Cluster hits **3 strikes in 7 days** | Whole cluster → **QUARANTINED** |
| Cluster hits **5 strikes in 7 days OR 1 severe** | Whole cluster → **BLOCKED** pending owner review |

Why not auto-block associates immediately? Because **association ≠ guilt**. A friend, fan, or family member can look like an associate. Quarantine is reversible. Auto-block is not.

#### Policy inheritance config

```yaml
cluster_policy:
  link_threshold: 50          # score to CONFIRM cluster
  suspected_threshold: 30     # score to mark SUSPECTED

  inheritance:
    warn:
      associate_action: none
      cluster_strike: +1

    mute_24h:
      associate_action: stricter_thresholds_24h
      cluster_strike: +1

    mute_7d:
      associate_action: hold_for_review
      cluster_strike: +2

    block_spam:
      associate_action: quarantine
      cluster_strike: +3

    block_severe:
      associate_action: quarantine + escalate_to_human
      cluster_strike: +5
      never_auto_block_associates: true

  decay:
    cluster_strike_half_life_days: 14
    associate_link_expires_days: 90  # if no new signal, unlink
```

### 5. Updated rules engine — now cluster-aware

Rules now check **three contexts**, in order:

1. **Actor** — this account’s history
2. **Cluster** — this cluster’s history
3. **Content** — this specific post / DM

New rule types:

| New rule | Example |
| --- | --- |
| **Cluster velocity** | Cluster posted 30 comments in 10 min across 5 accounts → rate-limit cluster |
| **Cluster spam** | 3+ members posted same link in 1 hour → hide all, quarantine cluster |
| **Alt evasion** | New account, linked to blocked cluster, first message is DM → hold + challenge |
| **Trust propagation** | If cluster has a trusted member (friend / mod), require *higher* score to quarantine |
| **Good behavior propagation** | Cluster with 90 days clean → cluster strikes decay faster |

Example cluster rules:

```yaml
rules:
    - id: cluster_spam_burst
    if:
      cluster.comments_in_10m >= 20
      cluster.unique_accounts >= 3
    then: quarantine_cluster + hide_all_new

    - id: alt_after_block
    if:
      actor.cluster_state == "QUARANTINED"
      actor.account_age_days < 3
      event_type == "dm_created"
    then: hold + challenge + notify_owner

    - id: trusted_cluster_protection
    if:
      actor.cluster_has_trusted_member == true
      cluster_score < 80
    then: require_human_review_before_quarantine
```

### 6. Updated decision flow

```
1. Event arrives
2. Load actor state + cluster state
3. If actor BLOCKED → drop
4. If cluster QUARANTINED → hold, don't auto-allow
5. Run rules:
      - Allowlist? → allow, even if cluster is on watch (individual trust wins)
      - Hard deny? → block actor + add cluster strike
      - Cluster rule? → apply cluster action
      - Actor rule? → apply actor action
6. Update both states:
      - Actor state: CLEAN → WARNED → MUTED...
      - Cluster state: CONFIRMED → ON_WATCH → QUARANTINED...
7. Apply inherited actions to associates (per inheritance table)
8. Log: actor, cluster_id, rule, reasons, scores, old/new states
9. Schedule: sweep if cluster strike threshold hit, decay timers, appeal deadlines
```

### 7. Appeal and correction — critical for associate systems

Associate systems *will* make mistakes. You need a correction loop:

- **Per-account appeal, not per-cluster appeal.** One member appealing should not unblock the whole cluster, and one bad member shouldn’t permanently taint a good member.
- **“I’m not with them” button.** If a user says “I don’t know that account,” dissolve that link, and lower the weight of that signal in future sweeps.
- **False-link feedback.** When you dissolve a cluster, log *which signal* was wrong. If “same avatar” keeps causing false links, lower its score.
- **Human review for quarantine → block.** Auto-quarantine is okay. Auto-block of a whole cluster should require owner confirmation.

### 8. Privacy and ethics guardrails

- **Only use data you can already see** — public posts, interactions with *your* account, links the user published. Don’t try to infer private IPs, devices, locations, or real identities.
- **Don’t publish cluster maps.** Never post “these 10 accounts are all the same person” publicly. That can become harassment / doxxing, even if you’re right.
- **Don’t sweep people who never interacted with you.** Only sweep actors who contacted you, commented on your posts, or were reported to you.
- **Expire links.** If there’s no new signal in 90 days, dissolve the link. People change groups.
- **For severe categories** — threats, doxxing, CSAM, self-harm — escalate to the platform / authorities, don’t try to “investigate” associates yourself.

### 9. Minimal data model

```json
{
  "account": {
    "account_id": "user_456",
    "state": "WARNED",
    "strikes": 1,
    "allowlisted": false,
    "cluster_ids": ["cluster_12"]
  },
  "cluster": {
    "cluster_id": "cluster_12",
    "state": "ON_WATCH",
    "members": ["user_456", "user_789", "user_101"],
    "link_score": 78,
    "link_reasons": ["same_bio_link", "coordinated_timing"],
    "strikes": 2,
    "created_at": "2026-12-10T00:00:00Z",
    "last_signal_at": "2026-12-18T00:00:00Z"
  },
  "case": {
    "case_id": "case_999",
    "actor_id": "user_456",
    "cluster_id": "cluster_12",
    "rule_id": "cluster_spam_burst",
    "decision": "quarantine_cluster",
    "confidence": 0.88
  }
}
```

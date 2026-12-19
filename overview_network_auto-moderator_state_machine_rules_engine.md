Here’s a clean way to think about it: **two separate systems working together**.

1. **Rules engine** — decides *what should happen* for a piece of content / interaction
2. **State machine** — tracks *where each case / user / conversation is* over time, so actions escalate, expire, and don’t get applied twice

That separation matters. If you mix them, you end up with spaghetti like “if user was warned 2 times and this is a DM and it’s Tuesday…” scattered everywhere.

### The mental model

```
Incoming event
  → Normalize it (post, comment, DM, mention, follow, report)
  → Rules engine: match rules → produce a decision
  → State machine: apply decision to the case / user state
  → Action executor: hide, warn, mute, block, hold for review, etc.
  → Log + feedback loop
```

### 1. What the bot watches — events

Every event should be normalized to the same shape, no matter the platform:

| Event type | Examples |
| --- | --- |
| **Content created** | Post, comment, reply, story, bio update |
| **Direct interaction** | DM, mention, tag, follow, friend request |
| **Engagement** | Like, reaction, share, quote |
| **Report** | User reports a post / account |
| **Account signal** | New account, no avatar, sudden follow burst |
| **Time signal** | Cooldown expired, appeal window closed, mute expired |

Normalized event:

```json
{
  "event_id": "evt_123",
  "event_type": "comment_created",
  "actor_id": "user_456",
  "target_id": "my_post_789",
  "content": "buy followers here!!!",
  "links": ["https://example.com"],
  "created_at": "2026-12-18T18:00:00Z",
  "context": {
    "is_dm": false,
    "is_first_interaction": true,
    "account_age_days": 2,
    "follower_count": 3
  }
}
```

### 2. Rules engine — the decision layer

A rule is:

**IF** `conditions` **AND** `state` **THEN** `decision` **WITH** `confidence / severity`

#### Rule types

| Rule type | What it does | Example |
| --- | --- | --- |
| **Keyword / phrase** | Match exact words, phrases, regex | Slurs, spam phrases, “DM for promo” |
| **Link / URL** | Match domains, shorteners, suspicious TLDs | Known scam domains, link shorteners in first DM |
| **Pattern / heuristic** | Match behavior, not just words | ALL CAPS + 5+ links + new account |
| **Reputation / account** | Match account signals | Account < 7 days + 0 posts + mass follows |
| **Rate / velocity** | Match frequency over time | 20 comments in 2 minutes |
| **Context** | Match where it happened | Stricter in DMs than in public comments |
| **Allowlist / safelist** | Always allow | Friends, mods, trusted creators |
| **Deny / blocklist** | Always block | Known scam accounts, banned domains |
| **ML / classifier** | Score-based, not binary | Toxicity score > 0.85 |

#### Example rules

| Rule ID | Condition | Decision | Severity |
| --- | --- | --- | --- |
| `R-001` | Content contains banned slur | Remove + warn | High |
| `R-002` | DM from non-follower + contains link + account < 7 days | Hold for review + auto-reply | Medium |
| `R-003` | Comment contains “buy followers” / “crypto giveaway” | Hide + mark as spam | Medium |
| `R-004` | User posts 10+ comments in 5 min | Rate-limit + cooldown | Low |
| `R-005` | Actor is on allowlist | Allow, skip other rules | — |
| `R-006` | Content matches self-harm keywords | Do NOT auto-delete; hold + show resources + escalate to human | Critical |

> For sensitive categories like self-harm, harassment, or threats, a personal bot should **never** be the final judge. Hold, hide from public view if needed, and escalate.

#### Rule evaluation order

This order prevents false positives:

1. **Allowlist** — trusted user? Stop, allow.
2. **Hard deny** — banned account / domain? Stop, block.
3. **Safety-critical** — self-harm, threats, doxxing? Escalate immediately.
4. **Spam / scam** — keyword, link, velocity.
5. **Toxicity / harassment** — classifier + context.
6. **Soft rules** — caps, duplicates, off-topic.
7. **Default** — allow.

Each rule returns:

```json
{
  "rule_id": "R-002",
  "decision": "hold_for_review",
  "severity": "medium",
  "confidence": 0.92,
  "actions": ["hide_from_public", "notify_owner", "auto_reply"],
  "reason": "First DM + link + new account"
}
```

If multiple rules fire, pick the **highest severity**, or combine actions if they don’t conflict.

### 3. State machine — the memory layer

The rules engine is stateless. The state machine remembers.

#### A. Per-user state machine

This is the core for a personal auto-moderator.

```
                ┌─────────────┐
   first offense│             │ appeal approved
  ─────────────▶│   WARNED    │─────────────┐
                └─────┬───────┘             │
                      │ 2nd offense         ▼
                      ▼              ┌─────────────┐
                ┌─────────────┐      │   CLEAN     │
                │  MUTED_24H  │─────▶│  (no record)│
                └─────┬───────┘      └─────────────┘
                      │ 3rd offense / severe
                      ▼
                ┌─────────────┐
                │  MUTED_7D   │
                └─────┬───────┘
                      │ 4th offense / severe
                      ▼
                ┌─────────────┐      ┌─────────────┐
                │   BLOCKED   │─────▶│  APPEALED   │
                └─────────────┘      └─────┬───────┘
                                           │ denied / approved
                                           ▼
                                    BLOCKED / CLEAN
```

States:

| State | Meaning | What the bot does |
| --- | --- | --- |
| **CLEAN** | No active strikes | Normal, no action |
| **WARNED** | 1 strike, warned | Log warning, allow but watch |
| **MUTED_24H** | Temporarily muted | Hide their comments / DMs, auto-reply with reason |
| **MUTED_7D** | Longer mute | Same, longer |
| **BLOCKED** | Blocked | Reject all interactions, no auto-reply |
| **APPEALED** | User appealed | Hold in review queue, freeze escalation |
| **SHADOW_REVIEW** | Suspicious but not proven | Content hidden from others, visible to owner only |

Transitions are triggered by:

- **Rule decision** — e.g. `warn`, `mute_24h`, `block`
- **Time** — mute expires → back to `WARNED` or `CLEAN`
- **Human action** — owner approves / denies appeal
- **Good behavior** — no offenses for 30 days → strike decays

#### B. Per-content / per-case state machine

One piece of content has its own lifecycle, separate from the user:

```
NEW → TRIAGED → [ALLOWED | HELD | HIDDEN] → REVIEWED → [RESTORED | REMOVED | ESCALATED]
```

| State | Meaning |
| --- | --- |
| **NEW** | Just arrived, not evaluated |
| **TRIAGED** | Rules engine ran |
| **ALLOWED** | Passed, visible |
| **HELD** | Awaiting owner review, not public |
| **HIDDEN** | Hidden from public, owner can still see |
| **REVIEWED** | Owner made a decision |
| **RESTORED** | Owner approved, visible again |
| **REMOVED** | Owner / bot removed it |
| **ESCALATED** | Sent to platform report / human mod |

#### C. Per-conversation state machine (DMs especially)

DMs need a different flow because context matters more:

```
NO_CONTACT → FIRST_MESSAGE → [TRUSTED | SUSPICIOUS | SPAM]
SUSPICIOUS → CHALLENGED → [TRUSTED | BLOCKED]
```

Example: first DM with a link → `SUSPICIOUS` → bot sends a challenge: “Are you a real person? Reply with why you’re messaging.” No reply in 24h → auto-archive. Reply that looks human → `TRUSTED`.

### 4. Putting it together — decision flow

```
1. Event arrives
2. Load user state: CLEAN / WARNED / MUTED / BLOCKED
3. If BLOCKED → drop, log, stop
4. If MUTED and not expired → hide, stop
5. Run rules engine in order: allowlist → deny → safety → spam → toxicity
6. If no rule fires → ALLOW, update last_seen
7. If rule fires → map decision + current state → next state
   Example: WARNED + medium spam → MUTED_24H
   Example: CLEAN + low spam → WARNED
   Example: Any state + severe threat → ESCALATED + HIDDEN
8. Execute actions
9. Log: event, rule, old_state, new_state, actions, confidence
10. Schedule timers: mute expiry, strike decay, appeal deadline
```

### 5. Action executor — what the bot can actually do

| Action | Use for | Risk |
| --- | --- | --- |
| **Allow** | Clean content | Low |
| **Hide** | Spam, borderline | Low — reversible |
| **Hold for review** | Uncertain, medium severity | Low — owner decides |
| **Warn** | First offense, low severity | Low |
| **Rate-limit / cooldown** | Spam bursts | Low |
| **Mute** | Repeat offenses | Medium — needs expiry |
| **Block** | Severe / repeat | High — needs appeal path |
| **Auto-reply** | Explain why, give appeal link | Low if templated |
| **Report to platform** | Threats, CSAM, severe harassment | Must go to platform, not just bot |
| **Notify owner** | Anything held / escalated | Low |

### 6. Rules engine config — a practical starter set for a personal bot

```yaml
rules:
    - id: allow_friends
    priority: 1
    if:
      actor_in: allowlist
    then: allow

    - id: block_known_scam_domain
    priority: 2
    if:
      links_contain: ["scam-domain.example", "bit.ly"]
      context.is_first_interaction: true
    then: hide + mark_spam

    - id: first_dm_with_link
    priority: 3
    if:
      event_type: dm_created
      context.is_first_interaction: true
      links_count: ">= 1"
    then: hold_for_review + auto_reply

    - id: spam_phrase
    priority: 4
    if:
      content_matches: ["buy followers", "crypto giveaway", "DM me for promo"]
    then: hide + warn

    - id: velocity_spam
    priority: 5
    if:
      comments_in_5m: ">= 10"
    then: mute_24h + cooldown

    - id: self_harm_keywords
    priority: 0  # highest
    if:
      content_matches: ["self-harm keywords list"]
    then: hold + escalate_to_human + show_resources
    # Never auto-delete, never auto-reply with judgment
```

### 7. Safety, fairness, and failure modes

- **Always log the reason.** “Removed by R-003” is debuggable. “Removed by AI” is not.
- **Prefer reversible actions.** Hide > delete. Mute > block. Hold > auto-ban.
- **Strike decay.** A 2-year-old warning shouldn’t count the same as yesterday’s.
- **Appeal path.** Every block / mute should have a way to appeal, even if it’s just “reply to this DM.”
- **Human-in-the-loop for high severity.** Threats, doxxing, self-harm, and suspected CSAM should escalate to the platform / a human, not be decided by a personal bot.
- **No secret rules.** If you run this for a community, publish the rules. People follow rules they can see.
- **Test with false positives.** Run in “shadow mode” first: log what *would* happen, don’t act, and check how many good posts would have been hidden.

### 8. Minimal implementation sketch

```python
def handle_event(event):
    user_state = load_user_state(event.actor_id)
    content_state = new_content_state(event)

    if user_state == "BLOCKED":
        log(event, "blocked_user")
        return

    decision = rules_engine.evaluate(event, user_state)

    if decision is None:
        allow(event)
        return

    next_state = transition(user_state, decision)
    save_user_state(event.actor_id, next_state)
    execute(decision.actions, event, decision.reason)
    log(event, decision, user_state, next_state)
```

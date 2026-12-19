## Observability & Debugging Template — *How do we know what's happening, and how do we find it when it breaks?*

### Part 0: The System in One Sentence

**Fill in:**

> This system must be observable for **[actors / operators / users]**, where **[actors]** need to answer **[questions]** about **[objects / operations]** in **[time]** when **[something breaks]**.

**Examples:**
- *Knowledgebase:* Must be observable for **users + operators**, where **users** need to answer **"Where did my edit go? Why is this note showing old version?"** about **notes** in **<5 minutes** when **sync fails or conflict happens**.
- *Network:* Must be observable for **operators**, where **operators** need to answer **"Why is traffic going via Peer B, not Peer A? Why is this route dropped?"** about **routes / packets** in **<5 minutes** when **BGP flaps or link fails**.
- *Database:* Must be observable for **operators + developers**, where **operators** need to answer **"Why is this write slow? Why is replica lagging?"** about **writes / rows** in **<5 minutes** when **replica lags or primary fails**.
- *Config:* Must be observable for **operators**, where **operators** need to answer **"Why did this config apply? Who changed it? What was it before?"** about **configs** in **<5 minutes** when **config breaks device**.

**Check:** If you can't list the top 3 questions your users / operators will ask when it breaks, you don't have observability — you have logs.

---

### Part 1: The Three Questions — *What must we be able to answer?*

Every observability system must answer 3 questions, for any object, at any time.

| # | Question | What It Means | Example in Knowledgebase | Example in Network |
| --- | --- | --- | --- | --- |
| 1.1 | **"What is the current state?"** | What is the current version, where is it, who has it? | "Note X is at version {P:6, L:7}, on Phone, Laptop, Central, showing Laptop version" | "Prefix P is via Next-Hop A, in FIB, on Router R" |
| 1.2 | **"Why is it in this state?"** | Why did we pick this version / path? What were the candidates, cost, policy, tie-breaker? | "Laptop version wins because it dominates Phone version (v7 > v5), policy allowed it" | "Peer A wins because LocalPref 200 > 100, policy allowed it" |
| 1.3 | **"What happened to it?"** | What is the history? What operations happened, in order, with what result? | "Note created by Phone, edited by Laptop, deleted by Phone (concurrent), forked to Note Y, merged back" | "Route advertised by Peer A, withdrawn by Peer A, re-advertised by Peer B, best-path switched" |

**Fill in Your Three Questions:**

- **What is the current state?** [How do you answer? What tool / query?]
- **Why is it in this state?** [How do you answer? What log / decision record?]
- **What happened to it?** [How do you answer? What trace / history?]

**Rule:** If you can't answer all three in <5 minutes for any object, your observability is broken. The 5-minute rule is the test: User says "My note disappeared." Can you find it in 5 minutes? If not, fix observability before you fix anything else.

---

### Part 2: Metrics — *What do we count?*

Metrics are numbers over time. They tell you *what* is happening, not *why*.

| Metric Category | What to Count | Example in Knowledgebase | Example in Network | Alert Threshold |
| --- | --- | --- | --- | --- |
| **Throughput** | Operations per second | Syncs/sec, Edits/sec, Reads/sec | Packets/sec, BGP UPDATEs/sec, Writes/sec | Drop in throughput = failure |
| **Latency** | p50, p95, p99 latency | Sync latency, Read latency, Merge latency | Forwarding latency, BGP convergence latency, Write latency | p99 > budget = degradation |
| **Error Rate** | Errors / total, by reason | Sync failures by reason, Merge failures | Drops by reason, BGP session failures | Error rate > 1% = alert |
| **Saturation** | Resource usage | CPU, Memory, Disk, Queue depth, Bandwidth | CPU, FIB usage, Link utilization, Queue depth | > 80% = warn, > 95% = critical |
| **State** | How much state? | Number of notes, versions, tombstones, forks | Number of routes, FIB entries, VRFs | Growth rate spike = leak |
| **Consistency** | Divergence, conflicts, forks | Fork rate, Merge rate, Divergence rate | Route flaps, BGP flaps, Path changes | Fork rate spike = conflict storm |
| **Trust** | Auth failures, validation failures | Signature failures, Auth failures | RPKI failures, Auth failures | Spike = attack or bug |

**Fill in Metric Table:**

| Metric Name | What It Counts | Unit | p50 / p95 / p99? | Alert Threshold | Dashboard? |
| --- | --- | --- | --- | --- | --- |
| Example: `sync_latency` | Time from edit to sync to all devices | ms | p50 500ms, p95 1500ms, p99 2000ms | p99 > 2000ms = alert | Yes, Sync Dashboard |
| Example: `fork_rate` | Forks per hour | forks/hour | N/A | >10/hour = alert | Yes, Consistency Dashboard |
| Example: `drop_rate_by_reason` | Drops per hour, by reason | drops/hour | N/A | `policy_deny` >100/hour = alert | Yes, Execution Dashboard |
| Example: `queue_depth` | Queue depth per device | entries | p95 <100 | >1000 = alert | Yes, Execution Dashboard |
| Example: `version_divergence` | Number of diverged objects | objects | N/A | >100 = alert | Yes, Consistency Dashboard |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

**Rules:**
1.  **Count by reason.** Never count only "drops." Count `drop: policy_deny`, `drop: no_route`, `drop: queue_full`, `drop: validate_fail`. If you only count "drops," you can't debug. "Drops are up" is not debuggable. "Drops due to `policy_deny` for prefix X are up" is debuggable.
2.  **Count by namespace.** Never count only global. Count per vault, per VRF, per tenant. If one vault has a sync storm, global metric will hide it. Per-namespace metric will show it.
3.  **Latency must be p50, p95, p99.** Average latency hides outliers. p99 tells you what the worst user experiences. If p50 is 100ms but p99 is 10s, 1% of users are suffering.
4.  **Metrics must have a budget.** Every metric must have a target: "Sync latency p99 <2s." If you don't have a budget, you don't know if you're meeting it.
5.  **Metrics must be cheap.** If metrics cost more than the system, they will be turned off. Use sampling for high-rate metrics (e.g., sample 1% of packets).

**Check:** List your top 10 metrics. Can you show them on a dashboard? If not, you don't have metrics — you have ideas.

---

### Part 3: Logs — *What do we write down?*

Logs are events. They tell you *what happened*, with context.

| # | Question | Your Answer |
| --- | --- | --- |
| 3.1 | **What do you log?** | Example: `Every Fork, Replace, Delete, Namespace creation, Leak, Policy deny, Auth failure, GC, Merge` — Must log every state transition, every decision, every failure. |
| 3.2 | **What is the Log Format?** | Example: `Structured JSON: {timestamp, actor, operation, object_id, namespace, version, decision, reason, policy_version, trace_id}` — Must be structured, not free text. Free text is not queryable. |
| 3.3 | **What is the Log Level?** | Example: `DEBUG: Every sync packet, INFO: Every decision, WARN: Every retry / degraded, ERROR: Every drop / failure, CRITICAL: Every Byzantine / auth failure` |
| 3.4 | **What is the Log Retention?** | Example: `INFO: 90 days, DEBUG: 7 days, Audit: 1 year (or forever, with hash only)` |
| 3.5 | **What is the Log Volume?** | Example: `100 logs/sec, 10GB/day` — Must be bounded. If log volume is unbounded, disk will fill. |
| 3.6 | **What is the Log Correlation?** How do you correlate logs for same object / operation? | Example: `Trace ID = object ID + version, or Request ID = sync ID` — Every log for same operation must have same Trace ID. |

**Log Taxonomy — What Must Be Logged:**

| Log Type | What to Log | Why? | Example |
| --- | --- | --- | --- |
| **Decision Log** | Candidates, Cost, Policy, Tie-breaker, Selected, Reason | To answer "Why did you pick this?" | `Decision: note X, candidates [P:6, L:7], cost [L wins], policy [allowed], selected [L:7], reason [dominates]` |
| **Transition Log** | From state, To state, Trigger, Actor, Version | To answer "What happened to it?" | `Transition: note X, ACTIVE → TOMBSTONED, Delete, Phone, version {P:7}` |
| **Fork Log** | Original ID, Fork ID, Reason, Provenance | To answer "Why are there two?" | `Fork: original X, fork Y, reason Delete_vs_Edit, provenance {forked_from: X, version: P:6}` |
| **Replace Log** | Old value, New value, Replaces vector, Actor | To answer "What was discarded?" | `Replace: note X, old [text A], new [text B], replaces_vector {P:6}, actor Laptop` |
| **Drop Log** | Input, Reason, Policy, Actor | To answer "Where did it go?" | `Drop: sync packet for note X, reason policy_deny, policy #private, actor Central` |
| **Auth Log** | Actor, Operation, Object, Result, Reason | To answer "Who did what?" | `Auth: Phone, Edit, note X, Denied, reason not in vault` |
| **GC Log** | Object ID, State, Reason, Retention | To answer "Where did it go?" | `GC: note X, TOMBSTONED → GC, retention 30 days passed, actor System` |
| **Failure Log** | Failure type, Detection, Isolation, Recovery | To answer "What broke?" | `Failure: Central down, detection heartbeat timeout 30s, isolation per-vault queue, recovery pull+push` |

**Your Logs:** List what you log for each type.

**Rules:**
1.  **Logs must be structured.** JSON, not free text. Free text cannot be queried. Structured logs can be filtered: `object_id = X`, `reason = policy_deny`, `actor = Phone`.
2.  **Logs must have Trace ID.** Every log for same operation must have same Trace ID. Without Trace ID, you can't correlate logs across actors. Trace ID = `object_id + operation_id` or `request_id`.
3.  **Logs must include decision context.** Every decision log must include: Candidates, Cost, Policy, Tie-breaker, Result, Reason. If you only log "Selected L:7," you can't debug why.
4.  **Logs must be append-only.** Never delete or mutate logs. If you need to delete for privacy, log the deletion: "Log entry deleted per GDPR, hash = ..."
5.  **Drops must be logged.** Every Drop must be logged with reason. If you don't log Drops, you can't debug "Where did my edit go?" The answer is always "It was dropped, but we didn't log it."

**Check:** Take one object and try to reconstruct its history from logs. Can you? If not, your logs are incomplete.

---

### Part 4: Traces — *How do we follow one object through the system?*

Trace is the story of one object / one operation, from start to finish, across all actors.

| # | Question | Your Answer |
| --- | --- | --- |
| 4.1 | **What is a Trace?** | Example: `Trace for note X: Created by Phone, synced to Central, edited by Laptop, forked to Y, merged back` |
| 4.2 | **What is the Trace ID?** | Example: `Trace ID = object_id + operation_id`, `Trace ID = sync_id`, `Trace ID = request_id` |
| 4.3 | **What is in a Trace?** | Example: `All logs, metrics, decisions for that object / operation, in order, with timestamps` |
| 4.4 | **How long is a Trace kept?** | Example: `Traces for active objects: forever. Traces for GC'd objects: 90 days.` |
| 4.5 | **Can you visualize a Trace?** | Example: `Timeline view: Phone edit → Central relay → Laptop merge → Fork → Resolve` |

**Trace Taxonomy:**

| Trace Type | What It Follows | Example |
| --- | --- | --- |
| **Object Trace** | One object through its life | Note X from creation to GC |
| **Operation Trace** | One operation through system | Sync packet from Phone to Central to Laptop |
| **Request Trace** | One user request through system | User opens app → fetches notes → syncs → displays |
| **Decision Trace** | One decision, with candidates, cost, policy | Why did we pick Laptop version for Note X? |

**Your Traces:** List trace types you support.

**Rules:**
1.  **Trace must be end-to-end.** It must follow object across actors, not just within one actor. If Phone's log says "Sent to Central" and Central's log says "Received from Phone" but they have different Trace IDs, you can't correlate.
2.  **Trace must be sampled for high rate.** If you have 10M packets/sec, you can't trace all. Sample 1% or 0.1%. But for low-rate operations (sync, config), trace 100%.
3.  **Trace must be queryable.** You must be able to query: `trace_id = X` and get all logs, metrics, decisions for that trace, in order.

**Example — Knowledgebase:** User says "My edit disappeared." Operator queries `object_id = note X`. Gets trace: `Created by Phone at 10:00, Edited by Laptop at 10:05 (version L:7), Deleted by Phone at 10:06 (concurrent, version P:7), Forked to note Y at 10:06, Reason Delete_vs_Edit, Fork Y contains Laptop's edit, Original X is tombstoned`. Operator can answer in 2 minutes: "Your edit was forked to Note Y because you deleted the note on Phone while editing on Laptop."

---

### Part 5: Dashboards — *What do we look at?*

Dashboards are for humans. They must show health at a glance, and allow drill-down.

**The 4 Golden Dashboards:**

| Dashboard | What It Shows | Who Uses It? | Key Metrics |
| --- | --- | --- | --- |
| **Health / Overview** | Is system healthy? | Operator, on-call | Throughput, Latency p99, Error rate, Saturation, Fork rate |
| **Consistency / Fork / Replace** | Are we merging correctly? Are we losing work? | Operator, Developer | Fork rate, Merge rate, Replace rate, Divergence rate, Tombstone count |
| **Topology / Sync** | Is sync working? Are actors connected? | Operator, User | Sync latency, Queue depth, Connected actors, Partitioned actors, Discovery latency |
| **Execution / Forwarding** | Is execution fast? Are we dropping? | Operator, Developer | Forwarded/sec, Drops by reason, Lookup miss rate, Queue depth, Retry rate |
| **Trust / Security** | Are we under attack? Are we leaking? | Operator, Security | Auth failures, Signature failures, Policy denies, Quarantine count, Rate limit triggers |
| **Scale / Cost** | Are we scaling? Are we within budget? | Operator, Manager | State size, Chatter, Cost per user, Hotspots, Shard utilization |
| **Failure / Partition** | What is broken? What is degraded? | Operator, On-call | Failed actors, Partitioned actors, Recovery time, Degraded mode count |

**Fill in Dashboards:**

| Dashboard Name | Audience | Key Metrics (Top 5) | Alert On |
| --- | --- | --- | --- |
| Example: `Health` | On-call | Sync latency p99, Error rate, Queue depth, CPU, Fork rate | Any metric > threshold |
| Example: `Consistency` | Developer | Fork rate, Merge rate, Divergence, Tombstone count, Replace rate | Fork rate spike |
|  |  |  |  |
|  |  |  |  |

**Rules:**
1.  **Dashboard must have a budget.** Every metric on dashboard must have a target: "Sync latency p99 <2s." If it's green, it's within budget. If red, it's over budget. If you don't have a budget, dashboard is just numbers.
2.  **Dashboard must allow drill-down.** From "Fork rate is high" to "Fork rate for vault X is high" to "Forks for note Y are due to Delete_vs_Edit." Drill-down is from global → per-namespace → per-object.
3.  **Dashboard must be for humans, not machines.** Don't show 100 metrics on one dashboard. Show top 5, with drill-down for details. Humans can't process 100 metrics at a glance.

---

### Part 6: Alerts — *When do we wake someone up?*

Alerts are for when human intervention is needed. If you alert too much, humans will ignore alerts. If you alert too little, you will miss outages.

| # | Question | Your Answer |
| --- | --- | --- |
| 6.1 | **What is an Alert?** | Example: `Fork rate >10/hour`, `Sync latency p99 >2s for 5 min`, `Central down for >30s`, `Auth failures >100/min` |
| 6.2 | **What is the Alert Severity?** | Choose: **P0 (Page, wake up)** / **P1 (Ticket, fix today)** / **P2 (Ticket, fix this week)** / **P3 (Log, no action)** |
| 6.3 | **What is the Alert Threshold?** | Example: `P0: Central down, P1: Fork rate spike, P2: Queue depth high` |
| 6.4 | **What is the Alert Duration?** How long must condition persist before alerting? | Example: `Alert if p99 >2s for 5 min, not for 1s spike` — Must have duration, else you alert on transient spikes. |
| 6.5 | **What is the Alert Runbook?** What should operator do when alert fires? | Example: `Runbook: "If Fork rate spike, check vault X, check sync storm, check if user is editing same note on two devices"` — Every alert must have a runbook. If no runbook, it's not an alert, it's noise. |
| 6.6 | **What is the Alert Fatigue?** How many alerts per day is acceptable? | Example: `<5 alerts/day, if more, tune thresholds` — If you have 100 alerts/day, humans will ignore them. |

**Alert Taxonomy:**

| Alert Type | Severity | Example | Runbook |
| --- | --- | --- | --- |
| **Availability** | P0 | Central down, Primary down, All replicas down | Failover to backup, page on-call |
| **Latency** | P1 | Sync latency p99 >2s for 5 min, Forwarding latency >1ms | Check queue, check hotspot, scale up |
| **Error Rate** | P1 | Drop rate >1%, Sync failure rate >1% | Check drop reason, check policy, check validation |
| **Consistency** | P1 | Fork rate >10/hour, Divergence >100 objects | Check sync storm, check partition, check conflict |
| **Security** | P0 | Auth failures >100/min, Signature failures >10/min | Quarantine actor, check attack, page security |
| **Saturation** | P1 | Disk >90%, Queue depth >1000, FIB >90% | Scale up, GC, archive, add shard |
| **Cost** | P2 | Cost per user > \$0.20/month, Bandwidth > budget | Optimize delta, coalescing, caching |

**Your Alerts:** List top 10 alerts with severity, threshold, duration, runbook.

**Rules:**
1.  **Every alert must have a runbook.** If you don't know what to do when alert fires, it's not an alert — it's noise. Write runbook before you create alert.
2.  **Alerts must be actionable.** If alert fires and operator can do nothing (e.g., "User edited note"), it's not an alert — it's a log. Alert only if operator can act.
3.  **Alerts must have duration.** Don't alert on 1s spike. Alert if condition persists for 5 min. Transient spikes are normal.
4.  **P0 must be rare.** If P0 fires daily, it's not P0 — it's P1. P0 should fire <1/month. If it fires more, your system is unstable or your threshold is too low.

---

### Part 7: Debugging — *How do we find the bug?*

Debugging is the workflow for when something breaks. It must be repeatable.

**The 5-Minute Debugging Workflow:**

```
User / Operator reports: "My note disappeared" / "Traffic is going wrong way" / "Write is slow"
  ↓
[1] IDENTIFY OBJECT
    - What is the object ID? (note_id, prefix, row_id)
    - What is the namespace? (vault_id, VRF, tenant)
    - What is the trace ID? (sync_id, request_id)
  ↓
[2] GET CURRENT STATE
    - Query: What is current state? (Version, Location, Status)
    - Dashboard: Is system healthy? (Latency, Error rate, Fork rate)
  ↓
[3] GET HISTORY / TRACE
    - Query trace for object: All transitions, decisions, forks, merges, in order
    - Log: Filter by object_id, trace_id, in time range
  ↓
[4] ANSWER THREE QUESTIONS
    - What is current state? (From [2])
    - Why is it in this state? (From decision log in [3])
    - What happened to it? (From transition log in [3])
  ↓
[5] FIX
    - If bug: Fix code, add test, add metric / log / alert to prevent recurrence
    - If user error: Explain, show fork / history, help user recover
    - If policy: Change policy, re-run decision
```

**Fill in Debugging Tools:**

| Tool | What It Does | How to Use It | Example |
| --- | --- | --- | --- |
| **Object Query** | Get current state of object | `query object_id = X` | `GET /notes/X` → version, location, status |
| **Trace Query** | Get trace for object / operation | `trace_id = Y` | `GET /traces/Y` → timeline |
| **Log Query** | Search logs by object, actor, reason, time | `log search: object_id=X, reason=policy_deny` | `logs: object_id=X, time=[10:00, 10:10]` |
| **Decision Replay** | Replay decision with same candidates + policy | `replay decision_id = Z` | `replay: candidates [P:6, L:7], policy v2 → selected L:7` |
| **Metric Drill-Down** | Drill from global to per-namespace to per-object | `dashboard → vault X → note Y` | `Fork rate → vault Work → note "Team Plan"` |
| **Diff / History** | Show diff between versions | `diff version A vs. B` | `diff note X v6 vs. v7 → changed paragraph 2` |

**Debugging Checklist — For Every Bug:**

| # | Question | Your Answer |
| --- | --- | --- |
| 7.1 | **Can you find the object in <1 min?** | If not, you need better object query / index. |
| 7.2 | **Can you get its trace in <2 min?** | If not, you need better trace ID / log correlation. |
| 7.3 | **Can you answer "Why did you pick this?" in <5 min?** | If not, you need better decision logs. |
| 7.4 | **Can you replay the decision?** | If not, your decision is not deterministic / not logged. |
| 7.5 | **Can you show the diff?** | If not, you need version history + diff. |
| 7.6 | **Can you fix without guessing?** | If you are guessing, your observability is incomplete. |

**Rules:**
1.  **Debugging must be <5 minutes.** If it takes >5 minutes to answer "Where did my edit go?", your observability is broken. Fix observability first.
2.  **Debugging must not require code.** Operator should be able to debug via dashboard / query / trace, not by reading code. If you need to read code to debug, you need better logs.
3.  **Every bug must add observability.** When you fix a bug, add a metric, log, or alert that would have caught it earlier. If you fix bug without adding observability, same bug will happen again and you won't know.

---

### Part 8: The One-Page Summary

**My Observability & Debugging:**

- **Three Questions:** [How do you answer What / Why / What happened?]
- **Metrics:** [Top 5 metrics, with budgets, with dashboards]
- **Logs:** [What you log, format (structured JSON), retention, Trace ID]
- **Traces:** [Trace ID, What is traced, How long kept]
- **Dashboards:** [Health, Consistency, Topology, Execution, Trust, Scale, Failure — Audience, Key metrics]
- **Alerts:** [Top 10 alerts, severity, threshold, duration, runbook]
- **Debugging:** [5-minute workflow, tools: Object Query, Trace Query, Log Query, Decision Replay, Diff]
- **Guarantee:** [What do we never do? Example: "We never drop without logging reason. We never make a decision without logging candidates + cost + policy. We never have a bug without adding observability."]

**Example — Knowledgebase:**
- Three Questions: Object query for What, Decision log for Why, Trace for What happened — all in <5 min.
- Metrics: Sync latency p99 <2s, Fork rate <1/hour, Drop rate <0.1%, Queue depth <1000, Divergence <10. Dashboards: Health, Consistency, Sync.
- Logs: Structured JSON, Trace ID = object_id + sync_id, Retention INFO 90 days, Audit 1 year. Log every Fork, Replace, Delete, Drop, Decision, Auth.
- Traces: Object trace for note, Operation trace for sync, Decision trace for selection. Kept 90 days.
- Dashboards: Health (on-call), Consistency (developer), Sync (operator), Trust (security).
- Alerts: P0 Central down, P1 Fork rate spike, P1 Sync latency >2s for 5 min, P0 Auth failures >100/min, P1 Disk >90%.
- Debugging: 5-min workflow: Identify object → Get state → Get trace → Answer three questions → Fix + Add observability.
- Guarantee: We never drop without logging reason. We never decide without logging candidates. We never fix a bug without adding observability.

**Example — Network:**
- Three Questions: FIB query for What, BGP decision log for Why, BGP trace for What happened.
- Metrics: Forwarding latency <1ms, BGP convergence <30s, Drop rate by reason <0.1%, FIB usage <90%, Route flaps <10/hour.
- Logs: Structured JSON, Trace ID = prefix + BGP session, Retention 90 days. Log every BGP UPDATE, Withdraw, Best-path change, Drop.
- Traces: Prefix trace, BGP session trace, Best-path decision trace.
- Dashboards: Health, BGP, Forwarding, Trust.
- Alerts: P0 Link down, P1 BGP flap, P1 Drop rate spike, P0 RPKI failure spike.
- Debugging: 5-min workflow: Identify prefix → Get FIB → Get BGP trace → Answer three questions.
- Guarantee: We never drop without logging reason. We never change best-path without logging candidates.

---

## How To Use This With The Other Templates

This is the final template. It ties all the others together:

- **Lifecycle** → Observability: Can you trace an object through its lifecycle states?
- **Topology** → Observability: Can you show which actors know about an object, and how stale they are?
- **Consistency** → Observability: Can you show forks, merges, replaces, and why they happened?
- **Decision** → Observability: Can you replay a decision and explain why it picked X?
- **Execution** → Observability: Can you count drops by reason, and trace a packet / sync through lookup → action?
- **Failure** → Observability: Can you detect failure, show degraded mode, and show recovery?
- **Trust** → Observability: Can you audit who did what, and detect forgery?
- **Scale** → Observability: Can you show state size, chatter, cost, and hotspots?

**Workflow:**
1. For each template, ask: "How do I observe this?" 
   - Lifecycle: State machine — can I see current state?
   - Topology: Knowledge — can I see what each actor knows?
   - Consistency: Fork/Replace — can I see forks and why?
   - Decision: Cost/Policy — can I see decision log?
   - Execution: Lookup/Action — can I see drops by reason?
   - Failure: Detection — can I see failures and recovery?
   - Trust: Auth/Authz — can I audit who did what?
   - Scale: State/Chatter — can I see growth and hotspots?
2. If you can't observe it, you don't have it. Add metric, log, trace, dashboard, alert.

**Audit:** Take an existing system and try the 5-minute debugging workflow for a real bug. If it takes >5 minutes, fix observability before you fix the bug.

---

## The Full Library — Complete

You now have all 9 templates:

1.  **Lifecycle** — What states can an object be in?
2.  **Consistency / Fork / Replace** — What happens on concurrent moves?
3.  **Topology & Knowledge** — What does each actor know?
4.  **Decision & Policy** — Which candidate do we pick, and who says no?
5.  **Execution & Forwarding** — How do we execute that pick fast?
6.  **Failure & Partition** — What breaks, and how do we heal?
7.  **Trust & Security** — Who do we believe, what can they do?
8.  **Scale & Cost** — What happens at 10x?
9.  **Observability & Debugging** — How do we know what's happening?

**How to use them for a new system:**
1. Fill in Lifecycle first.
2. Then Consistency, Topology, Decision, Execution — in that order.
3. Then Failure, Trust, Scale.
4. Then Observability last — it will show you what you missed in the first 8.

**How to use them for an existing system:**
Pick one template, fill it in as an audit. Where you write "We don't know" or "We do Blind Replace" or "We don't log Drops," that's your bug list. Fix those first.

---

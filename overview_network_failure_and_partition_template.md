## Failure & Partition Template — *What breaks, and what do we do?*

### Part 0: The System in One Sentence

**Fill in:**

> This system must survive **[failures]**, where **[actors]** can **[fail in these ways]**, and the system must **[degraded behavior]** while **[recovery]**.

**Examples:**
- *Knowledgebase:* Must survive **device offline, central down, sync storm, clock skew**, where **devices can go offline for days, central can be unreachable**, and the system must **keep working offline, queue edits, merge on heal** while **central recovers and re-syncs**.
- *Network:* Must survive **link down, router crash, partition, BGP flap**, where **routers can lose peers, links can flap**, and the system must **keep forwarding with stale routes, failover to backup** while **BGP re-converges**.
- *Database:* Must survive **replica crash, primary crash, partition, disk full**, where **replicas can lag, primary can die**, and the system must **serve stale reads, block writes if CP, queue if AP** while **electing new primary and replaying log**.

**Check:** If your sentence says "must never fail," you are lying. Everything fails. Write down what fails, and what you do when it does.

---

### Part 1: Failure Taxonomy — *What can break?*

There are only 6 kinds of failures. Every system has all 6, in different proportions.

| Failure Kind | Definition | Example in Knowledgebase | Example in Network | Example in Database |
| --- | --- | --- | --- | --- |
| **Crash** | Actor stops, loses volatile state, restarts with durable state | Phone battery dies, app crashes | Router crashes, reboots | Replica crashes, restarts |
| **Omission** | Actor is alive, but message is lost, delayed, or never sent | Sync packet lost, device offline | BGP UPDATE lost, link flaps | Write not replicated to replica |
| **Timing** | Actor is slow, clock is skewed, timeout is wrong | Phone sync is slow, clock is 5 min ahead | BGP hold timer expires early | Replica lag > 10s |
| **Byzantine** | Actor is alive, but sends wrong / malicious data | Device sends forged edit for another device | Router advertises false route | Replica sends corrupted write |
| **Partition** | Network splits, actors can't talk, both sides keep working | Phone offline, laptop online | Network split into two halves | Datacenter partition |
| **Resource Exhaustion** | Actor runs out of disk, memory, CPU, bandwidth, quota | Phone storage full, central disk full | Router FIB full, link congested | Disk full, connection pool exhausted |

**Fill in Failure Table:**

| Failure | How Does It Manifest in Your System? | How Often? | How Severe? |
| --- | --- | --- | --- |
| Crash |  |  |  |
| Omission |  |  |  |
| Timing / Clock Skew |  |  |  |
| Byzantine / Forgery |  |  |  |
| Partition |  |  |  |
| Resource Exhaustion |  |  |  |

**Rules:**
1.  **Crash is not Partition.** Crash = actor is down, no one can talk to it. Partition = actor is up, but can't talk to *some* actors. If you treat them the same, you will make wrong decisions. Example: If phone crashes, you don't need to merge. If phone is partitioned (offline but editing), you *do* need to merge on heal.
2.  **Omission is normal.** Messages *will* be lost. Design for at-least-once + idempotency, not exactly-once. If you assume no loss, you will have silent data loss.
3.  **Byzantine must be assumed.** Even if you trust all actors today, a bug can make an actor Byzantine. A buggy device that sends malformed edits is Byzantine. You need signature / validation / quarantine.

---

### Part 2: Detection — *How do we know something broke?*

You can't handle a failure you can't detect.

| # | Question | Your Answer |
| --- | --- | --- |
| 2.1 | **How do you detect Crash?** | Example: `Heartbeat timeout: 3 missed heartbeats (30s) = crash`, `BFD 300ms`, `Health check` |
| 2.2 | **How do you detect Omission?** | Example: `Sequence gap: expected version 7, got 9 → missing 8`, `Ack timeout`, `Hash mismatch` |
| 2.3 | **How do you detect Timing / Clock Skew?** | Example: `Version vector vs. timestamp mismatch`, `NTP offset > 1s = alert`, `Heartbeat jitter` |
| 2.4 | **How do you detect Byzantine?** | Example: `Signature verification fails`, `RPKI fails`, `Content hash mismatch`, `Invariant violated` |
| 2.5 | **How do you detect Partition?** | Example: `Central unreachable for 30s`, `No gossip from peers for 30s`, `Quorum lost` |
| 2.6 | **How do you detect Resource Exhaustion?** | Example: `Disk > 90% = alert, > 95% = stop writes`, `Queue depth > 1000 = alert`, `FIB > 90% = alert` |
| 2.7 | **What is the Detection Latency?** How long from failure to detection? | Example: `Crash: 30s (3 heartbeats)`, `Partition: 30s`, `Byzantine: immediate on signature check` — Must have a bound. If detection is unbounded, you have no failure handling. |
| 2.8 | **Who Detects?** Who is responsible for detecting each failure? | Example: `Central detects device crash`, `Peer detects peer crash`, `Device detects central crash` |

**Detection Taxonomy:**

| Detection | How It Works | Latency | Cost |
| --- | --- | --- | --- |
| **Heartbeat** | Actor sends "I'm alive" periodically, peer checks | 3x interval | O(N) messages, constant |
| **Timeout** | Actor waits for response, if no response in T, assume failure | T | O(1) per operation |
| **Ack** | Actor expects ack for message, if no ack, retry | Ack timeout | O(1) per message |
| **Sequence Gap** | Actor expects sequence 1,2,3... if it gets 1,3 → gap = loss | Immediate on next message | O(1) |
| **Hash / Signature** | Actor verifies hash / signature, if fails → Byzantine | Immediate | O(1) per message, CPU cost |
| **Quorum** | Actor checks if majority is reachable, if not → partitioned | Quorum check latency | O(N) |
| **Audit / Invariant** | Actor checks invariant (e.g., ID never reused), if violated → bug | On check | O(N) per audit |

**Your Detection:** [Heartbeat / Timeout / Ack / Sequence Gap / Hash / Quorum] for each failure type.

**Rules:**
1.  **Detection must have a timeout.** If you wait forever for a response, you will hang. Every wait must have a timeout, and timeout must trigger a decision (retry, failover, mark as failed).
2.  **Timeout must be 3x interval.** If heartbeat is 10s, timeout is 30s (3 misses). If you timeout after 1 miss, you will flap on transient loss.
3.  **Detection must not flap.** If an actor flaps (up/down/up/down), detection must dampen it. Don't react to first flap. Wait for stability.
4.  **Detection must be scoped.** Who detects whom? If everyone detects everyone, you get O(N²) heartbeats. If central detects devices, that's O(N). If devices detect central, that's O(1) per device.

---

### Part 3: Isolation — *How do we contain it?*

Isolation is about blast radius. If one actor fails, how many objects / users are affected?

| # | Question | Your Answer |
| --- | --- | --- |
| 3.1 | **What is the Blast Radius of One Actor Failing?** | Example: `Phone crashes → 1 user affected, no one else`, `Central crashes → all users cannot sync, but can work offline`, `Router crashes → traffic via that router fails over` |
| 3.2 | **How do you Quarantine a Byzantine Actor?** | Example: `Reject its edits, mark as quarantined, don't relay its messages, alert operator` |
| 3.3 | **How do you Quarantine a Flapping Actor?** | Example: `Dampen: suppress its updates for 15 min, don't react to flaps` |
| 3.4 | **How do you Isolate a Partition?** | Example: `Each side keeps working, but marks as partitioned, shows banner` |
| 3.5 | **What is the Bulkhead?** How do you prevent one tenant / namespace / object from taking down others? | Example: `Per-vault queues, per-tenant rate limits, per-VRF tables` — If one vault has a sync storm, it must not block other vaults. |

**Rules:**
1.  **Quarantine must be temporary.** If you quarantine an actor forever, you lose it. Quarantine must have a TTL, after which you re-check.
2.  **Bulkheads must be per-namespace.** If you have one global queue, one bad namespace will fill it and block all others. You need per-namespace queues, per-tenant rate limits, per-VRF tables.
3.  **Blast radius must be bounded.** If one actor failing affects 100% of users, you have no isolation. You need sharding, replication, or fallback.

**Example — Knowledgebase:** Central crashes → devices can still work offline, can still sync via LAN gossip. Blast radius is "no sync via central," not "no work."

**Example — Network:** Router crashes → traffic fails over to backup path in <1s. Blast radius is "one link down," not "network down."

---

### Part 4: Degraded Behavior — *What do we do while broken?*

This is the most important part. Most systems have two modes: "working" and "broken." You need *three* modes: "working," "degraded," and "broken." Degraded is where you survive.

| Mode | Definition | What Does System Do? | What Does User See? |
| --- | --- | --- | --- |
| **Normal** | All actors reachable, knowledge fresh, no failures | Full functionality, fast sync, all decisions | Nothing — seamless |
| **Degraded** | Some actors unreachable, knowledge stale, but system can still work | Queue edits, show stale with warning, use backup path, read-only for some ops | Banner: "Offline — showing cached, will sync when online" / "Using backup path" |
| **Broken** | Critical actor down, no backup, cannot make progress | Block, show error, queue, retry | Error: "Cannot sync, central is down, your edits are saved locally" |

**Fill in Degraded Behavior Table:**

| Failure | Mode | What Does System Do? | What Does User / Operator See? | What Operations Are Blocked? |
| --- | --- | --- | --- | --- |
| Phone offline | Degraded | Queue edits locally, show cached notes | "Offline — 3 edits queued" | Sync only, not edit |
| Central down | Degraded | Devices work offline, gossip via LAN | "Central unreachable — syncing via LAN" | Central sync only |
| Router link down | Degraded | Failover to backup path | Nothing (if failover <1s) / "Using backup" | None, if backup exists |
| Primary DB down | Degraded (if AP) / Broken (if CP) | AP: Serve stale reads, queue writes. CP: Block writes, serve reads if possible | "Primary down — reads only" | Writes (if CP) |
| Disk full on Phone | Degraded | Stop syncing large attachments, sync text only | "Storage low — syncing text only" | Large attachments |
| Byzantine actor | Degraded | Quarantine actor, reject its edits | "Device quarantined — check security" | That actor's edits |
| Partition (7 days) | Degraded | Each side keeps working, will merge on heal | "Partitioned — will merge on reconnect" | Sync across partition |

**Rules:**
1.  **Degraded must be explicit.** User / operator must know system is degraded. If you show "Everything is fine" while degraded, user will be surprised when sync fails.
2.  **Degraded must preserve work.** In degraded mode, you must never lose work. Queue, don't drop. If you must drop (queue full), drop oldest *non-critical* first, and log it.
3.  **Degraded must have a time bound.** How long can system stay degraded before it becomes broken? Example: "Phone can stay offline for 30 days (tombstone retention). After 30 days, GC will cause issues." Write down the bound.
4.  **Broken must be safe.** If system is broken, it must not corrupt data. It must block, not guess. Example: If CP DB loses quorum, it blocks writes, rather than allowing split-brain writes.

**Check:** For each failure, can you answer "What does the user see?" If answer is "blank" or "error," you don't have degraded behavior — you have broken behavior.

---

### Part 5: Recovery & Reconciliation — *How do we heal?*

Recovery is not "restart." Recovery is "re-sync, re-elect, replay, merge."

| # | Question | Your Answer |
| --- | --- | --- |
| 5.1 | **What is the Recovery Trigger?** What event triggers recovery? | Example: `Central comes back online`, `Heartbeat resumes`, `Quorum regained`, `Manual intervention` |
| 5.2 | **What is the Recovery Order?** In what order do you recover? | Example: `1. Re-establish connection, 2. Pull missed updates, 3. Push queued edits, 4. Merge conflicts, 5. Resume normal` — Order matters. If you push before you pull, you will create conflicts you could have avoided. |
| 5.3 | **What is the Reconciliation?** How do partitions merge? | Example: `Version vectors detect divergence, CRDT merges, Fork on Delete vs. Edit` — See Consistency template. |
| 5.4 | **What is the Reconciliation Cost?** How much work to reconcile? | Example: `O(edits since partition) — if phone was offline 7 days with 1000 edits, reconciliation is 1000 ops, must coalesce to 100` |
| 5.5 | **What is the Leader Election?** If you have a leader / primary, how do you elect a new one on failure? | Example: `Raft election, Central is leader, if Central dies, devices elect new leader via gossip`, `BGP: no leader, distributed` |
| 5.6 | **What is the Replay?** Do you replay log to recover? | Example: `Replay event log from last checkpoint`, `Replay WAL`, `Re-sync from central` |
| 5.7 | **What is the Manual Recovery?** When does recovery require human? | Example: `Byzantine actor requires manual un-quarantine`, `Split-brain requires manual merge` |

**Recovery Taxonomy:**

| Recovery | How It Works | When to Use |
| --- | --- | --- |
| **Pull + Push** | Actor pulls missed updates, then pushes queued edits | Simple, works for star topology |
| **Gossip Reconciliation** | Actors gossip version vectors, exchange missing edits | Large N, gossip topology |
| **Log Replay** | Actor replays log from last checkpoint to current | Need strong consistency, have log |
| **Snapshot + Incremental** | Actor fetches snapshot, then incremental updates since snapshot | Large state, snapshot is faster than replaying all |
| **Leader Election** | Actors elect new leader, leader coordinates recovery | Need leader, CP system |

**Your Recovery:** [Pull+Push / Gossip / Replay / Snapshot / Election] because [reason]

**Example — Knowledgebase:** Phone comes online after 7 days offline. It pulls from Central (metadata first, then content for notes user opens), then pushes its queued edits (coalesced), then Central pushes to Laptop. Reconciliation is CRDT merge + Fork.

**Example — Network:** Router reboots. It pulls RIB from peer (snapshot), then receives incremental BGP UPDATEs. It does not replay all history.

**Rules:**
1.  **Recovery must be idempotent.** If recovery runs twice, it must be same as once. Don't duplicate edits on retry.
2.  **Recovery must be ordered.** Pull before push, or you will create unnecessary conflicts. Fetch what you missed before you send what you did.
3.  **Recovery must be bounded.** If reconciliation takes too long, it must be chunked. Don't block the system for 10 minutes while reconciling 1000 edits. Reconcile in background, show progress.
4.  **Recovery must be observable.** Show "Syncing... 50/100 edits merged, 2 conflicts." If user doesn't know recovery is happening, they will think system is stuck.

---

### Part 6: Partition — *The Special Failure*

Partition deserves its own section because it's the most common failure in distributed systems, and the most misunderstood.

| # | Question | Your Answer |
| --- | --- | --- |
| 6.1 | **What is a Partition in Your System?** | Example: `Phone offline = partition of 1`, `Network split = partition of routers`, `Central down = partition of all devices` |
| 6.2 | **What is Your CAP Choice?** | Choose: **AP** (Available + Partition-tolerant) / **CP** (Consistent + Partition-tolerant) — CA is impossible. |
| 6.3 | **Why AP or CP?** | Example: `AP because user must keep editing offline, merge is possible` / `CP because banking must not have split-brain writes` |
| 6.4 | **What Happens During Partition?** | Example: `AP: Both sides keep working, diverge, merge on heal. CP: Minority side blocks, majority side keeps working.` |
| 6.5 | **What is the Max Partition Duration?** How long can partition last before it becomes unsafe? | Example: `30 days = tombstone retention. After 30 days, GC will cause resurrection if stale actor returns.` |
| 6.6 | **What is the Partition Detection?** How does actor know it's partitioned? | Example: `Heartbeat timeout, central unreachable, quorum lost` |
| 6.7 | **What is the Heal Detection?** How does actor know partition healed? | Example: `Heartbeat resumes, central reachable, gossip resumes` |

**Partition States:**

| State | Definition | What Does Actor Do? |
| --- | --- | --- |
| **CONNECTED** | Actor can talk to all / quorum | Normal, fresh knowledge |
| **PARTITIONED** | Actor can talk to some, but not all / quorum | Degraded, AP: keep working, CP: block |
| **HEALING** | Partition healed, reconciliation in progress | Pull + Push, Merge, Fork |
| **HEALED** | Reconciliation done, all actors converged | Normal |

**Rule:** Partition duration must be < tombstone retention. If tombstone retention is 30 days, and partition lasts 31 days, GC will delete tombstone, and stale actor's edit will resurrect deleted object. This is the classic "zombie" bug. To fix it, either increase retention, or make GC require ack (not just retention).

---

### Part 7: The Failure Checklist — *Fill This In For Every Failure*

For each failure in Part 1, fill in this row. This is the audit.

| Failure | Detection (How / Latency) | Isolation (Blast Radius) | Degraded Behavior (What User Sees) | Recovery (How / Order) | Max Duration Before Unsafe |
| --- | --- | --- | --- | --- | --- |
| Phone offline 7 days |  |  |  |  |  |
| Central down 1 hour |  |  |  |  |  |
| Router link flap (10 flaps in 1 min) |  |  |  |  |  |
| Clock skew 5 min |  |  |  |  |  |
| Byzantine device sends forged edit |  |  |  |  |  |
| Disk full on Phone |  |  |  |  |  |
| Sync storm: 1000 edits in 1 min |  |  |  |  |  |
| Partition: Phone and Laptop split for 7 days |  |  |  |  |  |

**Check:** If any cell is blank, you don't have a failure policy for that failure. That's a bug waiting to happen.

---

### Part 8: The One-Page Summary

**My Failure & Partition:**

- **Failures:** [List top 5: Crash, Omission, Partition, Byzantine, Resource Exhaustion]
- **Detection:** [Heartbeat 10s, timeout 30s, Sequence gap, Signature, Quorum]
- **Isolation:** [Per-namespace queues, Quarantine Byzantine, Bulkheads]
- **Degraded:** [Queue edits, show stale with banner, use backup path, read-only if CP]
- **Recovery:** [Pull before Push, Merge via CRDT + Fork, Snapshot + Incremental]
- **CAP:** [AP / CP] because [reason]
- **Max Partition:** [30 days = tombstone retention]
- **Guarantee:** [What do we never do? Example: "We never lose queued edits. We never treat partition as crash. We never allow split-brain writes if CP."]

**Example — Knowledgebase:**
- Failures: Phone offline, Central down, Sync storm, Clock skew, Byzantine device
- Detection: Heartbeat 10s, timeout 30s, Version vector gap, Signature check
- Isolation: Per-vault queues, Quarantine device on signature fail
- Degraded: Queue edits, show "Offline — cached", gossip via LAN if central down
- Recovery: Pull before Push, CRDT merge + Fork, coalesce queued edits
- CAP: AP, because user must work offline
- Max Partition: 30 days (tombstone retention)
- Guarantee: We never lose queued edits. We never drop a sync packet without logging.

**Example — Network:**
- Failures: Link down, Router crash, BGP flap, Partition, FIB full
- Detection: BFD 100ms, timeout 300ms, BGP hold timer 90s
- Isolation: Per-VRF tables, Dampen flapping routes
- Degraded: Failover to backup path in <1s, keep forwarding with stale routes
- Recovery: BGP re-converge, pull RIB snapshot, incremental UPDATEs
- CAP: AP for forwarding, CP for config
- Max Partition: Hold timer + tombstone retention
- Guarantee: We never forward via withdrawn route. We never flap on first flap.

---

## How To Use This With The Other Templates

- **Lifecycle** = What states can an object be in?
- **Topology** = What does each actor know?
- **Consistency** = What happens on concurrent moves?
- **Decision** = Which candidate do we pick?
- **Failure** = What happens when actors / links / central fail, and how do we heal?

**Workflow:**
1. For each failure in Failure template, go to Decision template and ask: "What does Decision do when it has no candidates (because actor is down)?" Answer should be INFEASIBLE + Degraded, not "pick least-bad."
2. For each failure, go to Topology template and ask: "What does actor know during this failure?" Answer should be Stale / Partitioned, not Fresh.
3. For each failure, go to Lifecycle template and ask: "What state is the object in during failure?" Answer should be STALE / DIVERGED / TOMBSTONED, not ACTIVE.

---

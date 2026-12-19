## Execution & Forwarding Template — *How do we move it fast, reliably, and without breaking the decision?*

### Part 0: The System in One Sentence

**Fill in:**

> This system needs to execute **[decisions]** for **[objects]** at **[rate]** with **[latency]** and **[durability]**, where **[actors]** execute **[actions]** on **[inputs]** to produce **[outputs]**.

**Examples:**
- *Knowledgebase:* Needs to execute **sync decisions** for **notes** at **100 syncs/sec** with **<2s latency** and **durability (must not lose edit)**, where **devices + central** execute **queue, forward, store, display** on **sync packets** to produce **synced notes**.
- *Network:* Needs to execute **forwarding decisions** for **packets** at **10M packets/sec** with **<1ms latency** and **no durability (packets can be dropped)**, where **routers** execute **lookup, forward, drop, rewrite** on **packets** to produce **forwarded packets**.
- *Database:* Needs to execute **write decisions** for **rows** at **10k writes/sec** with **<10ms latency** and **durability (must not lose committed write)**, where **replicas** execute **apply, replicate, ack** on **writes** to produce **committed rows**.
- *Config:* Needs to execute **config decisions** for **configs** at **1 commit/sec** with **<5s latency** and **durability (must not apply broken config)**, where **devices** execute **validate, apply, rollback** on **config commits** to produce **running config**.

**Check:** What is your rate? If you say "it varies," write down the peak rate. Execution must be designed for peak, not average. If you design for average, you will collapse at peak.

---

### Part 1: The Execution Unit — *What are we executing?*

| # | Question | Your Answer |
| --- | --- | --- |
| 1.1 | **What is the Input?** What flows through Execution? | Example: `Sync packet (note ID + version + delta)`, `Packet (header + payload)`, `Write (row ID + value + version)`, `Config commit (config + version)` |
| 1.2 | **What is the Output?** What does Execution produce? | Example: `Synced note on device`, `Forwarded packet on link`, `Committed row on replica`, `Applied config on device` |
| 1.3 | **What is the Decision Input?** What decision does Execution need to execute? | Example: `Decision: "Show Laptop version, store on Central, queue for Phone"`, `Decision: "Forward via Next-Hop A"`, `Decision: "Apply config v10"` |
| 1.4 | **What is the Rate?** How many inputs per second at peak? | Example: `100 syncs/sec`, `10M packets/sec`, `10k writes/sec` |
| 1.5 | **What is the Latency Budget?** How fast must Execution be? | Example: `<2s for sync`, `<1ms for packet`, `<10ms for write`, `<5s for config` |
| 1.6 | **Is Execution Stateless or Stateful?** Does Execution need to remember previous inputs? | Example: `Stateless for packet forwarding (each packet independent)`, `Stateful for sync (need to know version vector, queue)` — If stateful, you need to define state. |

**Rule:** Execution must be separate from Decision. Decision is slow, careful, and runs rarely (on policy change, on new candidate). Execution is fast, simple, and runs constantly. If you run Decision on every packet / sync, you will be slow. Decision produces a table / rule / plan, Execution uses that table.

**Example:**
- *Decision* produces: "For note X, show version Y, forward to Z."
- *Execution* uses: A table: `Note X → Version Y, Forward to Z`. Execution just looks up the table, doesn't re-decide.

- *Decision* produces: FIB: "For prefix P, forward via Next-Hop A."
- *Execution* uses: FIB lookup, doesn't re-run BGP best-path on every packet.

---

### Part 2: Lookup — *How do we find what to do?*

Lookup is the first step of Execution. It answers: "Given this input, what is the decision / action?"

| # | Question | Your Answer |
| --- | --- | --- |
| 2.1 | **What is the Lookup Key?** | Example: `(vault_id, note_id)`, `Destination IP prefix`, `(tenant_id, row_id)`, `Config path` |
| 2.2 | **What is the Lookup Type?** | Choose: **Exact Match** / **Longest Prefix Match (LPM)** / **Range Match** / **Hash** / **Wildcard** / **First Match (ordered rules)** |
| 2.3 | **What is the Lookup Table?** Where does lookup happen? | Example: `Sync table: note_id → version`, `FIB: prefix → next-hop`, `Config table: path → value`, `Routing table: prefix → path` |
| 2.4 | **What is the Lookup Cost?** How expensive is lookup? | Example: `O(1) hash`, `O(log N) trie for LPM`, `O(N) scan for first match` — If O(N), you will be slow at scale. |
| 2.5 | **What happens on Lookup Miss?** No entry found. | Choose: **Drop** / **Queue** / **Fetch from Decision** / **Use Default** / **Flood** / **Reject** |
| 2.6 | **What is the Default?** If no match, what is the default action? | Example: `Default: Queue for central`, `Default: Drop packet, no route`, `Default: Reject write` — Default must be explicit. If you don't have a default, miss = crash. |
| 2.7 | **What is the Lookup Cache?** Do you cache lookup results? | Example: `Cache recent notes in memory`, `Cache FIB in TCAM`, `Cache config in memory` — Cache must be invalidated when Decision changes. |

**Lookup Taxonomy:**

| Lookup Type | How It Works | Cost | When to Use |
| --- | --- | --- | --- |
| **Exact Match** | Key must match exactly | O(1) hash | Note ID, Row ID, Flow ID — need exact |
| **Longest Prefix Match (LPM)** | Longest matching prefix wins | O(log N) trie | IP prefix, Config path prefix, Hierarchical keys |
| **Range Match** | Key in range wins | O(log N) tree | Port range, Time range, Version range |
| **Hash** | Hash key, pick based on hash | O(1) | Sharding, Load balancing, Need stickiness |
| **Wildcard** | `*` matches anything, most specific wins | O(N) or O(log N) with index | Policy rules, Firewall rules |
| **First Match** | Rules ordered, first matching rule wins | O(N) worst case | Firewall, ACL, Policy — order matters |

**Your Lookup:** [Exact / LPM / Range / Hash / Wildcard / First Match] because [reason]

**Example — Knowledgebase:** 
- Lookup for sync: Exact Match on `(vault_id, note_id)` → finds version.
- Lookup for search: Inverted index, not exact — need full-text search.
- Lookup for display: Exact Match on `note_id` → finds current version to show.

**Example — Network:**
- Lookup for forwarding: LPM on Destination IP → finds next-hop.
- Lookup for ACL: First Match on `(src, dst, port)` → finds Allow / Deny.

**Rules:**
1.  **Lookup key must include namespace.** If lookup key is only `note_id` or only `prefix`, you will leak across namespaces. Key must be `(namespace, local_id)`.
2.  **Miss must be explicit.** Miss is not an error — it's a normal case. Define what happens on miss. If you don't, miss will be treated as error and you will drop / crash.
3.  **Lookup must be fast.** If lookup is slow, Execution is slow. Use hash / trie / TCAM, not scan. If you must scan, limit N or use index.
4.  **Cache must be invalidated.** If Decision changes the table, cache must be invalidated. If you don't invalidate, Execution will use stale decision. This is the #1 Execution bug: "I changed policy, but packets still go old way" — because cache wasn't invalidated.

**Check:** Can you answer "What happens if lookup misses?" If you say "It shouldn't miss," you are wrong — it will miss. Define miss.

---

### Part 3: Actions — *What do we do after lookup?*

Actions are the primitives of Execution. Every Execution is a sequence of actions.

| Action | Definition | Example in Knowledgebase | Example in Network | Example in Database |
| --- | --- | --- | --- | --- |
| **Forward** | Send input to next actor | Forward sync packet to Central | Forward packet to Next-Hop | Forward write to replica |
| **Drop** | Discard input, do not forward | Drop sync packet for denied note | Drop packet, no route | Drop write, quota exceeded |
| **Queue** | Hold input, process later | Queue sync packet while offline | Queue packet while link congested | Queue write while replica down |
| **Store** | Save input to storage | Store note version on device | Store route in RIB | Store row in DB |
| **Rewrite** | Modify input, then forward / store | Rewrite note ID for fork, Rewrite content for merge | Rewrite header (NAT), Rewrite TTL | Rewrite version, Rewrite timestamp |
| **Duplicate** | Create copy, send to multiple | Duplicate sync packet to Phone + Laptop | Duplicate packet to multiple paths (multicast) | Duplicate write to 3 replicas |
| **Encapsulate** | Wrap input in new header / envelope | Wrap sync packet in TLS, Wrap note in vault envelope | Encapsulate packet in MPLS, VXLAN | Wrap write in transaction |
| **Decapsulate** | Unwrap input | Unwrap TLS, Unwrap vault envelope | Decapsulate MPLS, VXLAN | Unwrap transaction |
| **Log** | Record input for audit | Log sync decision | Log dropped packet reason | Log write to WAL |
| **Signal** | Notify another actor / user | Signal "Sync complete", Signal "Conflict" | Signal "Link down", Signal "Route withdrawn" | Signal "Write committed" |
| **Fork** | Create new object with new ID (see Consistency) | Create Conflicted Copy | Create VRF copy | Create new revision |
| **Replace** | Discard old, use new (see Consistency) | Replace note content with import | Replace FIB entry | Replace row with new value |
| **Validate** | Check input against policy / schema | Validate note against schema, Check #private policy | Validate packet against ACL, Check RPKI | Validate write against schema, Check quota |
| **Ack** | Confirm input received / processed | Ack sync packet to sender | Ack BGP UPDATE | Ack write to client |

**Fill in Action Table:**

| Action | When Do You Use It? | Is It Atomic? | Is It Idempotent? | What Happens If It Fails? |
| --- | --- | --- | --- | --- |
| Example: `Forward` | When decision says forward to Central | Yes — either forwarded or not | No — forwarding twice = duplicate | Retry with backoff, queue if offline |
| Example: `Drop` | When policy denies, or no route | Yes | Yes — dropping twice = same as once | Log reason, do not retry |
| Example: `Queue` | When offline, or downstream slow | Yes | Yes — queuing twice = coalesce | Queue bounded, drop oldest if full |
|  |  |  |  |  |
|  |  |  |  |  |

**Rules:**
1.  **Actions must be atomic.** Either the whole action happens, or none does. Half-action (e.g., half-forwarded, half-stored) is a bug. Use transaction / WAL / atomic write.
2.  **Actions must be idempotent where possible.** If an action is retried, doing it twice must be same as once. Forward is not idempotent — you need deduplication (version / ID) to make it idempotent. Drop is idempotent. Store with version is idempotent if you check version first.
3.  **Actions must be logged.** Every Drop, Fork, Replace, and Validate failure must be logged with reason. If you don't log Drops, you can't debug "Where did my packet / edit go?"
4.  **Validate before Forward.** Always validate before forwarding. If you forward invalid input, you propagate bad data. Validate is cheap, forwarding bad data is expensive.

**Check:** List your actions. If you have an action that is not atomic and not idempotent, you have a bug. Fix it or wrap it in a transaction.

---

### Part 4: State Placement — *Where does the decision live?*

This is the most important Execution decision. It determines latency, scalability, and failure mode.

| State Placement | Definition | Latency | Update Cost | Failure Mode | Example |
| --- | --- | --- | --- | --- | --- |
| **In-Network** | Decision lives in network / central, actors query it | High (need to query) | Low (update central once) | Central is SPOF / bottleneck | Central stores sync table, devices query central |
| **In-Packet / In-Input** | Decision travels with input, actor reads it from input | Low (no query) | High (must update every input) | Input is large, stale decision in input | CRDT edit carries version vector, packet carries source route |
| **In-Controller** | Decision lives in controller, controller pushes to actors | Medium (push delay) | Medium (controller pushes to N actors) | Controller is SPOF, but actors can cache | SDN controller pushes FIB to routers, Sync controller pushes config to devices |
| **Stateless / Hashed** | No state, decision computed from hash of input | Very Low (no lookup) | Zero (no state to update) | Hash collision, can't change decision without changing hash | Hash(note_id) → shard, Hash(5-tuple) → path, ECMP |
| **In-Actor (Local)** | Decision lives on actor, actor computes it locally | Low (local) | High (must update all actors) | Actors diverge if updates are delayed | Phone stores sync table locally, Router stores RIB locally |

**Fill in:**

| # | Question | Your Answer |
| --- | --- | --- |
| 4.1 | **Where does Decision live?** | Example: `In-Network (Central) + In-Actor (Device cache)`, `In-Network (FIB on router)`, `Stateless (hash)` |
| 4.2 | **How does Decision get to Execution?** | Example: `Central pushes sync table to device, device caches it`, `Controller pushes FIB to router`, `Decision is computed from hash, no push needed` |
| 4.3 | **How fast is Decision update?** How long from Decision change to Execution using new decision? | Example: `Push: <1s, Poll: up to 30s, Hash: instant (no update needed)` |
| 4.4 | **What happens if Decision is stale?** | Example: `Execution uses stale decision, forwards to old next-hop, then gets updated`, `Execution uses stale sync table, shows old version with banner` |
| 4.5 | **What is the State Size?** How big is the decision table? | Example: `Sync table: 10k entries (one per note)`, `FIB: 1M entries (one per prefix)` — If table is too big, you need sharding / summarization. |

**Rules:**
1.  **Fast path must not query Decision.** Execution fast path must use a local table / cache / hash, not query central on every input. If you query central on every packet / sync, you will be slow and central will be bottleneck.
2.  **Decision update must invalidate Execution cache.** When Decision changes, Execution cache must be invalidated. If you don't invalidate, Execution will use stale decision. This is the #1 Execution bug.
3.  **State placement must match latency.** If you need <1ms latency, you cannot use In-Network (need to query). You must use In-Actor or Stateless. If you need strong consistency, you cannot use Stateless — you need In-Network.
4.  **Stateless is cheapest, but inflexible.** If you use hash to decide, you cannot change decision without changing hash (e.g., re-sharding). If you need to change decision often, don't use Stateless.

**Example — Knowledgebase:**
- **Decision:** Lives in Central (In-Network) + cached on Device (In-Actor).
- **Execution:** Device uses cached sync table for fast lookup. Central pushes updates when table changes.
- **Stale:** If device cache is stale, it shows old version with banner, fetches fresh in background.

**Example — Network:**
- **Decision:** Lives in Control Plane (BGP RIB) + cached in Data Plane (FIB).
- **Execution:** Router uses FIB (In-Actor) for fast forwarding, doesn't query RIB on every packet.
- **Stale:** If RIB changes, FIB must be updated. If FIB is stale, router forwards to old next-hop.

---

### Part 5: Distribution — *If N > 1, how do we split?*

Distribution is for when you have multiple Execution actors (multiple replicas, multiple paths, multiple shards).

| # | Question | Your Answer |
| --- | --- | --- |
| 5.1 | **Do we distribute?** | Example: `Yes — replicate to 3 devices`, `Yes — ECMP to 4 paths`, `No — single device` |
| 5.2 | **What is N?** How many? | Example: `Replication factor = 3`, `ECMP = 4 paths`, `Shards = 10` |
| 5.3 | **How do we distribute?** | Choose: **Round-Robin** / **Hashed** / **Weighted** / **Least-Loaded** / **All (replicate)** / **Random** |
| 5.4 | **What is the Hash Key?** If hashed, what is hashed? | Example: `Hash(note_id) → shard`, `Hash(5-tuple) → path`, `Hash(user_id) → replica` — Hash key must be stable. If you hash on something that changes (e.g., note title), distribution will change when title changes. |
| 5.5 | **Do we need Stickiness?** Does same input always go to same N? | Example: `Yes — same note always to same shard`, `Yes — same flow always to same path` — Stickiness prevents reordering / split. |
| 5.6 | **What is the Load Balancing Policy?** How do we handle uneven load? | Example: `Weighted: Central gets 50%, Phone gets 25%`, `Least-loaded: pick replica with lowest queue` |
| 5.7 | **What happens on Failure of One of N?** | Example: `Failover to backup, re-replicate, re-hash` |

**Distribution Taxonomy:**

| Distribution | How It Works | Stickiness? | When to Use |
| --- | --- | --- | --- |
| **Round-Robin** | Cycle through N in order | No | Simple, no state, but no stickiness |
| **Hashed** | Hash key, pick based on hash | Yes — same key → same N | Need stickiness, need sharding |
| **Weighted** | Pick based on weight (capacity) | No or Yes if hashed weighted | N have different capacities |
| **Least-Loaded** | Pick N with lowest load / queue | No | Need dynamic load balancing, can afford to check load |
| **All (Replicate)** | Send to all N | Yes — all get it | Durability, need all replicas |
| **Random** | Pick random N | No | Simple, no state, but no stickiness |

**Your Distribution:** [Round-Robin / Hashed / Weighted / Least-Loaded / All / Random] because [reason]

**Rules:**
1.  **Distribution must be deterministic if stickiness is needed.** If you need stickiness, use Hash, not Round-Robin or Random. Round-Robin will send same flow to different paths, causing reordering.
2.  **Hash key must be stable.** Don't hash on mutable field. Hash on ID, not on name / title / content.
3.  **Distribution must handle N changing.** If N goes from 4 to 3 (one fails), hash must not re-hash all inputs. Use consistent hashing. If you use simple `hash % N`, changing N will re-hash everything — thundering herd.
4.  **Replication is not load balancing.** Replication sends to all N (for durability). Load balancing sends to one of N (for throughput). Don't confuse them.

---

### Part 6: Queueing & Backpressure — *What happens when we can't keep up?*

Every Execution has a queue. If you don't design it, it will explode.

| # | Question | Your Answer |
| --- | --- | --- |
| 6.1 | **Is there a Queue?** | Example: `Yes — sync queue on device while offline`, `Yes — packet queue on router while link congested`, `Yes — write queue on replica while primary down` |
| 6.2 | **What is the Queue Size?** Bounded or unbounded? | Must be: **Bounded.** Unbounded queue = memory explosion. Example: `Max 1000 sync packets`, `Max 10000 packets` |
| 6.3 | **What is the Queue Policy?** FIFO, LIFO, Priority, Coalescing? | Example: `FIFO for sync, Priority for deletes (bad news first)`, `FIFO for packets, Priority for control packets` |
| 6.4 | **What is Coalescing?** Do you merge multiple queue entries for same object? | Example: `Yes — 10 edits to same note coalesced to 1 merged edit`, `Yes — 10 updates to same prefix coalesced to 1 update` — Coalescing is critical for sync storms. |
| 6.5 | **What happens when Queue is Full?** | Choose: **Drop Oldest** / **Drop Newest** / **Drop Lowest Priority** / **Block** / **Signal Backpressure** |
| 6.6 | **What is Backpressure?** How does Execution tell upstream to slow down? | Example: `Signal "Slow down, queue full"`, `Drop + ECN mark`, `TCP window` |
| 6.7 | **What is the Queue Drain Rate?** How fast can queue drain? | Example: `100 syncs/sec`, `10M packets/sec` — If drain rate < arrival rate, queue will always be full. |

**Queue Policies:**

| Policy | What It Does | When to Use |
| --- | --- | --- |
| **FIFO** | First in, first out | Fair, simple, but head-of-line blocking |
| **LIFO** | Last in, first out | Need newest first, e.g., sync latest version first |
| **Priority** | High priority first, low priority later | Bad news (delete) before good news (edit), Control before data |
| **Coalescing** | Merge multiple entries for same object into one | Sync, config updates — many edits to same object can be merged |
| **Drop Oldest** | When full, drop oldest | Need newest, old is stale (e.g., sync) |
| **Drop Newest** | When full, drop newest | Need oldest, new can be retried (e.g., packets) |
| **Drop Lowest Priority** | When full, drop lowest priority | Need to preserve high priority (control) over low (data) |

**Your Queue:** [FIFO / LIFO / Priority / Coalescing] — Full policy: [Drop Oldest / Drop Newest / etc.] because [reason]

**Example — Knowledgebase:** Queue is Priority + Coalescing. Priority: Deletes (bad news) first, then edits. Coalescing: 10 edits to same note → 1 merged edit. Full: Drop Oldest (old edits are stale, newest is most important). Backpressure: Signal to user "Syncing... Queue full, slowing down."

**Example — Network:** Queue is FIFO + Priority. Priority: Control packets (BGP) before data packets. Full: Drop Newest (drop incoming packets, keep queued). Backpressure: ECN mark, TCP window.

**Rules:**
1.  **Queue must be bounded.** Unbounded queue = OOM. Always bound it.
2.  **Queue must coalesce.** If you don't coalesce, a sync storm (1000 edits to same note) will fill queue with 1000 entries for same note. Coalesce to 1.
3.  **Bad news must be priority.** Deletes / withdrawals must be processed before edits / advertisements. If you process edits first, you will use deleted objects.
4.  **Full queue must not crash.** Define what happens on full. If you don't, full queue will crash or block forever.

---

### Part 7: Failure Handling — *What happens when Execution fails?*

Execution will fail. Links go down, disks fill, actors crash. Design for it.

| # | Question | Your Answer |
| --- | --- | --- |
| 7.1 | **What are the Failure Modes?** | Example: `Actor crash, Link down, Disk full, Queue full, Lookup miss, Validate fail, Timeout` |
| 7.2 | **How do you Detect Failure?** | Example: `Heartbeat timeout, Explicit error, Timeout, Hash mismatch, Queue full` |
| 7.3 | **What is the Detection Latency?** How fast do you detect? | Example: `BFD 100ms, Heartbeat 30s, Timeout 5s` — Detection latency determines failover latency. |
| 7.4 | **What is the Failover?** What happens when Execution fails? | Choose: **Pre-computed Backup** / **Re-compute Decision** / **Queue + Retry** / **Drop + Signal** / **Graceful Degradation** |
| 7.5 | **What is the Retry Policy?** If you retry, how many times, with what backoff? | Example: `Retry 3 times, exponential backoff: 1s, 2s, 4s, then queue` — Must have max retries, else infinite retry. |
| 7.6 | **What is the Idempotency on Retry?** If retry happens, will it duplicate? | Example: `Retry uses same ID, deduplication prevents duplicate`, `Retry is idempotent via version check` |
| 7.7 | **What is the Graceful Degradation?** What does system do when Execution is degraded? | Example: `Show stale, Queue, Read-only, Use backup` |

**Failure Handling Taxonomy:**

| Failure Handling | How It Works | Latency | When to Use |
| --- | --- | --- | --- |
| **Pre-computed Backup** | Backup decision is pre-computed, switch immediately on failure | Very Low (<100ms) | Need fast failover, can afford to pre-compute |
| **Re-compute Decision** | On failure, re-run Decision to get new decision | High (need to re-decide) | Decision is cheap, failure is rare |
| **Queue + Retry** | Queue input, retry later | High (retry delay) | Input is valuable, can wait, e.g., sync while offline |
| **Drop + Signal** | Drop input, signal upstream that it was dropped | Low (drop immediately) | Input is not valuable, can be re-sent, e.g., packets |
| **Graceful Degradation** | Use stale / cached decision, show warning | Low (use stale) | Need availability, stale is better than nothing |

**Your Failure Handling:** [Pre-computed Backup / Re-compute / Queue+Retry / Drop+Signal / Graceful Degradation / Hybrid] because [reason]

**Example — Knowledgebase:** Hybrid — Queue + Retry for sync (offline), Graceful Degradation for display (show stale with banner), Pre-computed Backup for central (backup central).

**Example — Network:** Pre-computed Backup for forwarding (FIB has backup next-hop, switch in <100ms), Drop + Signal for packets (drop packet, send ICMP unreachable).

**Rules:**
1.  **Failover must be tested.** If you have pre-computed backup, test failover. If you don't test it, it won't work when you need it.
2.  **Retry must have backoff and max.** Exponential backoff: 1s, 2s, 4s, 8s, then give up. If you retry immediately in a loop, you will overload the system.
3.  **Retry must be idempotent.** If you retry a Forward, you might forward twice. Use ID / version to deduplicate.
4.  **Graceful degradation must be explicit.** Show "Offline," "Stale," "Using backup." Don't pretend it's normal.

---

### Part 8: Feedback — *How does Execution tell Decision it failed?*

Execution is not one-way. When Execution fails, Decision must know, so it can re-decide.

| # | Question | Your Answer |
| --- | --- | --- |
| 8.1 | **What is the Feedback Loop?** How does Execution signal to Decision? | Example: `Execution invalidates candidate: "Next-Hop A is down, do not use it"`, `Execution signals: "Sync to Central failed, Central is down"` |
| 8.2 | **What is the Feedback Latency?** How fast does Decision learn? | Example: `<1s via push, <30s via poll` |
| 8.3 | **What does Decision do on Feedback?** | Example: `Re-run selection, pick backup`, `Invalidate candidate, mark as down` |
| 8.4 | **What is the Feedback Storm?** What happens if many Executions fail at once and all signal Decision? | Example: `Coalesce feedback, dampen, don't re-run Decision 1000 times` |

**Rule:** Execution without feedback is open-loop. It will keep trying a failed decision forever. Feedback closes the loop. Always have feedback.

**Example:** Router tries to forward via Next-Hop A, link is down. Execution signals Decision: "Next-Hop A is down." Decision re-runs, picks Next-Hop B. Execution uses B. Without feedback, Execution would keep trying A and dropping packets.

---

### Part 9: Observability — *How do we know Execution is working?*

| # | Question | Your Answer |
| --- | --- | --- |
| 9.1 | **What do you count?** | Example: `Forwarded, Dropped by reason, Queued, Retried, Failed, Forked, Replaced, Lookup Miss, Validate Fail` |
| 9.2 | **Can you count Drops by Reason?** | Must be: **Yes.** `drop: policy_deny`, `drop: no_route`, `drop: queue_full`, `drop: validate_fail` — If you only count "drops," you can't debug. |
| 9.3 | **Can you trace one input?** Can you follow one sync packet / packet / write from input to output, through lookup → action → distribution? | Must be: **Yes.** Trace ID = input ID + version. |
| 9.4 | **What is the Latency Metric?** | Example: `p50, p95, p99 latency for sync, for forwarding` |
| 9.5 | **What is the Queue Metric?** | Example: `Queue depth, Queue drain rate, Queue full count` |
| 9.6 | **What triggers an Alert?** | Example: `Drop rate > 1%, Queue full > 10 times/hour, Lookup miss > 5%, Failure rate spike` |

**Rule:** If you can't count Drops by Reason, you can't debug. "Packets are dropping" is not debuggable. "Packets are dropping because `policy_deny` for prefix X" is debuggable.

---

### Part 10: The One-Page Summary

Fill this in last. It should be the README for Execution in your system.

**My Execution:**

- **Input:** [What?]
- **Output:** [What?]
- **Rate / Latency:** [Peak rate, Latency budget]
- **Lookup:** [Key, Type, Miss policy, Default]
- **Actions:** [List actions: Forward, Drop, Queue, Store, Rewrite, etc.]
- **State Placement:** [In-Network / In-Packet / In-Controller / Stateless / In-Actor]
- **Distribution:** [Single / Replication / ECMP / Hashed / etc. — What is N? What is hash key?]
- **Queue:** [Bounded? Size? Policy? Coalescing? Full policy?]
- **Failure:** [Pre-computed Backup / Queue+Retry / Drop+Signal / Graceful Degradation — Retry policy?]
- **Feedback:** [How does Execution tell Decision?]
- **Guarantee:** [What do we never do? Example: "We never forward invalid input. We never drop without logging reason. We never use stale decision without warning."]

**Example — Knowledgebase Sync:**
- Input: Sync packet (note ID + version + delta). Output: Synced note.
- Rate: 100 syncs/sec, Latency <2s.
- Lookup: Exact Match on `(vault_id, note_id)` → version table. Miss: Queue for central, Default: Queue.
- Actions: Validate → Queue → Forward → Store → Ack, Fork on conflict, Replace on import.
- State Placement: In-Network (Central) + In-Actor (Device cache). Decision pushed from Central.
- Distribution: Replication factor 3 (Phone + Laptop + Central), All (replicate to all).
- Queue: Bounded 1000, Priority (Deletes first), Coalescing (merge edits to same note), Full: Drop Oldest.
- Failure: Queue + Retry (exponential backoff 1s, 2s, 4s), Graceful Degradation (show stale with banner).
- Feedback: Execution signals Decision if Central down, Decision invalidates Central candidate.
- Guarantee: We never forward invalid sync. We never drop without logging reason. We never lose an edit (queue + retry).

**Example — Network Forwarding:**
- Input: Packet. Output: Forwarded packet.
- Rate: 10M packets/sec, Latency <1ms.
- Lookup: LPM on Destination IP → FIB. Miss: Drop, Default: Drop, no route.
- Actions: Lookup → Validate (ACL) → Rewrite (TTL, header) → Forward → Log.
- State Placement: In-Actor (FIB on router), Decision (BGP RIB) pushed from Control Plane.
- Distribution: ECMP up to 4 paths, Hashed by 5-tuple for stickiness.
- Queue: Bounded 10k packets, FIFO + Priority (Control first), Full: Drop Newest.
- Failure: Pre-computed Backup (FIB has backup next-hop), Drop + Signal (ICMP unreachable).
- Feedback: Execution signals Decision if next-hop down (BFD), Decision re-runs best-path.
- Guarantee: We never forward via withdrawn route. We never forward without ACL check. We never drop without counting by reason.

---

## How To Use This With The Other Templates

They are five views of the same system:

- **Lifecycle** = What states can an object be in?
- **Topology** = What does each actor know about those states?
- **Consistency** = What happens when two actors try to move it at the same time?
- **Decision** = Given what we know, which version do we pick?
- **Execution** = How do we execute that decision fast, repeatedly, without breaking it?

**Workflow:**
1. Lifecycle — Draw state machine.
2. Topology — What does each actor know?
3. Consistency — What happens on concurrent moves?
4. Decision — Which do we pick?
5. Execution — How do we execute that pick at rate, with queue, failure, feedback?

**Audit:** Take an existing system and ask: "What is your Lookup Miss policy? What is your Queue Full policy? What is your Retry policy?" If you can't answer, you don't have Execution — you have hope.

---

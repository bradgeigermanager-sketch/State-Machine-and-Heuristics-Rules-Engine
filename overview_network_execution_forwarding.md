## #4: Execution & Forwarding — *How do we actually move it, fast, without thinking?*

Layer 1 gave us labels. Layer 2 gave us knowledge. Layer 3 gave us a decision.

Layer 4 is the muscle: **Take a decision that was made slowly and carefully, and execute it millions of times per second, with no thinking, no coordination, and no mistakes.**

If Layer 3 is the brain, Layer 4 is the spinal cord. It should be dumb, fast, and predictable. If your forwarding plane is smart, it's slow. If it's slow, it doesn't matter how smart your control plane is.

## 1. The Problem

You have:
- A stream of items arriving (packets, requests, jobs, packages)
- A table of decisions from Layer 3 (forwarding table, routing table, policy table)
- A requirement: For each item, find the right decision, apply the right action, and move on — in microseconds, not milliseconds.

Your job is to decide:
1. How do I find the rule fast?
2. What do I do with the item?
3. Where is the decision stored?
4. How do I split if there are multiple options?
5. What if the next step is dead?

## 2. The Five Primitives

### A. LOOKUP — *Given a key, which rule applies?*

**Definition:** The mechanism to find the applicable decision for an incoming item.

This is the most performance-critical primitive in the whole system. Everything else can be slow. Lookup cannot.

**Taxonomy of Lookup:**

| Lookup Type | Logic | When Rules Overlap | Complexity |
| --- | --- | --- | --- |
| **Exact Match** | Key must equal rule key exactly. `key == "user123"` | No overlap. Either match or miss. | O(1) with hash table. |
| **Longest Prefix / Most Specific** | Key matches multiple rules. Pick most specific. | Overlap is expected. | O(key length) with trie. O(1) with TCAM (hardware). |
| **Range Match** | Key falls within range. `10 <= key < 20` | Overlap possible. Need priority. | O(log N) with interval tree. |
| **Wildcard / First Match** | Rules have wildcards. Pick first in ordered list. | Overlap is resolved by order, not specificity. | O(N) naive, O(1) with compiled decision tree. |
| **Hash** | `hash(key) % N = bucket`. No rules, just partition. | No rules. | O(1). |

**States:**
- `MISS` → No rule matched
- `HIT` → One rule matched
- `MULTI-HIT` → Multiple rules matched, need tie-breaker (most specific, first, etc.)
- `DEFAULT HIT` → No specific rule, fell back to default
- `STALE HIT` → Rule matched, but rule is aging / stale

**Rules:**
1.  **Lookup must be total.** For every possible key, lookup must return *something* — even if it's `MISS` → `DEFAULT`. There is no "undefined" in forwarding. Undefined = drop, and drop must be explicit.
2.  **Multi-hit must be resolved deterministically.** If multiple rules match, you must have a rule for which wins: longest prefix, highest priority, first in list. "Any" is not a rule.
3.  **Lookup must be separated from decision.** Lookup is "find the rule." Decision is "make the rule." Lookup should be read-only and fast. Decision should be slow and careful. If you try to make decisions during lookup, you will be slow.
4.  **Cache the lookup result, not the decision.** The forwarding table *is* a cache of Layer 3 decisions. It must be invalidated when Layer 3 changes. If you don't invalidate, you forward based on stale decisions.

**Decision:** What is your key, and what is your match type?
- Ask: "What field in the item do I look up, and can two rules match the same item?"
- If yes, you need Most-Specific or Priority. If no, Exact is enough.
- If your key is hierarchical (path, prefix, name), you need a Trie. If it's flat (ID, UUID), you need a Hash Table.

### B. ACTION — *What do we do with it?*

**Definition:** The function applied to an item once a rule is found.

Action is where forwarding stops being abstract and becomes physical: drop, forward, rewrite, queue, encapsulate.

**Taxonomy of Actions:**

| Action | Logic | Effect on Item | When to Use |
| --- | --- | --- | --- |
| **Forward** | Send to next hop / next stage. | Item unchanged, location changes. | Normal case. |
| **Drop** | Discard silently. | Item gone. | Policy deny, invalid, loop prevention. |
| **Rewrite** | Change a field in the item. | Item mutated. | NAT, header rewrite, label swap, URL rewrite. |
| **Encapsulate** | Wrap item in new header / envelope. | Item becomes payload of new item. | Tunneling, segment routing, VPN. |
| **Decapsulate** | Remove outer header. | Payload becomes item. | End of tunnel. |
| **Queue / Delay** | Hold item, send later. | Item delayed. | Rate limiting, traffic shaping, ordering. |
| **Duplicate** | Send copies to N places. | Item replicated. | Multicast, monitoring, backup. |
| **Log / Mirror** | Send copy to observer, forward original. | Item unchanged, side effect. | Observability, auditing. |
| **Redirect** | Send to different destination than originally intended. | Destination changes. | Load balancing, anycast, failover. |

**States:**
- `UNPROCESSED` → Arrived, not yet acted on
- `IN-PROGRESS` → Action is being applied (e.g., queued, being rewritten)
- `COMPLETED` → Action applied, item moved on
- `FAILED` → Action could not be applied (e.g., next hop dead, queue full)
- `DROPPED` → Action was Drop, item discarded

**Rules:**
1.  **Action must be atomic.** Either the whole action happens, or none of it happens. Half-rewritten items are bugs. If rewrite fails, don't forward the original — drop it and log.
2.  **Drop must be explicit and counted.** Silent drops are invisible failures. Every drop must increment a counter with a reason: `drop: policy_deny`, `drop: no_route`, `drop: queue_full`. If you can't count drops, you can't debug.
3.  **Rewrite must be reversible or logged.** If you change a field, you must be able to trace the original. Keep a log or a reversible mapping. Otherwise you lose provenance.
4.  **Encapsulate must have a TTL / loop prevention.** If you wrap an item, you must ensure it can't loop forever inside the tunnel. Add a hop limit or a loop check.

**Decision:** What is your action set?
- Ask: "For any item, what are the 5 actions I need?" Most systems need only: Forward, Drop, Rewrite, Queue, Encapsulate. If you have 20 actions, your forwarding plane is too smart — move logic to Layer 3.

### C. STATE PLACEMENT — *Where is the decision stored?*

**Definition:** The location of the state needed to forward an item.

This is the most consequential architectural decision in Layer 4, and the one we discussed in the 3 tensions. Let's formalize it.

**Taxonomy of State Placement:**

| Placement | Where Decision Lives | Update Cost | Forwarding Cost | When to Use |
| --- | --- | --- | --- | --- |
| **In Network (Table)** | Every forwarder stores a table of decisions. | O(N * P) — update every forwarder for every path. | O(1) lookup. Fast. | Default. When paths are stable, forwarders are many. |
| **In Packet** | Item carries its own decision / itinerary. | O(1) — update only ingress. | O(header size) — packet bigger, parsing slower. | When paths are dynamic, per-item, or need special handling. |
| **In Controller** | Central controller stores decisions, forwarders query it. | O(1) at controller, but propagation delay. | O(query latency) — slow unless cached. | When you need global optimization and can tolerate delay. |
| **In Sender** | Sender decides, forwarder just follows. | O(1) at sender. | O(0) for forwarder. | When sender is trusted and has global view. |
| **Stateless (Hash)** | No state. Decision = `hash(key)`. | O(0) — no update needed. | O(1) hash. | When you need distribution without state. |

**States:**
- `STATELESS` → No stored decision needed, computed on the fly (hash)
- `CACHED` → Decision is cached locally, may be stale
- `AUTHORITATIVE` → Decision is source of truth, not a cache
- `STALE` → Cached decision may be outdated
- `INVALID` → Cached decision known to be wrong, must not be used

**Rules:**
1.  **State placement determines update cost.** If state is in network, updating is expensive. If state is in packet, updating is cheap but packets are big. You cannot have both cheap updates and small packets. Pick your tradeoff.
2.  **Cached state must have invalidation.** If you cache a decision in a forwarder, you must have a way to invalidate it when the decision changes. Push invalidation (controller pushes update) is fast but needs reliable delivery. Pull invalidation (forwarder re-queries on TTL) is simple but stale.
3.  **Stateless is not free.** Hash-based forwarding has no state, but it has a remapping problem: when N changes, many keys remap. Use consistent hashing to minimize remapping.
4.  **Hybrid is normal.** Use In-Network for 95% of traffic (default), In-Packet for 5% that needs special handling (traffic engineering, special policy). Don't try to make one placement do everything.

**Decision:** Where does your decision live?
- Ask: "If I change a decision, how many places do I have to update?" If answer is "many," you have In-Network state. If "one," you have In-Packet or In-Controller. If "zero," you have Stateless.

### D. DISTRIBUTION — *How do we split across multiple options?*

**Definition:** The mechanism to spread items across N active options when Layer 3 selected N > 1.

This is where ECMP lives, but the concept is general.

**Taxonomy of Distribution:**

| Distribution | Logic | Stickiness | State Needed | When to Use |
| --- | --- | --- | --- | --- |
| **Single** | Always pick option 0. | Perfect stickiness. | None. | When ordering / state matters. |
| **Round-Robin** | Cycle through options: 0, 1, 2, 0, 1... | No stickiness. Items in same flow go to different options. | Counter. | When you want even spread and don't care about ordering. |
| **Hashed** | `hash(flow_key) % N = option` | Perfect stickiness for same key. | None. | When you need distribution + ordering per flow. |
| **Weighted Hashed** | `hash(key)` mapped to weighted ranges. | Stickiness. | Weights. | When options have different capacities. |
| **Least-Loaded** | Pick option with lowest current load. | No stickiness, needs real-time load. | Load state. | When you have accurate load info and can tolerate reordering. |
| **Random** | Pick uniformly at random. | No stickiness. | None. | When you want distribution and don't care about anything else. |

**States:**
- `SINGLE-ACTIVE` → Only one option in use
- `MULTI-ACTIVE` → Multiple options in use, distributing
- `DEGRADED` → One option failed, distributing across N-1
- `REBALANCING` → N changed, keys are remapping (transient)

**Rules:**
1.  **Distribution must match ordering requirement.** If items in a flow must arrive in order, you *must* use Hashed (or Single). Round-Robin and Random will reorder. If ordering doesn't matter, Round-Robin is simpler.
2.  **Hash key must be stable and sufficient.** If you hash on source IP only, all flows from one source go to same option (hotspot). If you hash on 5-tuple, flows spread better. Choose key that gives enough entropy.
3.  **When N changes, remapping must be minimized.** Naive `hash % N` remaps ~ (N-1)/N keys when N changes. Use consistent hashing or resilient hashing to remap only 1/N keys. This is critical for caches and stateful flows.
4.  **Distribution must be deterministic for a given key.** If two forwarders see the same flow, they must pick the same option, or you'll get oscillation / loops. Use same hash function and same N.

**Decision:** Do you need stickiness?
- If yes → Hashed.
- If no → Round-Robin or Least-Loaded.
- If you need stickiness *and* weighted → Weighted Hashed.

### E. FAILURE HANDLING — *What if the next step is dead?*

**Definition:** The mechanism to detect failure and reroute / drop / queue without waiting for Layer 3 to recompute.

Layer 3 is slow (seconds). Layer 4 must handle failure in milliseconds, or you drop traffic.

**Taxonomy of Failure Handling:**

| Mechanism | Logic | Speed | Cost |
| --- | --- | --- | --- |
| **Pre-computed Backup** | At selection time, also pick backup. On failure, switch immediately. | Milliseconds. | Need to store backup, keep it fresh. |
| **Fast Recompute** | On failure, ask Layer 3 to recompute quickly. | 100s of ms to seconds. | Need fast Layer 3, or you drop during gap. |
| **Drop + Signal** | Drop item, signal sender to retry / re-route. | Immediate drop, but sender retries. | Sender must be able to retry. Not good for real-time. |
| **Queue + Retry** | Hold item, retry after short delay. | Adds latency, but no drop if failure is transient. | Queue can fill up, cause backpressure. |
| **Graceful Degradation** | Use stale decision as fallback if no fresh alternative. | Immediate. | May send to suboptimal / dead path, but better than drop. |

**States:**
- `HEALTHY` → Next hop is responding, forwarding succeeds
- `DEGRADED` → Next hop is slow / lossy, but still up
- `FAILED` → Next hop is dead / unreachable
- `PROBING` → Testing if failed next hop is back
- `RECOVERED` → Failed next hop is back, can be used again

**Rules:**
1.  **Failure detection must be faster than Layer 3 convergence.** If Layer 3 takes 5 seconds to recompute, Layer 4 must detect failure in < 100ms and switch to backup. Otherwise you have a 5-second blackhole. Use heartbeats / BFD / link-down detection, not Layer 3 updates, for fast failure.
2.  **Backup must be verified.** A backup that is also dead is worse than no backup — it gives false confidence. Probe backup periodically, or verify it on use.
3.  **Failure must propagate backwards.** If you drop an item because next hop is dead, you should signal upstream so it stops sending to you. Otherwise upstream keeps sending into a blackhole. This is backpressure / explicit withdrawal.
4.  **Recovery must be dampened.** Don't immediately switch back to a recovered path if it just flapped. Require 2-3 consecutive successes. Otherwise you oscillate: fail → recover → fail → recover.
5.  **Queue must have a limit.** Unlimited queue = unbounded latency + memory exhaustion. Set a max queue depth and a max age. If item exceeds either, drop it and count it.

**Decision:** What is your failure budget?
- Ask: "How many milliseconds of traffic can I afford to drop on failure?"
- If 0ms → Pre-computed backup + fast detection.
- If 100ms → Fast recompute is okay.
- If seconds → Drop + retry is okay.

## 3. The Interaction: How Lookup + Action + State + Distribution + Failure Combine

The canonical forwarding pipeline:

```
ITEM ARRIVES
  ↓
[1] LOOKUP → Find rule (Exact / LPM / Hash)
  ↓ (if MISS → DEFAULT)
[2] ACTION SELECTION → Forward / Drop / Rewrite / etc.
  ↓ (if Forward and N > 1)
[3] DISTRIBUTION → Hash / RR / Weighted → Pick next hop
  ↓ (if next hop FAILED)
[4] FAILURE HANDLING → Backup / Queue / Drop + Signal
  ↓
ITEM FORWARDED / DROPPED / QUEUED
  ↓
[5] FEEDBACK → Update Layer 3 if failure / success observed
```

**Why this order?**
- Lookup before action, because you need the rule to know the action.
- Distribution after action, because you only distribute if action is Forward.
- Failure handling after distribution, because you only know a specific next hop failed after you pick it.
- Feedback after forwarding, because Layer 3 needs to know if its decision worked.

**Interaction 1: State Placement × Lookup**
- If state is In-Network, lookup is local and fast. If state is In-Controller, lookup is remote and slow unless cached. This is why controllers push tables to forwarders — to make lookup local.

**Interaction 2: Distribution × Failure**
- If you use Hashed distribution and one option fails, you must remap *only* the keys that hashed to the failed option. If you use `hash % N` naively, *all* keys remap. Use consistent hashing to isolate failure.

**Interaction 3: Action × State Placement**
- If action is Rewrite, and state is In-Packet, the rewrite is just "pop the top segment." If state is In-Network, rewrite is "look up next label in table." Same action, different implementation based on state placement.

## 4. Failure Modes — If You Get Execution Wrong

**Failure 1: Slow Lookup**
*Symptom:* Forwarder is CPU-bound, drops items under load.
*Root cause:* Lookup is O(N) scan, or decision-making during lookup.
*Fix:* Use hash table / trie, separate decision from lookup, cache.

**Failure 2: Silent Drop**
*Symptom:* Items disappear, no logs, no alerts.
*Root cause:* Drop without counting / reason.
*Fix:* Every drop must increment a counter with reason code.

**Failure 3: Stale Forwarding Table**
*Symptom:* Forwarder sends to dead next hop long after Layer 3 updated.
*Root cause:* No invalidation of cached forwarding table.
*Fix:* Push invalidation or short TTL on forwarding entries.

**Failure 4: Reordering**
*Symptom:* Items in same flow arrive out of order, causing retransmits / errors.
*Root cause:* Used Round-Robin for a flow that needs ordering.
*Fix:* Use Hashed distribution for ordered flows.

**Failure 5: Blackhole on Failure**
*Symptom:* 5 seconds of drops after link failure.
*Root cause:* No pre-computed backup, waited for Layer 3 to recompute.
*Fix:* Pre-compute backup, fast failure detection (<100ms).

**Failure 6: Queue Explosion**
*Symptom:* Latency spikes to seconds, memory exhausted.
*Root cause:* Unlimited queue on failure.
*Fix:* Bounded queue, max age, drop + signal when full.

## 5. Design Template for #4

Answer these before you build:

1.  **Lookup:** What is your key? Exact, LPM, range, or hash? What happens on miss? What is your default?
2.  **Action:** What are your actions? Forward, Drop, Rewrite, Encapsulate, Queue? Which are atomic?
3.  **State Placement:** Where does decision live? In-Network, In-Packet, In-Controller, Stateless? What is your update cost?
4.  **Distribution:** If N > 1, how do you split? Single, RR, Hashed, Weighted? Do you need stickiness? What is your hash key?
5.  **Failure:** How do you detect failure? How fast? Do you have pre-computed backup? What is your queue limit?
6.  **Feedback:** How does Layer 4 tell Layer 3 that a decision failed? Does it invalidate the candidate?
7.  **Observability:** Can you count drops by reason? Can you trace an item through lookup → action → distribution?

If you can answer those, you have Layer 4 done — and you have the full stack:

**Layer 1: Identity** → What are we talking about?
**Layer 2: Knowledge** → What do we know?
**Layer 3: Decision** → What do we choose?
**Layer 4: Execution** → How do we move it fast?

---

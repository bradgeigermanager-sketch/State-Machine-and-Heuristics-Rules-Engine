#2: Topology & Knowledge — *What does the world look like, and who gets to know it?*

Layer 1 gave us labels for things. Layer 2 asks: **How does any actor learn about those things, and how much can it trust what it learns?**

## 1. The Problem

No actor sees the whole world in real time. Every actor has a *model* of the world. That model is always:
- Partial
- Stale
- Potentially wrong

Your job is to decide:
1. How does an actor *discover* new things?
2. How much does it *remember*?
3. How does it know when its memory is *outdated*?
4. How much does it *trust* what others tell it?

Get these wrong, and you get loops, blackholes, split-brain, and oscillation — even if your decision logic in Layer 3 is perfect.

## 2. The Four Primitives

### A. DISCOVERY — *How do I learn something exists?*

**Definition:** The mechanism by which an actor first learns about a node, resource, binding, or change.

**Options — This is a fundamental taxonomy:**

| Discovery Mode | Logic | Cost | When to Use |
| --- | --- | --- | --- |
| **Active Polling** | "Are you there?" — Send hello / ping / query on a timer | O(N) messages, constant chatter | When you need fast failure detection |
| **Passive Listening** | "I'll hear you if you speak" — Listen for broadcasts / announcements | O(1) if someone else speaks, O(∞) if silent | When chatter is expensive, events are rare |
| **Flood / Broadcast** | "Everyone, listen!" — Send to all, hope the right one hears | O(N) per event, doesn't scale | When domain is small and flat |
| **Registry / Central** | "Ask the directory" — Query a known authority | O(1) query, but authority is a bottleneck / SPOF | When you need authoritative truth |
| **Gossip** | "Tell a friend who tells a friend" — Random peer exchange | O(log N) to spread, eventual | When you need scalability and can tolerate delay |
| **Configured** | "I was told at birth" — Static config file, hardcoded | O(0) runtime, O(∞) to update | When topology never changes |

**States:**
- `UNDISCOVERED` → Actor doesn't know thing exists
- `DISCOVERED` → Actor has heard of it once
- `CONFIRMED` → Actor has verified it exists (second signal)
- `LOST` → Actor used to know it, hasn't heard from it in T
- `DEAD` → Actor is confident it's gone (explicit withdrawal or timeout)

**Rules:**
1.  **Discovery ≠ Confirmation.** Hearing once is not proof. You need either a second signal or a trusted source. Otherwise you react to noise.
2.  **Loss ≠ Death.** Not hearing from something for 5 seconds does not mean it's dead. It means it's *unconfirmed*. You need a separate `LOST` → `DEAD` transition with a longer timeout or explicit withdrawal.
3.  **Discovery must be bounded.** If discovery is flood-based, you must have a scope (TTL, domain, area). Unbounded flood = broadcast storm.
4.  **Configured discovery is a liability.** Every hardcoded entry is a future outage. If you must configure, make it a *seed* to bootstrap discovery, not the discovery itself.

**Decision:** What is your discovery budget?
- If you can afford chatter, use Active Polling.
- If you can't, use Gossip + Registry for bootstrap.
- If your domain is < 100 nodes, Flood is fine. If > 1000, Flood will kill you.

### B. KNOWLEDGE SCOPE — *How much of the graph do I store?*

**Definition:** The amount of topology information an actor keeps in memory.

This is the slider from last time, but now as a formal taxonomy:

| Scope | What Actor Stores | Decision Quality | Update Cost | Failure Mode |
| --- | --- | --- | --- | --- |
| **Zero Knowledge** | Nothing. Flood every request. | Terrible. No optimization. | O(0) to maintain, O(N) per request | Broadcast storm |
| **Local Only** | Neighbors only. `neighbor → cost` | Poor. Can only pick best neighbor, not best path. | O(degree) | Loops, count-to-infinity |
| **Path Knowledge** | Path to destination, not full map. `dest → [node1, node2, node3]` | Good. Can detect loops by seeing yourself in path. | O(path length * destinations) | Suboptimal, policy-driven |
| **Partial Global** | Map of my region / area / shard. | Good inside region, poor outside. | O(region size) | Border problems, summarization loss |
| **Full Global** | Map of entire graph. | Optimal (if fresh). | O(N + E) to maintain | Doesn't scale, flood storm on change |

**States:**
- `EMPTY` → No knowledge
- `PARTIAL` → Some knowledge, knows it's incomplete
- `COMPLETE` → Believes it has full knowledge (for its scope)
- `STALE` → Knowledge exists but is aging
- `INCONSISTENT` → Knowledge conflicts with another actor's knowledge

**Rules:**
1.  **Scope must match decision.** If your decision needs global optimality, you need global scope. If it only needs "pick a good neighbor," local scope is enough. Don't pay for global if you only need local.
2.  **Partial scope requires summarization.** If you only store your region, you must summarize the rest as "outside, via border X." Summarization loses information — you must accept suboptimality outside your region.
3.  **Inconsistency is normal.** Two actors will *always* have slightly different views at the same time. Your system must tolerate transient inconsistency. If it requires perfect consistency to work, it will deadlock.
4.  **Knowledge has a cost curve.** Going from 0 → Local is cheap. Local → Path is moderate. Path → Global is expensive. Global → Perfectly Fresh Global is impossible at scale. Pick your point on the curve deliberately.

**Decision:** What is your scope?
- Ask: "What is the smallest scope that lets me avoid catastrophic failure?"
- For loop prevention, Path Knowledge is enough.
- For optimal routing, you need Full Global.
- For most real systems, Partial Global (sharded by region) + Path Knowledge between regions is the sweet spot.

### C. FRESHNESS — *How do I know my knowledge is still true?*

**Definition:** The mechanism to detect and discard outdated knowledge.

This is the most under-designed part of most systems. People design for learning, not for *unlearning*.

**Primitives:**

| Freshness Mechanism | Logic | Strength | Weakness |
| --- | --- | --- | --- |
| **TTL / Expiry** | "This knowledge is valid for T seconds, then discard." | Simple, no coordination. | Clock skew, either too short (chatter) or too long (stale). |
| **Version / Sequence Number** | "This is version 42. If you have 41, you're old." | Deterministic ordering. | Needs a single source of version truth, or vector clocks. |
| **Heartbeat / Liveness** | "If I don't hear from you in T, you're dead." | Fast failure detection. | False positives on slow / partitioned links. |
| **Explicit Withdrawal** | "I am explicitly telling you X is gone." | Immediate, precise. | If withdrawal is lost, you stay stale forever. Needs reliable delivery. |
| **Invalidation** | "Forget everything you cached about X." | Precise purge. | Requires knowing who cached it. |
| **Poll / Re-query** | "Let me check again if it's still true." | Fresh on demand. | Adds latency, load on source. |

**States:**
- `FRESH` → Just learned, high confidence
- `AGING` → Still usable, but confidence dropping
- `STALE` → Past TTL / missed heartbeats, should not be used for new decisions, but can be used for existing flows (graceful degradation)
- `INVALID` → Known to be wrong, must not be used
- `UNKNOWN` → No knowledge

**Rules:**
1.  **Every piece of knowledge must have a version AND a TTL.** Version tells you *which* is newer. TTL tells you *when* to give up waiting for a newer version.
2.  **Stale ≠ Invalid.** Stale means "use with caution." Invalid means "do not use." Many systems treat stale as invalid and cause unnecessary outages. Better: use stale as fallback if no fresh alternative exists.
3.  **Bad news must travel faster than good news.** This is a universal rule. If a node dies, you must withdraw it *immediately*. If a node gets *better*, you can dampen it. Why? Because using a dead node causes failure. Using a suboptimal live node just causes inefficiency. Failure > Inefficiency.
4.  **Heartbeat timeout must be > normal jitter.** If your heartbeat is 1s and your network jitter is 500ms, you'll flap. Set timeout = 3x expected jitter + processing time. This is why most systems use 3 missed heartbeats, not 1.
5.  **Version must be monotonic and comparable.** If two actors can both increment version, you need vector clocks or a central sequencer. If only the owner can increment, a simple integer works.

**Decision:** What is your freshness budget?
- **Fast freshness (seconds):** Heartbeat + explicit withdrawal. High chatter, low staleness.
- **Slow freshness (minutes/hours):** TTL only. Low chatter, high staleness. Acceptable if staleness is cheap (e.g., DNS).
- **Hybrid:** Heartbeat for liveness (is it alive?), TTL for binding (is the mapping still valid?), version for ordering (which mapping is newer?).

### D. TRUST — *Do I believe what I'm told?*

**Definition:** The policy for accepting knowledge from another actor.

This is where Layer 2 meets economics and security. In cooperative systems, trust is free. In federated systems, trust is the whole problem.

**Trust Models:**

| Model | Logic | Cost | Example (Generic) |
| --- | --- | --- | --- |
| **Implicit Trust** | "If you tell me, I believe you." | O(0) verification | Inside one team, one company, one process |
| **Authenticated Trust** | "I believe you if you prove who you are." | Need identity + signature | "I believe this update because it's signed by the owner" |
| **Path Trust** | "I believe you if the chain of custody is valid." | Need to verify each hop | "I believe this route because each hop signed it" |
| **Reputation / Quorum** | "I believe you if K out of N others agree." | Need consensus | "I believe this is dead because 3 neighbors also say so" |
| **Zero Trust** | "I believe no one. I verify everything myself." | Highest cost, highest security | "I will probe the path myself before using it" |

**States:**
- `UNTRUSTED` → No relationship, do not accept knowledge
- `AUTHENTICATED` → Identity verified, but not yet authorized
- `TRUSTED` → Identity verified + authorized to provide this type of knowledge
- `DISTRUSTED` → Previously trusted, now suspected (misbehavior, flap, loop)
- `QUARANTINED` → Temporarily ignored to prevent poisoning

**Rules:**
1.  **Trust is scoped.** Trusting an actor to tell you about *its* links does not mean trusting it to tell you about *others'* links. Scope trust to what the actor can authoritatively know.
2.  **Trust must be revocable.** If trust is permanent, one compromised actor poisons the system forever. You need a revocation / quarantine mechanism.
3.  **Gossip + Trust = Danger.** If you accept gossip from untrusted actors and then re-gossip it as if it were your own, you amplify lies. You must preserve provenance: "I heard this from X" vs. "I know this myself."
4.  **Verification cost must be < damage cost.** If verifying costs more than the damage of a lie, don't verify. If a lie could cause a blackhole for 10,000 users, verification is cheap.

**Decision:** What is your threat model?
- **Cooperative (one org):** Implicit Trust is fine. Focus on freshness, not verification.
- **Federated (many orgs):** Need Authenticated + Path Trust. You must preserve provenance.
- **Adversarial (open internet):** Need Zero Trust for critical decisions, Quorum for liveness.

## 3. The Interaction: How Discovery + Scope + Freshness + Trust Combine

These four don't live alone. They interact in predictable ways:

**Interaction 1: Scope × Freshness**
- **Large scope + Slow freshness = Disaster.** If you store the whole world but update slowly, you have a large, stale map. You'll make confidently wrong decisions.
- **Rule:** Scope and freshness must scale together. Bigger scope requires faster freshness, or you must shard scope to keep freshness manageable. This is why OSPF has areas — it shards scope to keep freshness feasible.

**Interaction 2: Discovery × Trust**
- **Flood discovery + Implicit trust = Poisoning.** If anyone can flood and everyone believes it, one bad actor can poison everyone.
- **Rule:** If discovery is open (anyone can announce), trust must be verified. If trust is implicit, discovery must be closed (only authorized actors can announce).

**Interaction 3: Gossip × Freshness**
- **Gossip spreads good news fast, bad news slow.** Why? Good news is "I found a better path" — neighbors immediately adopt it. Bad news is "My path died" — neighbors still have the old path cached from you, so they tell *you* your old path is still good.
- **Rule:** You need an explicit mechanism for bad news: withdrawal, poison, or path verification. Gossip alone is insufficient for unlearning.

## 4. Failure Modes — If You Get Knowledge Wrong

**Failure 1: Stale Global View**
*Symptom:* You compute optimal path on old map, send traffic into a dead link.
*Root cause:* Scope too large for freshness budget.
*Fix:* Shard scope or increase freshness rate.

**Failure 2: Loop**
*Symptom:* Two actors keep sending traffic to each other, each thinking the other is closer.
*Root cause:* Local knowledge + no path info + stale freshness.
*Fix:* Add path knowledge (so you can see yourself in the path) OR add TTL to packet (so loop dies after N hops).

**Failure 3: Split-Brain**
*Symptom:* Two groups each think they are the authority, make conflicting decisions.
*Root cause:* Discovery partition + no quorum.
*Fix:* Require quorum for critical decisions, or designate a leader.

**Failure 4: Flapping / Oscillation**
*Symptom:* Knowledge flips every second: Up → Down → Up → Down. System never stabilizes.
*Root cause:* Heartbeat timeout too short, or freshness too sensitive.
*Fix:* Dampening: require 2 consecutive failures to mark dead, 2 consecutive successes to mark alive. Add hysteresis.

**Failure 5: Poisoning**
*Symptom:* One bad actor announces false knowledge, everyone believes it.
*Root cause:* Implicit trust + open discovery.
*Fix:* Authenticate source, scope trust, preserve provenance.

## 5. Design Template for #2

Answer these before you design Layer 3 (Decision):

1.  **Discovery:** How does an actor learn about a new thing? Active, passive, flood, registry, gossip, or configured? What is the scope limit?
2.  **Scope:** What does each actor store? Zero, Local, Path, Partial, or Full? Why is that enough?
3.  **Freshness:** How does knowledge expire? TTL? Version? Heartbeat? Withdrawal? What is the timeout? Why 3x jitter?
4.  **Trust:** Do actors cooperate or compete? If compete, how is knowledge verified? What is the scope of trust?
5.  **Bad News:** How does a withdrawal propagate? Is it faster than an advertisement? What happens if withdrawal is lost?
6.  **Inconsistency:** What happens when two actors disagree? Who wins? How do you detect disagreement?
7.  **Partition:** What happens when the network splits? Do both sides keep working? Do they reconcile when merged?

If you can answer those, you have Layer 2 done.

---

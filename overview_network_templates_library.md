The Fork / Replace template is only one of the templates you need. It's the **consistency** template.

A format-agnostic network has at least 8 other design problems that each need their own template, otherwise you end up with a system that's correct on conflicts but broken on discovery, failure, or scale.

Here are the ones that matter, in the order you'd use them when designing a new system. Each one is the same style as the last one: fill-in-the-blank, with a check at the end.

## The Full Template Library

### 1. The One We Just Built: **Consistency / Fork / Replace**

**Question it answers:** When two actors act concurrently on the same object, what happens?

**You already have it.** It covers Identity, Namespace (RD/VRF), Version Vector, Delete vs. Edit, Replace, Merge.

**When to use:** Every system. If you skip this, you will lose work or leak data.

---

### 2. **Topology & Knowledge Template** — *What does each actor know?*

**Question it answers:** How does an actor learn about the world, how much does it store, and how does it know when it's stale?

This is Layer 2. Without it, you have a correct merge but actors never learn about each other's edits.

**Sections:**

- **Discovery:** How does an actor learn a new object exists? Polling, push, gossip, registry, configured, flood?
- **Scope:** What does each actor store? Zero, Local, Path, Partial Global, Full Global? Why is that enough?
- **Freshness:** How does knowledge expire? TTL, version, heartbeat, explicit withdrawal? What is the timeout? Why 3x jitter?
- **Trust:** Do actors cooperate or compete? Implicit, authenticated, path, quorum, zero-trust? What is the scope of trust?
- **Bad News:** How does a withdrawal propagate? Is it faster than an advertisement? What if withdrawal is lost?
- **Partition:** What happens when the system splits? Do both sides keep working? How do they reconcile on merge?

**Example — Knowledgebase:** Phone stores metadata for all notes (partial global) but content only for recent notes. Discovery is poll central every 30s + push. Freshness is version vector + TTL. Bad news (delete) propagates immediately via tombstone.

**Example — Network:** Router stores only its area (partial global), not full internet. Discovery is BGP advertisements. Freshness is hold timer + withdrawal. Bad news (withdraw) must be faster than good news.

**Check:** If an actor is offline for 7 days, what does it think the world looks like? Is that safe to act on?

---

### 3. **Decision & Policy Template** — *How do we pick?*

**Question it answers:** Given multiple candidates, which do we choose, and who gets to say no?

This is Layer 3, but generalized beyond Fork/Replace.

**Sections:**

- **Cost Function:** What is cost? Scalar, tuple, predicate, multi-objective? Is it monotonic? Is it comparable?
- **Policy Filter:** What is denied even if cheapest? Allowlist, denylist, preference, constraint, quota? List them explicitly.
- **Constraints:** What are hard requirements? Additive (sum < limit), bottleneck (min > limit), exclusion (avoid X), inclusion (must go via Y)?
- **Selection:** How do you pick? Min cost, lexicographic, first match, most specific, hashed? What is your tie-breaker? Must be deterministic.
- **Multi-Path:** Single, primary+backup, ECMP, weighted, disjoint? How do you distribute? How do you handle failure of one?
- **Stability:** What is your hysteresis? How much better must new best be to switch? How do you smooth noisy cost?
- **Audit:** Can you answer "Why did you pick this?" What inputs, policy version, cost?

**Example — Knowledgebase:** Cost is version vector dominance. Policy is `#private` notes denied from central. Constraint is attachment < 50MB for phone. Selection is CRDT merge if diverged. Tie-breaker is timestamp + actor ID.

**Example — Network:** Cost is `(LocalPref, AS-Path length, MED)`. Policy is "Never route via competitor." Constraint is "Must avoid country X." Selection is best-path, tie-breaker is lowest Router ID.

**Check:** Can you list your denied options? If you can't, you don't have policy, you have bugs.

---

### 4. **Execution & Forwarding Template** — *How do we move it fast?*

**Question it answers:** How do we take a slow, careful decision and execute it millions of times per second?

This is Layer 4.

**Sections:**

- **Lookup:** What is the key? Exact, longest-prefix, range, hash? What happens on miss? What is default?
- **Action:** What are your actions? Forward, Drop, Rewrite, Encapsulate, Queue, Duplicate, Log? Which are atomic?
- **State Placement:** Where does decision live? In-Network (table), In-Packet (carries decision), In-Controller, Stateless (hash)? What is update cost?
- **Distribution:** If N > 1, how do you split? Single, round-robin, hashed, weighted, least-loaded? Do you need stickiness? What is hash key?
- **Failure Handling:** How do you detect failure? How fast? Pre-computed backup? Queue + retry? Drop + signal? Graceful degradation?
- **Feedback:** How does Execution tell Decision that a decision failed? Does it invalidate candidate?
- **Observability:** Can you count drops by reason? Can you trace an item through lookup → action → distribution?

**Example — Knowledgebase:** Lookup is `(vault_id, note_id)` exact match + full-text search via inverted index. Action is Queue if offline, Forward if online. State is in Network (central) + in Packet (CRDT). Distribution is hashed by note_id to shards. Failure is queue + retry with backoff.

**Example — Network:** Lookup is LPM on prefix. Action is Forward / Drop / Encapsulate. State is in Network (FIB). Distribution is ECMP hashed by 5-tuple. Failure is pre-computed backup + BFD detection <100ms.

**Check:** How many milliseconds can you afford to drop on failure? If 0ms, you need pre-computed backup.

---

### 5. **Failure & Partition Template** — *What breaks, and what do we do?*

**Question it answers:** What are the failure modes, and what is the degraded behavior for each?

This is the template most teams skip, and it's the one that saves you in an outage.

**Sections:**

- **Failure Modes:** List every failure: Actor crash, link down, partition, clock skew, disk full, central down, poisoned update, slow actor, fork explosion.
- **Detection:** How do you detect each failure? Heartbeat, timeout, explicit withdrawal, hash mismatch, audit?
- **Isolation:** How do you contain it? Quarantine actor, stop gossip, limit blast radius.
- **Degraded Behavior:** What does system do when degraded? Show stale, queue, drop, read-only, single-namespace only?
- **Recovery:** How do you recover? Re-sync, re-elect leader, replay log, manual intervention?
- **Reconciliation:** After partition heals, how do you merge? CRDT, fork resolution, manual?
- **Blast Radius:** If this component fails, how many objects / users are affected? 1, 10, 100%, all?

**Example — Knowledgebase:** If central is down, phones keep working offline, queue edits. When central returns, sync via version vectors, fork on conflict. Blast radius: central down = no sync, but no data loss.

**Example — Network:** If BGP peer flaps, router dampens it (don't react to first flap). If partition splits network, each side keeps working with partial view. On heal, re-advertise, reconcile.

**Check:** For each failure, can you answer "What does the user see?" If the answer is "blank" or "error," you don't have graceful degradation.

---

### 6. **Trust & Security Template** — *Who do we believe, and what can they do?*

**Question it answers:** Who is allowed to do what, and how do we verify it?

**Sections:**

- **Actors:** Who are the actors? User, device, service, tenant, peer? What is their identity?
- **Authentication:** How do we prove who an actor is? Signature, token, certificate, public key?
- **Authorization:** What is each actor allowed to do? Can Phone delete a note? Can a peer advertise a route? Can a tenant read another tenant's data?
- **Scope of Trust:** Trusting an actor to tell you about *itself* vs. *others*. Example: Phone can author its own edits, but cannot author Laptop's edits.
- **Provenance:** Do you preserve "I heard this from X" vs. "I know this myself"? If you re-gossip, do you preserve origin?
- **Revocation:** How do you revoke trust? Revoke key, quarantine actor, tombstone namespace?
- **Confidentiality:** What is encrypted? At rest, in transit, end-to-end? Who can read it? Can central read content?
- **Audit:** Can you prove who did what, when? Is log tamper-evident?

**Example — Knowledgebase:** Device is authenticated via token. Device can author its own edits, but cannot author another device's edits (signature check). Central can store but cannot read (E2EE). Revocation is device de-authorization + tombstone.

**Example — Network:** BGP peer is authenticated via MD5 / TCP-AO. Peer can advertise its own prefixes, but cannot advertise another AS's prefixes (RPKI). Provenance is AS-Path. Revocation is peer shutdown.

**Check:** If a malicious actor sends a poisoned update, how far does it spread? If answer is "everywhere," you have no provenance / trust scope.

---

### 7. **Scale & Cost Template** — *What happens at 10x, 100x, 1000x?*

**Question it answers:** Where does the system break as it grows, and what is the cost curve?

**Sections:**

- **Growth Dimensions:** What grows? Number of objects, number of actors, number of namespaces, number of versions, size of objects?
- **State Growth:** How does state grow with N? O(1), O(N), O(N^2), O(N * versions)? Where is the state stored?
- **Chatter Growth:** How does message volume grow with N? O(N), O(N log N), O(N^2)? Is it flood, gossip, or registry?
- **Lookup Growth:** How does lookup cost grow? O(1) hash, O(log N) trie, O(N) scan?
- **Hotspots:** Where is the bottleneck? Central, one namespace, one object, one actor? What is the hottest object?
- **Sharding:** How do you shard? By namespace, by hash, by geography? What is shard key? How do you re-shard?
- **Cost:** What is the cost per object, per actor, per operation? Storage, bandwidth, CPU, money?

**Example — Knowledgebase:** State grows O(notes * versions). If you keep all versions forever, you blow up. So you cap versions at 30. Chatter grows O(devices) if you use central, O(devices^2) if you gossip directly. Shard central by `vault_id`.

**Example — Network:** BGP state grows O(routes). If you store full internet table in every router, you need large FIB. So you shard by area / use default route. Chatter grows O(peers) if you use gossip, O(1) if you use route reflector.

**Check:** If you 10x the number of objects, what 10x's? If everything 10x's, you're fine. If something 100x's, that's your bottleneck.

---

### 8. **Lifecycle Template** — *How does an object live and die?*

**Question it answers:** What are the states an object goes through, from creation to permanent deletion?

This is the template that ties all the others together.

**Sections:**

- **States:** List all states. Example: `Created → Active → Edited → Deleted (Tombstoned) → Garbage Collected` / `Advertised → Withdrawn → Tombstoned`
- **Transitions:** For each state, what operations cause transition? Who can trigger it?
- **Invariants:** What must always be true? Example: "ID never reused," "Tombstone always kept for 30 days," "Fork always has provenance."
- **Garbage Collection:** When can you safely delete a tombstone / old version / fork? What is the condition? Example: "All actors have acked delete" or "30 days have passed."
- **Undo / Restore:** Can you undo a transition? How? Example: "Restore from Trash within 30 days" / "Rollback config to previous version."
- **Expiration:** Do objects expire? TTL, lease, quota? What happens on expiry?

**Example — Knowledgebase:** Note: `Created → Active → (Edited)* → Deleted (Trash) → Permanently Deleted (Tombstone) → GC after 30 days`. You can restore from Trash. You cannot restore after GC.

**Example — Network:** Route: `Advertised → Active → Withdrawn → Tombstoned → GC after hold timer`. You can re-advertise after withdraw.

**Check:** Can you draw the state machine on one page? If you can't, your lifecycle is too complex.

---

### 9. **Observability & Debugging Template** — *How do we know what's happening?*

**Question it answers:** When something goes wrong, how do we find it?

**Sections:**

- **Metrics:** What do you count? Drops by reason, forks by reason, replaces by reason, sync latency, queue depth, version divergence?
- **Logs:** What do you log? Every Fork, Replace, Delete, Namespace creation, Leak? With provenance?
- **Traces:** Can you trace one object through its life? One note, one route, one config change — from creation to current state, with all forks and merges?
- **Alerts:** What triggers an alert? Fork rate spike, tombstone GC failure, version divergence > threshold, queue full?
- **Debuggability:** Can you answer "Why is this the current version?" and "Why is this object in this namespace?" in < 5 minutes?

**Example — Knowledgebase:** Metric: `fork_rate_per_hour`. Log: `Fork created: note_id, forked_from, reason=Delete_vs_Edit`. Trace: Show all versions of note, with merges.

**Check:** If a user says "My note disappeared," can you find it in logs in 5 minutes? If not, you need better tracing.

---

### The Recommended Order

Don't try to fill all 9 at once. Do them in this order, because each one depends on the previous:

1.  **Lifecycle** (What is an object?)
2.  **Consistency / Fork / Replace** (What happens on concurrent ops?)
3.  **Topology & Knowledge** (What does each actor know?)
4.  **Decision & Policy** (How do we pick?)
5.  **Execution** (How do we move it fast?)
6.  **Failure & Partition** (What breaks?)
7.  **Trust & Security** (Who do we believe?)
8.  **Scale & Cost** (What happens at 10x?)
9.  **Observability** (How do we debug?)

If you do 1-5, you have a working system. If you do 6-9, you have a production system.

---

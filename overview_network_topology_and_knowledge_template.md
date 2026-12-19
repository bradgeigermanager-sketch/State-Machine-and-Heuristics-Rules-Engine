## Topology & Knowledge Template — *What does each actor know, and how does it learn?*

### Part 0: The System in One Sentence

**Fill in:**

> This system has **[actors]** connected via **[topology]**, where **[actors]** need to know **[what]** about **[objects]** to **[decide / act]**, and knowledge is **[complete / partial / stale]**.

**Examples:**
- *Knowledgebase:* Has **devices (phone, laptop, tablet) + central** connected via **star (devices → central) + occasional direct (phone ↔ laptop on same Wi-Fi)**, where devices need to know **what notes exist and what version they are** to **show and merge**, and knowledge is **partial and stale** (phone doesn't have all content, and is often offline).
- *Network:* Has **routers** connected via **mesh / partial mesh**, where routers need to know **which prefixes are reachable via which next-hop** to **forward packets**, and knowledge is **partial and stale** (router knows its area, not full internet, and peer updates are delayed).
- *Database:* Has **replicas** connected via **primary → replicas + gossip between replicas**, where replicas need to know **which writes have been committed** to **serve reads**, and knowledge is **partial and stale** (replica lags primary).
- *Config:* Has **controllers + devices** connected via **star (controller → devices)**, where devices need to know **what config is desired** to **apply it**, and knowledge is **partial** (device only knows its own config, not others').

**Check:** If you write "knowledge is complete and fresh," you are lying. In any distributed system, knowledge is partial and stale. Write down *how* partial and *how* stale.

---

### Part 1: Actors — *Who is in the system?*

| # | Question | Your Answer |
| --- | --- | --- |
| 1.1 | **What are the Actor Types?** | Example: `Phone`, `Laptop`, `Central`, `Router`, `Replica`, `Controller`, `Peer`, `Client` |
| 1.2 | **How many actors of each type?** | Example: `3 devices per user, 1 central, N users`, `100 routers, 1 route reflector` |
| 1.3 | **What is each Actor's Role?** | Example: `Phone: author + reader, small storage, intermittent`, `Central: rendezvous + durability, always online`, `Router: forwarder + advertiser` |
| 1.4 | **What is each Actor's Capability?** What can it do that others can't? | Example: `Central can see all users' metadata, Phone cannot`, `Route Reflector can relay between peers, normal router cannot` |
| 1.5 | **What is each Actor's Constraint?** Storage, power, bandwidth, latency, availability? | Example: `Phone: < 1GB storage for notes, battery, offline often`, `Router: FIB size limited, CPU limited` |
| 1.6 | **Are actors symmetric or asymmetric?** | Example: `Devices are symmetric (all can author), Central is asymmetric (cannot author, only relay)`, `Routers are symmetric, Route Reflector is asymmetric` |

**Fill in Actor Table:**

| Actor Type | Count | Role | Capability | Constraint | Can Author? | Can Relay? |
| --- | --- | --- | --- | --- | --- | --- |
| Example: Phone | 1 per user | Author + Reader | Can edit offline | Small storage, intermittent | Yes | No (only via Central) |
| Example: Central | 1 per system | Rendezvous + Durability | Sees all metadata | Must be always online | No | Yes |
|  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |

**Rule:** If an actor cannot author, it must never create a version. It can only relay / store. If it does author, you have a trust bug. Central in a knowledgebase should not author notes — it only relays. Route Reflector should not author routes — it only relays.

---

### Part 2: Topology — *How are actors connected?*

Topology is not just "what's the graph." It's "who can talk to whom, directly, and who must go via whom."

| # | Question | Your Answer |
| --- | --- | --- |
| 2.1 | **What is the Physical Topology?** How are actors physically connected? | Example: `Star: devices → central via internet`, `Mesh: routers via links`, `Partial mesh: devices can also talk directly on LAN` |
| 2.2 | **What is the Logical Topology?** Who can talk to whom logically, even if physical path is via others? | Example: `Phone can talk to Laptop logically via Central, even though physical is Phone → Central → Laptop`, `Routers in different ASes talk via BGP, not directly` |
| 2.3 | **What is the Overlay?** Is there a logical overlay on top of physical? | Example: `Sync overlay: devices form overlay via central`, `BGP overlay: BGP peers form overlay on top of IP` |
| 2.4 | **Who is the Rendezvous?** Is there a central point where actors meet? | Example: `Central is rendezvous`, `Route Reflector is rendezvous`, `No rendezvous — pure gossip` |
| 2.5 | **Is Topology Static or Dynamic?** Does it change? | Example: `Devices join/leave (phone goes offline), Routers links go up/down`, `Central is static, devices are dynamic` |
| 2.6 | **What is the Diameter?** How many hops from farthest actor to farthest actor? | Example: `Phone → Central → Laptop = 2 hops`, `Router A → B → C → D = 3 hops` — Diameter determines max propagation delay. |
| 2.7 | **What is the Partition Model?** Can the system split into two halves that can't talk? | Example: `Yes — phone offline is a partition of 1`, `Yes — network partition splits routers` — If you say "No," you are assuming perfect network, which is wrong. |

**Topology Taxonomy — Pick Yours:**

| Topology | How It Works | Knowledge Propagation | When to Use |
| --- | --- | --- | --- |
| **Star / Centralized** | All actors talk to central, central relays | Central knows all, actors know only what central tells them | Simple, easy to reason, but central is SPOF / bottleneck |
| **Mesh / Full** | Every actor talks to every other | Fast propagation, but O(N²) chatter | Small N (<10), low latency needed |
| **Partial Mesh / Gossip** | Each actor talks to K random peers, gossip spreads | Slow but scalable, O(N log N) | Large N, eventual consistency OK |
| **Hierarchical / Area** | Actors grouped into areas, areas talk via border actors | Knowledge is scoped to area, border actors summarize | Large N, need to limit scope (OSPF areas, BGP ASes) |
| **Hybrid** | Star for durability + Gossip for speed | Central for durability, gossip for fast local sync | Knowledgebase: Central for durability, LAN gossip for fast phone↔laptop sync |

**Your Topology:** [Star / Mesh / Gossip / Hierarchical / Hybrid] because [reason]

**Check:** If central dies, can actors still talk? If you are Star and central dies, answer is No — that's a single point of failure. Is that acceptable? If not, you need Hybrid or Gossip.

---

### Part 3: Discovery — *How does an actor learn a new object exists?*

Discovery is *not* download. Discovery is "I heard that object X exists." Download is "I have its content."

Many systems conflate them and then have bugs: "I thought I had the note, but I only had its metadata."

| # | Question | Your Answer |
| --- | --- | --- |
| 3.1 | **What is Discovered?** Metadata, content, or both? | Must be: **Metadata first, content on demand.** Example: `Discover note exists via metadata (ID, title, version), fetch content only if user opens it` |
| 3.2 | **What is the Discovery Mechanism?** | Choose: **Active Polling** / **Passive Listening (Push)** / **Flood** / **Gossip** / **Registry Query** / **Configured** |
| 3.3 | **How often is Discovery?** | Example: `Poll every 30s`, `Push on change via WebSocket`, `Gossip every 10s` |
| 3.4 | **Who Initiates Discovery?** | Example: `Device polls central`, `Central pushes to device`, `Router sends BGP UPDATE to peer` |
| 3.5 | **What is the Discovery Latency?** How long from object creation to all actors knowing it exists? | Example: `< 5s if online, unbounded if offline` — Must have a bound for online case. |
| 3.6 | **What is the Discovery Cost?** How many messages per new object? | Example: `O(N) via central (1 to central, N-1 from central)`, `O(N²) via flood`, `O(N log N) via gossip` |

**Discovery Mechanisms — Pick Yours:**

| Mechanism | How It Works | Cost | Latency | When to Use |
| --- | --- | --- | --- | --- |
| **Active Polling** | Actor asks "Anything new?" periodically | O(N * poll rate) — wasteful if nothing new | Up to poll interval | Simple, works through firewalls, but laggy |
| **Passive Listening / Push** | Central pushes "New object!" when it happens | O(N) per object — efficient | Near-instant | Need persistent connection (WebSocket, BGP session) |
| **Flood** | Actor tells all neighbors, neighbors tell all neighbors | O(N²) — explosive | Fast, but floods | Small N, need fast propagation, can afford flood (OSPF LSA flooding in area) |
| **Gossip** | Actor tells K random peers, they tell K random peers | O(N log N) — scalable | Logarithmic, but not instant | Large N, eventual consistency OK |
| **Registry / Central Query** | Actor asks central "What exists?" Central is source of truth | O(1) per query to central, central is bottleneck | Query latency | Centralized system, need strong consistency |
| **Configured** | Object is pre-configured, no discovery needed | O(0) | Instant, but manual | Static config, seed data |

**Your Discovery:** [Polling / Push / Flood / Gossip / Registry / Configured / Hybrid] because [reason]

**Example — Knowledgebase:** Hybrid — Push via WebSocket when online (fast), Poll every 30s as fallback, Gossip via LAN when phone and laptop are on same Wi-Fi (fast local sync without central).

**Example — Network:** Push via BGP session (peer pushes UPDATE), Flood via OSPF LSA within area.

**Rules:**
1.  **Discovery ≠ Download.** You must have two stages. If you treat "I heard about it" as "I have it," you will show a note as available when you only have its title, and then fail when user opens it.
2.  **Discovery must be idempotent.** Hearing about the same object twice must be same as once. If you process duplicate discovery as a new object, you get duplicates.
3.  **Discovery must have a TTL.** If you hear about an object but never download it, that discovery entry must expire. Otherwise your "known objects" set grows forever.

---

### Part 4: Knowledge Scope — *How much does each actor store?*

This is the most consequential decision in Topology. It determines storage, bandwidth, and what decisions an actor can make.

| Scope | Definition | Storage Cost | What Can Actor Decide? | Example |
| --- | --- | --- | --- | --- |
| **Zero** | Actor stores nothing, queries central every time | O(0) | Nothing — must ask central | Thin client, stateless forwarder |
| **Local Only** | Actor stores only objects it created / owns | O(local objects) | Only about its own objects | Phone stores only its own notes? No — needs to see others. |
| **Path** | Actor stores objects on paths it is on | O(objects on its paths) | About objects it forwards | Router stores routes for prefixes it forwards |
| **Partial Global** | Actor stores metadata for all, content for subset | O(all metadata + subset content) | About existence, not content | Phone stores titles for all notes, content for recent notes |
| **Full Global** | Actor stores everything | O(all objects) | About anything | Laptop stores all notes, Central stores all notes |
| **Summarized Global** | Actor stores summary / aggregate, not details | O(summary) | About aggregates, not specifics | Route Reflector stores summarized routes, not all paths; Central stores count of notes per vault, not content |

**Fill in Scope Table:**

| Actor Type | Scope | What It Stores (Metadata / Content / History?) | Why This Scope? | What Can't It Decide? |
| --- | --- | --- | --- | --- |
| Example: Phone | Partial Global | Metadata for all, content for recent / favorited, history for recent | Storage limited, needs to show list even if content not cached | Cannot decide about content it hasn't fetched |
| Example: Laptop | Full Global | Metadata + content + history for all | Storage large, needs offline access | Can decide about anything |
| Example: Central | Full Global | Metadata + content + history for all users | Durability, rendezvous | Can decide, but should not author |
|  |  |  |  |  |
|  |  |  |  |  |

**Rules:**
1.  **Scope must match decision.** If an actor needs to decide "Does this object exist?", it needs metadata scope. If it needs to decide "What is the content?", it needs content scope. If it doesn't have the scope, it must ask another actor — it cannot guess.
2.  **Partial scope must be explicit.** If Phone only stores recent notes' content, it must *know* that it doesn't have old notes' content. It must show "Tap to download," not "Note is empty." The absence of content must be distinguished from empty content.
3.  **Summarized scope must be lossless for the decision.** If you summarize, you must not lose info needed for decision. Example: Summarizing routes by aggregating prefixes loses next-hop info — you can't forward from summary alone. You need to know what you lost.

**Check:** Take one actor and ask: "Can it decide X without asking another actor?" If it can't, but it tries to decide anyway, you have a bug.

---

### Part 5: Freshness — *How does an actor know its knowledge is stale?*

Freshness is not "is my copy old?" It's "how do I know my copy is old, and what do I do about it?"

| # | Question | Your Answer |
| --- | --- | --- |
| 5.1 | **What is the Freshness Mechanism?** | Choose: **TTL** / **Version Vector** / **Heartbeat** / **Explicit Withdrawal** / **Invalidation** / **Polling** |
| 5.2 | **What is the TTL?** How long is a cached copy valid? | Example: `5 minutes for metadata, 1 hour for content`, `BGP hold timer 90s` |
| 5.3 | **What is the Heartbeat Interval?** How often do actors check if each other is alive? | Example: `Every 10s, timeout after 30s (3x)`, `BFD 100ms, timeout 300ms` |
| 5.4 | **What is the Version Check?** How do you compare your version to source of truth? | Example: `Version vector comparison`, `ETag / If-None-Match`, `BGP sequence` |
| 5.5 | **What is the Invalidation?** When does source tell actor "Your copy is stale, discard it"? | Example: `Central pushes invalidation on edit`, `Peer sends withdrawal` |
| 5.6 | **What is the Stale Behavior?** When knowledge is stale, what does actor do? | Example: `Show stale with banner "Offline — showing cached from 2h ago"`, `Show stale but don't forward`, `Block and wait` |
| 5.7 | **What is the Bad News Policy?** Is withdrawal / delete propagated faster than advertisement / edit? | Must be: **Yes.** Bad news (delete, withdraw, invalid) must be faster than good news (create, edit). Why? Using a deleted object is worse than missing a new object. |

**Freshness States:**

| State | Definition | What Does Actor Do? |
| --- | --- | --- |
| **FRESH** | Knowledge is current, within TTL, version matches | Use it, no warning |
| **AGING** | Knowledge is within TTL but approaching expiry, or version is behind by 1 | Use it, but re-check in background |
| **STALE** | Knowledge is past TTL, or version is behind, but not known to be invalid | Use it with warning, or use it but mark as stale |
| **INVALID** | Knowledge is known to be wrong (withdrawn, deleted, superseded) | Do not use it, discard, fetch fresh |
| **DIVERGED** | Actor has one version, source has another, neither dominates | Cannot pick one, need merge (see Consistency template) |
| **UNKNOWN** | Actor has no knowledge about this object | Must discover, cannot assume it doesn't exist |

**Rules:**
1.  **Stale ≠ Invalid.** Stale means "might be old." Invalid means "known to be wrong." If you treat stale as invalid, you will block when offline. If you treat invalid as stale, you will use deleted objects.
2.  **TTL must have jitter.** If all actors have TTL 30s and all poll at same time, you get thundering herd. Add jitter: `TTL = 30s + random(0-10s)`.
3.  **Heartbeat timeout must be 3x interval.** If heartbeat is every 10s, timeout after 30s (3 misses). If you timeout after 1 miss, you will flap on transient loss.
4.  **Bad news must be pushed, not polled.** If you only poll for deletions every 30s, you will use deleted objects for up to 30s. Deletions must be pushed immediately via invalidation / withdrawal.
5.  **Version must be monotonic.** If version goes backwards, it's a bug or a rollback. Rollback must be explicit, not accidental.

**Example — Knowledgebase:** Phone has note version `{P:5, L:5}`. Central has `{P:5, L:7}`. Phone's version is stale (behind). Phone shows stale copy with banner, fetches fresh in background. If central says "Note deleted," phone must invalidate immediately, not wait for TTL.

**Example — Network:** Router has route via Next-Hop A. Peer withdraws route. Router must invalidate immediately (withdrawal is bad news), not wait for hold timer.

---

### Part 6: Knowledge Propagation — *How does knowledge move?*

| # | Question | Your Answer |
| --- | --- | --- |
| 6.1 | **What is the Propagation Model?** | Choose: **Push** (source pushes to all) / **Pull** (actor pulls from source) / **Gossip** (random peers) / **Flood** (all neighbors) |
| 6.2 | **What is the Propagation Delay?** How long from source change to all actors knowing? | Example: `Push: <1s if online, Gossip: O(log N) rounds, Pull: up to poll interval` |
| 6.3 | **What is the Propagation Order?** Is order preserved? | Example: `FIFO per object (edits to same note arrive in order)`, `No order (edits to different notes can arrive out of order)` — Must define per-object order, not global order. |
| 6.4 | **What is the Propagation Guarantee?** At-least-once, At-most-once, Exactly-once? | Example: `At-least-once + idempotency (duplicate delivery is OK, duplicate processing is not)` — Exactly-once is impossible in distributed systems. Don't claim it. |
| 6.5 | **What is the Backpressure?** What happens if source produces faster than actor can consume? | Example: `Queue, coalesce, drop old versions, signal source to slow down` |
| 6.6 | **What is the Fan-out?** How many actors does one update go to? | Example: `Central fans out to N devices`, `Router fans out to M peers` — Fan-out determines load on source. |

**Propagation Taxonomy:**

| Model | How It Works | Cost | Order | When to Use |
| --- | --- | --- | --- | --- |
| **Push** | Source pushes to all subscribers | O(N) per update, source is bottleneck | Can preserve order per subscriber | Need low latency, N is small, source can handle fan-out |
| **Pull** | Actor pulls from source when ready | O(1) per pull, actor controls rate | No order guarantee unless actor pulls in order | Actor is slow / intermittent, needs to control rate |
| **Gossip** | Actor tells K random peers, they tell K random peers | O(N log N), scalable | No order | Large N, eventual consistency OK |
| **Flood** | Actor tells all neighbors, neighbors tell all | O(N²), explosive | Can preserve order per link | Small N, need fast, can afford flood |
| **Hierarchical** | Source → Border → Area → Actor | O(log N) if hierarchy is balanced | Order preserved within area | Large N, need scope control |

**Your Propagation:** [Push / Pull / Gossip / Flood / Hierarchical / Hybrid] because [reason]

**Example — Knowledgebase:** Hybrid — Push from Central to devices when online (fast), Pull when device comes online after offline (device pulls missed updates), Gossip for LAN sync (phone ↔ laptop directly).

**Example — Network:** Push via BGP (peer pushes UPDATE), Flood via OSPF LSA within area, Hierarchical via BGP (AS → AS).

**Rules:**
1.  **Propagation must be idempotent.** If an update arrives twice, processing it twice must be same as once. Use version vector / ID to deduplicate.
2.  **Propagation must preserve causality per object.** Edits to the same object must arrive in causal order. Edits to different objects can arrive out of order. If you enforce global order, you will be slow. If you don't enforce per-object order, you will apply an edit before its dependency.
3.  **Backpressure must be explicit.** If actor is slow, source must slow down or coalesce. If source keeps pushing, actor's queue will explode. Coalesce: If 10 edits to same note arrive while actor is busy, coalesce to 1 merged edit.

---

### Part 7: Trust & Provenance — *Do we believe this knowledge?*

Knowledge is not just data. It's data + "who told me" + "how do I know it's true?"

| # | Question | Your Answer |
| --- | --- | --- |
| 7.1 | **What is the Trust Model?** | Choose: **Cooperative** (all actors trust each other) / **Competitive** (actors may lie) / **Zero-Trust** (verify everything) / **Scoped Trust** (trust for X, not for Y) |
| 7.2 | **Who can Author?** Who can create a new version of an object? | Example: `Only device that owns the note can author`, `Only origin AS can author a route for its prefix` |
| 7.3 | **Who can Relay?** Who can forward someone else's knowledge? | Example: `Central can relay device's edit, but cannot author`, `Route Reflector can relay, but cannot author` |
| 7.4 | **How is Authorship Verified?** | Example: `Signature with device key`, `BGP AS-Path + RPKI`, `Token + signature` |
| 7.5 | **What is Provenance?** Do you preserve "I heard this from X"? | Example: `Version vector includes actor ID`, `AS-Path preserves origin`, `Gossip preserves origin` |
| 7.6 | **What happens on Forgery?** If an actor forges another actor's edit, how do you detect? | Example: `Signature verification fails, reject`, `RPKI fails, reject route` |
| 7.7 | **What is the Trust Scope?** What is an actor trusted to say about *itself* vs. *others*? | Example: `Phone is trusted to say "I edited this note", but not trusted to say "Laptop edited this note"`, `Router is trusted to say "I can reach prefix", but not "Peer X can reach prefix"` |

**Rules:**
1.  **Trust is scoped.** Never trust an actor to say something about another actor, unless it has proof (signature, path). If you do, you have a spoofing bug.
2.  **Provenance must be preserved on relay.** If Central relays Phone's edit to Laptop, Laptop must know it came from Phone, not from Central. If Central strips provenance and claims it as its own, Laptop can't verify.
3.  **Relay ≠ Author.** Relaying is not authoring. A relayer must not increment version. Only author increments version. If relayer increments version, you get false dominance.

**Example — Knowledgebase:** Phone authors edit, signs it with device key. Central relays it, does not sign as its own. Laptop verifies signature is from Phone, not Central. Central is trusted to relay, not to author.

**Example — Network:** Origin AS authors route, signs with RPKI. Transit AS relays it, appends its AS to AS-Path (provenance), does not claim to be origin.

---

### Part 8: Partition & Reconciliation — *What happens when we split?*

Partition is not a failure. It's a normal state. Your system *will* partition. Design for it.

| # | Question | Your Answer |
| --- | --- | --- |
| 8.1 | **What is a Partition?** | Example: `Phone offline = partition of 1`, `Network split = partition of routers`, `Central down = partition of all devices from each other` |
| 8.2 | **What happens during Partition?** Can each side keep working? | Choose: **AP (Available + Partition-tolerant, not Consistent)** / **CP (Consistent + Partition-tolerant, not Available)** / **CA (Consistent + Available, not Partition-tolerant — impossible in distributed system)** |
| 8.3 | **What is the Partition Behavior?** | Example: `AP: Phone keeps editing offline, Laptop keeps editing online, they will merge on heal`, `CP: Device blocks edits when offline, must be online to edit` |
| 8.4 | **What is the Reconciliation on Heal?** How do partitions merge? | Example: `Version vectors detect divergence, CRDT merges, Fork on Delete vs. Edit` — See Consistency template. |
| 8.5 | **What is the Reconciliation Order?** | Example: `Phone pulls from Central first, then pushes its queued edits, then Central pushes to Laptop` |
| 8.6 | **What is the Partition Detection?** How does an actor know it's partitioned? | Example: `Heartbeat timeout`, `Central unreachable`, `No gossip from peers for 30s` |
| 8.7 | **What is the Partition Duration?** How long can a partition last? | Example: `Phone offline for 7 days is normal, must handle`, `Network partition for 5 minutes is normal` |

**CAP Choice — Pick One:**

| Choice | What It Means | When to Use | Example |
| --- | --- | --- | --- |
| **AP** | Available during partition, merge on heal, may be inconsistent during partition | User must keep working offline, merge is possible | Knowledgebase, shopping cart, collaborative docs |
| **CP** | Consistent during partition, block during partition, no divergence | Consistency is more important than availability, merge is impossible | Banking, config that must not diverge, leader election |
| **CA** | Not possible in distributed system with partition. Don't claim CA. | Never | — |

**Your Choice:** [AP / CP] because [reason]

**Example — Knowledgebase:** AP. Phone must work offline. It will diverge, and we will merge on heal via CRDT + Fork.

**Example — Network:** AP for routes (routers keep forwarding with stale routes during partition), CP for config (don't apply config if controller is partitioned, to avoid split-brain config).

**Rules:**
1.  **Partition must be explicit.** Actor must *know* it's partitioned. It must show "Offline" / "Partitioned" / "Stale." If it pretends it's not partitioned, it will make decisions on stale knowledge without warning.
2.  **Reconciliation must be idempotent and commutative.** Healing must work even if heal happens twice, or if two partitions heal in different orders. This is why you need version vectors + CRDT.
3.  **Partition duration must be bounded in design.** If you design for "partition lasts 5 minutes," but it lasts 7 days, your tombstone GC will delete tombstones and cause resurrection. Design for max partition duration = retention period.

---

### Part 9: Scale — *What happens at 10x?*

Topology is where scale breaks. A topology that works for 10 actors will break for 1000 actors if you use flood.

| # | Question | Your Answer |
| --- | --- | --- |
| 9.1 | **What grows?** | Example: `Number of objects (notes), number of actors (devices), number of namespaces (vaults)` |
| 9.2 | **How does Discovery cost grow?** | Example: `Polling: O(N * poll rate) — grows with N`, `Push: O(N) per object — grows with N`, `Gossip: O(N log N)` |
| 9.3 | **How does Propagation cost grow?** | Example: `Central fan-out: O(N) per update — central is bottleneck at 1000 devices` |
| 9.4 | **How does Storage cost grow?** | Example: `Full Global: O(N_objects) per actor — phone cannot store 100k notes` |
| 9.5 | **Where is the Bottleneck?** | Example: `Central`, `One hot object (popular note edited by many)`, `One namespace (large vault)` |
| 9.6 | **How do you shard / partition the topology?** | Example: `Shard central by vault_id`, `Shard by geography`, `Hierarchical: areas` |
| 9.7 | **What is the Hot Object Policy?** What happens when one object is edited by many actors concurrently? | Example: `Coalesce edits, rate limit, queue` |

**Check:** If you 10x the number of actors, what 10x's? If discovery cost 100x's, you have flood. If storage cost 10x's, you're fine. If central load 100x's, you need sharding.

---

### Part 10: The One-Page Summary

Fill this in last. It should be the README for Topology in your system.

**My Topology & Knowledge:**

- **Actors:** [List them, with roles]
- **Topology:** [Star / Mesh / Gossip / Hierarchical / Hybrid] because [reason]
- **Rendezvous:** [Central / Route Reflector / None]
- **Discovery:** [Polling / Push / Gossip / Flood / Registry] — Metadata first, content on demand
- **Scope:** [What does each actor store? Phone = Partial Global, Laptop = Full Global, etc.]
- **Freshness:** [TTL, Heartbeat, Version Vector, Invalidation] — Bad news faster than good news
- **Propagation:** [Push / Pull / Gossip] — At-least-once + idempotent, per-object order
- **Trust:** [Cooperative / Zero-Trust / Scoped] — Relay ≠ Author, Provenance preserved
- **Partition:** [AP / CP] because [reason] — Reconciliation via [CRDT / Fork / etc.]
- **Guarantee:** [What do we never do? Example: "We never treat stale as invalid. We never trust a relayer to author."]

**Example — Knowledgebase:**
- Actors: Phone (Partial Global, intermittent), Laptop (Full Global), Central (Full Global, rendezvous, cannot author)
- Topology: Hybrid Star + Gossip (Central for durability, LAN gossip for speed)
- Discovery: Push via WebSocket + Poll fallback + Gossip on LAN — Metadata first
- Scope: Phone = Partial Global (metadata all, content recent), Laptop = Full Global
- Freshness: Version Vector + TTL 5min + Push invalidation for deletes — Bad news immediate
- Propagation: Push + Pull + Gossip — At-least-once, idempotent, per-object order
- Trust: Scoped — Device can author its own edits, Central can only relay, signature verified
- Partition: AP — Phone works offline, merges on heal via CRDT + Fork
- Guarantee: We never treat stale as invalid. We never let Central author.

**Example — Network (OSPF + BGP):**
- Actors: Routers (Partial Global — only area), Route Reflectors (Summarized Global)
- Topology: Hierarchical (Areas + BGP ASes)
- Discovery: Flood within area (OSPF LSA), Push via BGP session
- Scope: Router = Partial Global (its area + default), Reflector = Summarized Global
- Freshness: Hold timer + Withdrawal — Bad news immediate
- Propagation: Flood + Push — At-least-once, per-prefix order
- Trust: Scoped — Origin AS can author, Transit AS can only relay with AS-Path
- Partition: AP for forwarding (keep using stale routes), CP for config
- Guarantee: We never forward based on invalid (withdrawn) route.

---

## How To Use This With Consistency & Lifecycle

They are three views of the same system:

- **Lifecycle** = What states can an object be in?
- **Consistency** = What happens when two actors try to move it at the same time?
- **Topology & Knowledge** = How do actors learn about the move, and how stale is their view?

**Workflow:**
1. Fill in Lifecycle — what are the states?
2. Fill in Consistency — what happens on concurrent moves?
3. Fill in Topology — how does an actor learn about a move that happened on another actor, and how long does it take?

**Audit:** Take an existing system and ask: "What is your Discovery mechanism? What is your Scope for Phone?" If different people give different answers, you don't have a topology — you have an implicit topology that will break at scale.

---

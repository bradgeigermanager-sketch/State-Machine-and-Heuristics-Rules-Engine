## Scale & Cost Template — *What happens at 10x, 100x, 1000x?*

### Part 0: The System in One Sentence

**Fill in:**

> This system currently has **[N actors, M objects, K namespaces]** and must scale to **[10x N, 10x M, 10x K]** while keeping **[latency]** and **[cost per unit]** within **[budget]**.

**Examples:**
- *Knowledgebase:* Currently has **100 users, 10k notes, 100 vaults** and must scale to **1000 users, 100k notes, 1000 vaults** while keeping **sync latency <2s** and **cost per user < $0.10/month** within **$100/month budget**.
- *Network:* Currently has **100 routers, 10k routes, 10 VRFs** and must scale to **1000 routers, 100k routes, 100 VRFs** while keeping **forwarding latency <1ms** and **FIB size < 1M entries** within **router hardware budget**.
- *Database:* Currently has **10 replicas, 1M rows, 10 tenants** and must scale to **100 replicas, 10M rows, 100 tenants** while keeping **write latency <10ms** and **cost per write < $0.001** within **$1000/month budget**.

**Check:** If you don't know your current N, M, K, you can't scale. Measure first. If you don't know your target 10x, you are designing for "more" — which is not a design.

---

### Part 1: Growth Dimensions — *What grows?*

Everything that can grow, will grow. List all of them, not just "users."

| Dimension | What Is It? | Current Value | 10x Value | 100x Value | How Does It Grow? (Linear, Step, Exponential?) |
| --- | --- | --- | --- | --- | --- |
| **Actors (N)** | Number of devices / routers / replicas / users | Example: `100 devices` | `1000` | `10000` | Linear with users |
| **Objects (M)** | Number of notes / routes / rows / configs | Example: `10k notes` | `100k` | `1M` | Linear with users * objects per user |
| **Namespaces (K)** | Number of vaults / VRFs / tenants / shards | Example: `100 vaults` | `1000` | `10000` | Linear with users |
| **Versions per Object (V)** | Number of versions per object | Example: `10 versions per note` | `10` (capped) | `10` (capped) | Must be capped, or it grows unbounded |
| **Operations per Second (Ops)** | Number of edits / forwards / writes per sec | Example: `100 syncs/sec` | `1000` | `10000` | Linear with actors * ops per actor |
| **Size per Object (S)** | Average size of object | Example: `10KB per note` | `10KB` | `10KB` | Stable, unless users add attachments |
| **Connections (C)** | Number of connections / sessions | Example: `100 connections` | `1000` | `10000` | Linear with actors |
| **Hot Objects (H)** | Number of objects that are hot (edited by many) | Example: `10 hot notes` | `100` | `1000` | Grows with users, but slower |

**Fill in Your Table:**

| Dimension | Current | 10x | 100x | Growth Pattern |
| --- | --- | --- | --- | --- |
| Actors |  |  |  |  |
| Objects |  |  |  |  |
| Namespaces |  |  |  |  |
| Versions / Object |  |  |  |  |
| Ops / Sec |  |  |  |  |
| Size / Object |  |  |  |  |
| Connections |  |  |  |  |
| Hot Objects |  |  |  |  |

**Rules:**
1.  **Versions must be capped.** If versions per object grows unbounded, storage will explode. Cap it: "Last 30 versions" or "90 days." If you don't cap, you have a storage leak.
2.  **Size per object must be bounded.** If object size can grow unbounded (e.g., note with 1GB attachment), you need quota. If you don't, one object will fill disk.
3.  **Growth is multiplicative.** If Actors 10x and Objects per Actor 10x, total Objects 100x. Don't just 10x one dimension. Multiply them.

**Example — Knowledgebase:** Actors 10x (100 → 1000), Objects per Actor 10x (100 → 1000), Total Objects 100x (10k → 1M). If you only planned for 10x Objects, you are 10x short.

---

### Part 2: State Growth — *How much state do we store?*

State is the killer. State grows with N * M * V. If you don't bound V, state explodes.

| # | Question | Your Answer |
| --- | --- | --- |
| 2.1 | **What is the State Formula?** | Example: `State = N_actors * M_objects_per_actor * V_versions * S_size_per_version` `State = 100 * 100 * 10 * 10KB = 1GB` |
| 2.2 | **What is the State per Actor?** | Example: `Phone: Partial Global — metadata for all (1M * 100B = 100MB) + content for recent (100 * 10KB = 1MB) = 101MB` `Central: Full Global — 1M * 10 * 10KB = 100GB` |
| 2.3 | **What is the State per Namespace?** | Example: `Per vault: 1000 notes * 10 versions * 10KB = 100MB` |
| 2.4 | **Where is State Stored?** | Example: `On device (SQLite), On central (Postgres), On router (FIB in TCAM)` |
| 2.5 | **What is the State Growth Rate?** | Example: `State grows O(M * V) — linear with objects and versions` |
| 2.6 | **What is the State Cap?** | Example: `Phone: max 1GB, Central: max 1TB, Router: max 1M FIB entries` — Must have a cap. If no cap, you will run out of disk / FIB. |

**State Taxonomy — Where Does State Grow?**

| State Type | How It Grows | Example | How to Bound It |
| --- | --- | --- | --- |
| **Content** | O(M * S) — objects * size | Notes, rows, configs | Quota per namespace, compress, archive old |
| **Versions / History** | O(M * V) — objects * versions | Note history, MVCC versions, BGP paths | Cap V (30 versions), GC old versions |
| **Tombstones** | O(M_deleted) — deleted objects | Deleted notes, withdrawn routes | Retention period (30 days), GC |
| **Metadata / Index** | O(M) — objects, but smaller per object | Note titles, search index, FIB | Summarize, shard, expire |
| **Version Vectors** | O(M * N) — objects * actors | Version vector per note per device | Cap N, use vector pruning (remove actors that haven't edited in 90 days) |
| **Logs / Audit** | O(Ops) — operations, grows forever | Sync log, BGP log, WAL | Retention (90 days), archive to cold storage, summarize |
| **Forks** | O(conflicts) — forks per object | Conflicted copies | Cap depth, coalesce, auto-resolve after 30 days |

**Fill in State Table:**

| State Type | Current Size | 10x Size | Cap / Bound | What Happens on Cap? |
| --- | --- | --- | --- | --- |
| Content |  |  |  |  |
| Versions |  |  |  |  |
| Tombstones |  |  |  |  |
| Metadata / Index |  |  |  |  |
| Version Vectors |  |  |  |  |
| Logs |  |  |  |  |
| Forks |  |  |  |  |

**Rules:**
1.  **Version Vectors grow with N.** If you have 1000 devices, version vector per note is 1000 entries. That's 1000 * 1M notes = 1B entries. You must prune: Remove actors that haven't edited in 90 days. Or use hash / causal history instead of full vector.
2.  **Tombstones grow with deletes.** If you never GC tombstones, they grow forever. GC after retention.
3.  **Logs grow forever.** If you never archive logs, they grow forever. Archive to cold storage after 90 days, summarize.
4.  **State must be sharded.** If one actor stores all state, it will be bottleneck. Shard by namespace, by hash, by geography.

**Check:** Compute state at 10x. Does it fit in your cap? If not, you need to bound V, shard, or archive. Don't wait for prod to find out.

---

### Part 3: Chatter Growth — *How many messages?*

Chatter is messages per second. It grows faster than state, because every state change generates messages.

| # | Question | Your Answer |
| --- | --- | --- |
| 3.1 | **What is the Chatter Formula?** | Example: `Chatter = Ops_per_sec * Fanout * Message_size` `Chatter = 100 syncs/sec * 3 devices * 10KB = 3MB/sec` |
| 3.2 | **What is the Fanout?** How many actors does one update go to? | Example: `Central fans out to 3 devices per user`, `Router fans out to 5 peers` |
| 3.3 | **What is the Chatter per Topology?** | See taxonomy below. |
| 3.4 | **What is the Chatter Growth?** | Example: `Star: O(N) per update, Mesh: O(N²), Gossip: O(N log N), Hierarchical: O(log N)` |

**Chatter Taxonomy — By Topology:**

| Topology | Chatter per Update | Total Chatter (Ops * Fanout) | When to Use |
| --- | --- | --- | --- |
| **Star / Centralized** | O(N) — central fans out to N | O(Ops * N) — central is bottleneck | N small, need strong consistency |
| **Mesh / Full** | O(N) per actor, O(N²) total — every actor tells every other | O(Ops * N²) — explosive | N < 10, need fast |
| **Gossip** | O(log N) rounds, O(N log N) total | O(Ops * N log N) — scalable | N large, eventual consistency OK |
| **Hierarchical / Area** | O(log N) — update goes up hierarchy, then down | O(Ops * log N) — scalable | N large, need scope control |
| **Flood** | O(N²) — every actor floods to all neighbors | O(Ops * N²) — explosive | N small, need fast, can afford flood |

**Your Chatter:** [Star / Mesh / Gossip / Hierarchical / Flood] — Fanout = [N], Chatter = [Ops * Fanout * Size] = [MB/sec]

**Example — Knowledgebase:** Star via Central. Ops = 100 syncs/sec, Fanout = 3 devices, Message = 10KB. Chatter = 100 * 3 * 10KB = 3MB/sec. At 10x: Ops = 1000, Fanout = 3, Chatter = 30MB/sec. Can Central handle 30MB/sec? If not, need sharding or gossip.

**Example — Network:** Mesh via BGP. Ops = 1000 UPDATEs/sec, Fanout = 5 peers, Message = 1KB. Chatter = 1000 * 5 * 1KB = 5MB/sec. At 10x: 50MB/sec. Can router handle 50MB/sec of BGP? Probably not — need route reflector (hierarchical) to reduce fanout.

**Rules:**
1.  **Chatter grows with Ops * Fanout.** If both grow, chatter grows quadratically. You must reduce Fanout (via hierarchy, sharding, gossip) or reduce Ops (via coalescing, debouncing).
2.  **Coalescing reduces chatter.** If 10 edits to same note arrive in 1s, coalesce to 1. Chatter drops 10x. This is critical for sync storms.
3.  **Fanout must be bounded.** If one update fans out to 1000 actors, that's 1000 messages. Use hierarchical fanout: Central → Shard → Device, not Central → All devices.
4.  **Message size matters.** If message is 10KB, chatter is 10x more than if message is 1KB. Use delta, not full content. Send only changed paragraphs, not whole note.

**Check:** Compute chatter at 10x. Can your network / central handle it? If not, you need coalescing, delta, hierarchical fanout, or sharding.

---

### Part 4: Lookup Growth — *How fast is lookup at scale?*

Lookup must stay fast as N grows. If lookup is O(N), it will be slow at 10x.

| # | Question | Your Answer |
| --- | --- | --- |
| 4.1 | **What is the Lookup Algorithm?** | Example: `Hash: O(1)`, `Trie: O(log N)`, `Scan: O(N)`, `B-Tree: O(log N)` |
| 4.2 | **What is the Lookup Cost at Current N?** | Example: `Hash: 1µs, Trie: 10µs, Scan: 100ms for 10k notes` |
| 4.3 | **What is the Lookup Cost at 10x N?** | Example: `Hash: 1µs (same), Trie: 11µs (log), Scan: 1s (10x slower)` |
| 4.4 | **What is the Lookup Cache?** Do you cache? What is cache hit rate? | Example: `Cache hit rate 90%, cache size 1000 entries, LRU` |
| 4.5 | **What is the Index Size?** How big is the index? | Example: `Search index: 1M notes * 100B = 100MB` |

**Rules:**
1.  **Lookup must be O(1) or O(log N).** If it's O(N), it will die at scale. Use hash, trie, B-tree, inverted index. Never scan.
2.  **Cache must be bounded.** Cache size must be bounded, with eviction (LRU). If cache is unbounded, it will fill memory.
3.  **Index must be sharded.** If index is 100MB at 10k notes, at 1M notes it's 10GB — too big for one device. Shard index by namespace.

**Example:** Knowledgebase search: If you scan all notes for search, at 10k notes it's 100ms, at 1M notes it's 10s — unusable. Use inverted index: O(log N) lookup, 10ms at 1M notes.

---

### Part 5: Hotspots — *Where is the bottleneck?*

Hotspots are where scale breaks first. Find them before prod does.

| # | Question | Your Answer |
| --- | --- | --- |
| 5.1 | **What is the Hottest Object?** Which object is edited most? | Example: `Shared note "Team Plan" edited by 10 people, 100 edits/day`, `Popular prefix `0.0.0.0/0` (default route)` |
| 5.2 | **What is the Hottest Actor?** Which actor is busiest? | Example: `Central (all syncs go through it)`, `Route Reflector (all BGP goes through it)` |
| 5.3 | **What is the Hottest Namespace?** Which namespace is biggest / busiest? | Example: `Vault "Work" with 10k notes, 1000 syncs/day`, `VRF "Customer-A" with 10k routes` |
| 5.4 | **What is the Hottest Operation?** Which operation is most frequent? | Example: `Sync (100/sec), Edit (50/sec), Read (1000/sec)` |
| 5.5 | **What is the Bottleneck?** Where does queue build up first? | Example: `Central sync queue`, `Router FIB lookup`, `DB write queue` |

**Hotspot Taxonomy:**

| Hotspot Type | How It Manifests | How to Fix |
| --- | --- | --- |
| **Hot Object** | One object edited by many, many conflicts, many versions | Shard object (split note into blocks), rate limit edits to hot object, coalesce |
| **Hot Actor** | One actor does all work, CPU / bandwidth maxed | Shard actor (shard central by vault), replicate actor (multiple centrals), load balance |
| **Hot Namespace** | One namespace is huge, others are small | Shard namespace (split vault), rebalance, quota |
| **Hot Operation** | One operation dominates, e.g., reads 100x writes | Cache reads, separate read path from write path, use replica for reads |
| **Hot Link** | One link is congested, others are idle | ECMP, load balance, add link |

**Your Hotspots:** List top 3 hotspots and how you fix them.

**Example — Knowledgebase:**
1. **Hot Actor:** Central — all syncs go through it. Fix: Shard central by `vault_id`, so different vaults go to different shards.
2. **Hot Object:** "Team Plan" note — edited by 10 people, 100 edits/day, many conflicts. Fix: Split note into blocks (each block is separate CRDT), so edits to different blocks don't conflict. Coalesce edits.
3. **Hot Operation:** Reads — 1000 reads/sec, writes 100/sec. Fix: Cache reads on device, use replica for reads, don't hit central for every read.

**Example — Network:**
1. **Hot Actor:** Route Reflector — all BGP goes through it. Fix: Use multiple route reflectors, shard by VRF.
2. **Hot Object:** Default route `0.0.0.0/0` — all traffic uses it. Fix: ECMP, distribute default route via multiple paths.
3. **Hot Link:** Link to central — all traffic via it. Fix: Add second link, ECMP.

**Rules:**
1.  **Hotspots must be measured, not guessed.** Use metrics: Which object has most edits? Which actor has highest CPU? Which namespace has most traffic? If you guess, you will optimize the wrong thing.
2.  **Hotspots must be sharded, not scaled up.** If central is hot, don't just buy bigger central — shard it. Scaling up has limits. Sharding scales out.
3.  **Hot objects must be split.** If one note is hot, split it into blocks. If one route is hot, split it into more specific prefixes. Don't let one object be a bottleneck.

---

### Part 6: Sharding — *How do we split?*

Sharding is how you scale out. It's not optional at 10x. It's required.

| # | Question | Your Answer |
| --- | --- | --- |
| 6.1 | **What is the Shard Key?** | Example: `vault_id`, `tenant_id`, `hash(note_id)`, `prefix`, `user_id` — Must be stable, must not change when object is edited. |
| 6.2 | **How Many Shards?** | Example: `10 shards, each handles 100 vaults`, `100 shards, each handles 10 vaults` |
| 6.3 | **How is Shard Assigned?** | Choose: **Hash** (`hash(shard_key) % N_shards`) / **Range** (`vault_id in [A-M] → Shard 1`) / **Directory** (lookup table: `vault_id → shard`) / **Geography** (`EU vaults → EU shard`) |
| 6.4 | **What is the Re-sharding Policy?** When do you add a shard, and how do you move data? | Example: `When shard > 80% capacity, add shard, move 10% of vaults via consistent hashing, no downtime` |
| 6.5 | **What is the Cross-Shard Operation?** What happens when an operation spans shards? | Example: `Move note from Vault A (Shard 1) to Vault B (Shard 2) — must be atomic across shards, use 2PC or saga` — Cross-shard ops are expensive. Minimize them. |
| 6.6 | **What is the Shard Failure?** What happens if a shard dies? | Example: `Shard has 3 replicas, failover to backup replica, no data loss` |

**Sharding Taxonomy:**

| Sharding Method | How It Works | Pros | Cons |
| --- | --- | --- | --- |
| **Hash** | `hash(key) % N` | Simple, balanced, no directory | Re-sharding re-hashes everything (use consistent hashing to fix) |
| **Range** | Key range → shard | Easy to query range, easy to re-shard by splitting range | Can be unbalanced if range is hot |
| **Directory** | Lookup table: key → shard | Flexible, can move any key to any shard | Directory is bottleneck / SPOF, must be replicated |
| **Geography** | Key's geography → shard | Data residency, low latency for local users | Cross-geography ops are expensive |

**Your Sharding:** [Hash / Range / Directory / Geography] — Shard key = [vault_id / tenant_id / hash] because [reason]

**Example — Knowledgebase:** Shard by `vault_id` using Consistent Hashing. `hash(vault_id) → shard`. When adding a shard, only 1/N vaults move, not all. Cross-shard op: Move note between vaults is rare (1% of ops), so cross-shard cost is acceptable.

**Example — Network:** Shard by VRF. Each VRF is a shard (separate FIB). No cross-shard ops except route leaking via RT, which is explicit.

**Rules:**
1.  **Shard key must be stable.** Don't shard by title (mutable). Shard by ID (immutable).
2.  **Shard key must be in lookup key.** If you shard by `vault_id`, lookup key must be `(vault_id, note_id)`. Then you can find shard from lookup key, without extra lookup.
3.  **Cross-shard ops must be rare.** If 50% of ops are cross-shard, sharding doesn't help — you still have coordination cost. Design so that most ops are within one shard.
4.  **Re-sharding must be online.** You must be able to add a shard without downtime. Use consistent hashing, or range split.

---

### Part 7: Cost — *How much does it cost?*

Cost is not just money. It's storage, bandwidth, CPU, latency, and operational cost.

| # | Question | Your Answer |
| --- | --- | --- |
| 7.1 | **What is the Storage Cost?** | Example: `Central: 100GB * \$0.02/GB/month = \$2/month`, `Phone: 1GB * \$0 (user's storage)` |
| 7.2 | **What is the Bandwidth Cost?** | Example: `Chatter 3MB/sec * 86400 sec/day = 259GB/day * \$0.01/GB = \$2.59/day` |
| 7.3 | **What is the CPU Cost?** | Example: `Central CPU: 50% for 100 syncs/sec, need 2x CPU for 1000 syncs/sec` |
| 7.4 | **What is the Cost per Unit?** | Example: `Cost per user per month = \$0.10`, `Cost per sync = \$0.0001`, `Cost per packet = \$0.0000001` |
| 7.5 | **What is the Cost Growth?** Does cost grow linearly, superlinearly, or sublinearly with N? | Example: `Linear: cost 10x when N 10x`, `Superlinear: cost 100x when N 10x (because chatter is N²)`, `Sublinear: cost 5x when N 10x (because of caching / sharing)` |
| 7.6 | **What is the Cost Optimization?** How do you reduce cost? | Example: `Delta instead of full content (10x less bandwidth)`, `Coalescing (10x less chatter)`, `Caching (10x less reads)`, `Compression (2x less storage)` |

**Cost Table:**

| Resource | Current Cost | 10x Cost (Naive) | 10x Cost (Optimized) | Optimization |
| --- | --- | --- | --- | --- |
| Storage |  |  |  | Compress, archive, cap versions |
| Bandwidth |  |  |  | Delta, coalescing, caching |
| CPU |  |  |  | Sharding, caching, pre-compute |
| Latency |  |  |  | Cache, sharding, gossip |
| Operational (On-call) |  |  |  | Automation, observability |

**Rules:**
1.  **Cost must be per-unit.** Don't say "It costs $100/month." Say "It costs $0.10 per user per month." Per-unit cost lets you predict cost at 10x.
2.  **Cost growth must be linear or sublinear.** If cost is superlinear (e.g., chatter is N²), you will go broke at 10x. Fix it before 10x: Use gossip, hierarchy, sharding, coalescing to make it linear.
3.  **Optimization must be measured.** Don't optimize prematurely. Measure: Where is cost? Storage? Bandwidth? CPU? Optimize the biggest cost first.

**Example — Knowledgebase:** Bandwidth is biggest cost. Optimization: Send delta (only changed paragraphs), not full note. Delta is 1KB vs. full 10KB → 10x less bandwidth. Coalescing: 10 edits → 1 → 10x less chatter. Total: 100x less bandwidth at 10x scale.

---

### Part 8: Limits & Quotas — *What are the hard limits?*

Every system has limits. If you don't set them, users / actors will hit them accidentally and crash the system.

| Limit | Value | What Happens on Limit? | Example |
| --- | --- | --- | --- |
| **Max objects per namespace** | Example: `10k notes per vault` | Reject new, or archive old | Vault full — user must archive or create new vault |
| **Max versions per object** | Example: `30 versions` | GC oldest version | Note has 30 versions, new edit GCs oldest |
| **Max size per object** | Example: `50MB per note` | Reject, or split | Note too large — split into multiple notes |
| **Max operations per actor per time** | Example: `100 syncs/min per device` | Rate limit, queue, drop | Device syncing too fast — rate limited |
| **Max storage per actor** | Example: `1GB per phone` | Stop syncing large attachments, sync text only | Phone storage full — sync text only |
| **Max shards** | Example: `100 shards` | Cannot add more, must scale up shards | Shard limit reached — need bigger shards |
| **Max connections** | Example: `1000 connections per central` | Reject new connections, queue | Central overloaded — reject new, queue existing |

**Fill in Limits Table:**

| Limit | Value | What Happens on Limit? | How Do You Alert? |
| --- | --- | --- | --- |
|  |  |  |  |
|  |  |  |  |
|  |  |  |  |

**Rules:**
1.  **Limits must be enforced.** If you have a limit but don't enforce it, it's not a limit — it's a hope.
2.  **Limits must be per-namespace.** Global limits will be hit by one bad namespace and block all others. Per-namespace limits isolate.
3.  **Limits must be visible.** User / operator must know they hit a limit, and why. Show "Vault is full (10k notes), archive or create new vault." Don't just silently reject.

---

### Part 9: The Scale Test — *How do you test at 10x?*

You can't test at 10x by waiting for 10x users. You must test with synthetic load.

| # | Question | Your Answer |
| --- | --- | --- |
| 9.1 | **What is the Load Test?** | Example: `Simulate 1000 devices, 100k notes, 1000 syncs/sec for 1 hour` |
| 9.2 | **What is the Load Test Metric?** | Example: `Sync latency p95 <2s, Drop rate <0.1%, Queue depth <1000, CPU <80%` |
| 9.3 | **What is the Failure Test?** | Example: `Kill central for 1 hour, then heal, measure reconciliation time` |
| 9.4 | **What is the Hotspot Test?** | Example: `100 devices edit same note concurrently, measure conflict rate, merge time` |
| 9.5 | **How Often Do You Load Test?** | Example: `Weekly, before release, after major change` |

**Rule:** If you don't load test, you don't know if you scale. "It should scale" is not a test.

---

### Part 10: The One-Page Summary

**My Scale & Cost:**

- **Current:** [N actors, M objects, K namespaces, Ops/sec]
- **Target 10x:** [10x N, 10x M, 10x K, 10x Ops/sec]
- **State:** [Formula, Current size, 10x size, Cap, Shard key]
- **Chatter:** [Topology, Fanout, Current MB/sec, 10x MB/sec, Optimization: Delta + Coalescing]
- **Lookup:** [Algorithm, Cost at current, Cost at 10x, Cache]
- **Hotspots:** [Top 3: Hot Actor, Hot Object, Hot Operation — Fix: Shard, Split, Cache]
- **Sharding:** [Shard key, Method, Re-sharding policy, Cross-shard ops]
- **Cost:** [Cost per user per month, Cost growth: Linear / Superlinear, Optimization]
- **Limits:** [Max objects per namespace, Max versions, Max size, Max ops per actor]
- **Guarantee:** [What do we never do? Example: "We never have unbounded state. We never have O(N²) chatter. We never let one namespace take down others."]

**Example — Knowledgebase:**
- Current: 100 users, 10k notes, 100 vaults, 100 syncs/sec. Target 10x: 1000 users, 100k notes, 1000 vaults, 1000 syncs/sec.
- State: `State = M * V * S = 100k * 10 * 10KB = 10GB` on Central. Cap: 30 versions, 10GB per vault. Shard key: `vault_id`.
- Chatter: Star, Fanout 3, Current 3MB/sec, 10x 30MB/sec. Optimization: Delta (1KB vs 10KB) + Coalescing (10 → 1) = 3MB/sec at 10x, not 30MB/sec.
- Lookup: Hash O(1) for sync, Inverted index O(log N) for search. Cache 90% hit rate.
- Hotspots: Central (shard by vault), "Team Plan" note (split into blocks), Reads (cache on device).
- Sharding: Consistent Hash on `vault_id`, 10 shards, re-shard when shard >80%.
- Cost: $0.10/user/month, Linear growth, Optimization: Delta + Coalescing.
- Limits: 10k notes/vault, 30 versions/note, 50MB/note, 100 syncs/min/device.
- Guarantee: We never have unbounded state. We never have O(N²) chatter. We never let one vault block others.

**Example — Network:**
- Current: 100 routers, 10k routes, 10 VRFs, 1000 UPDATEs/sec. Target 10x: 1000 routers, 100k routes, 100 VRFs, 10k UPDATEs/sec.
- State: FIB 10k entries, 10x 100k entries, Cap 1M entries, Shard by VRF.
- Chatter: BGP Mesh, Fanout 5, Current 5MB/sec, 10x 50MB/sec. Optimization: Route Reflector (Hierarchical) reduces fanout to 2, Chatter 20MB/sec.
- Lookup: LPM Trie O(log N), TCAM O(1).
- Hotspots: Route Reflector (shard by VRF), Default route (ECMP), BGP UPDATEs (dampen flaps).
- Sharding: By VRF, each VRF is shard.
- Cost: $0.01 per route per month, Linear.
- Limits: 1M FIB entries, 1000 routes per peer, 1000 UPDATEs/min per peer.
- Guarantee: We never have O(N²) BGP chatter. We never let one VRF fill FIB for others.

---

## How To Use This With The Other Templates

- **Lifecycle** = What states can an object be in?
- **Topology** = What does each actor know?
- **Consistency** = What happens on concurrent moves?
- **Decision** = Which candidate do we pick?
- **Execution** = How do we execute that pick fast?
- **Failure** = What happens when things break?
- **Trust** = Who do we believe?
- **Scale** = What happens when 10x more actors believe you?

**Workflow:**
1. Fill in Scale first — what is N, M, K now, and at 10x?
2. For each template, ask: "Does this still work at 10x?" 
   - Lifecycle: Does tombstone GC still work at 10x deletes?
   - Topology: Does discovery still work at 10x actors? (Star vs. Gossip)
   - Consistency: Does version vector still work at 10x actors? (Vector size = N)
   - Decision: Does cost calculation still work at 10x candidates?
   - Execution: Does lookup still work at 10x objects? (O(N) vs. O(log N))
   - Failure: Does detection still work at 10x actors? (Heartbeat O(N²) vs. O(N))
   - Trust: Does signature verification still work at 10x ops? (CPU cost)

**Audit:** Take an existing system and compute state, chatter, and cost at 10x. If any of them is 100x (superlinear), that's your bottleneck. Fix it before you hit 10x.

---

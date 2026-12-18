A knowledgebase app is *exactly* a distributed routing system, but the "packets" are notes, and the "network" is your devices + the cloud.

Let's build it from scratch using the 4-layer taxonomy — no networking terms unless we need them as analogies.

The system:
- **Instances:** Your phone, your laptop, your tablet — each runs the same app, each has a local copy of the knowledgebase.
- **Central:** A central knowledgebase (cloud server, or a self-hosted sync server) that is the source of truth / rendezvous point.
- **Items:** Notes, pages, blocks, attachments, tags, links.

The problem: You edit a note on your phone on a plane (offline), edit the same note on your laptop at home (online), and they have to converge without losing work, without duplicating, and without you thinking about it.

Let's run it through all 4 layers.

## Layer 1: Identity & Addressing — *What is a note?*

This is where most note apps get it wrong, and it causes all their sync bugs.

### The Three Labels, For a Note

**A. NAME — *What is it for humans?***

Format: Title + Path. `Work / Projects / Launch Plan`

- **Properties:** Human-meaningful, hierarchical, *unstable*. You rename it all the time. You move it to a different folder. The name changes, but the note is the same note.
- **States:** `UNNAMED` (new note, no title) → `NAMED` → `RENAMED` → `ALIASED` (has a redirect from old title) → `DELETED`
- **Rules:**
    1.  **Name ≠ Note.** Deleting the title must not delete the note. Renaming must create a redirect, not break links.
    2.  **Scope:** Title only has to be unique within its folder, not globally. Two folders can both have a note called `Meeting Notes`.
    3.  **Alias rule:** If you allow backlinks `[[Launch Plan]]`, you must resolve that name to a canonical note. If you rename, old backlinks must still resolve or show "renamed."

**Failure if you conflate:** If your app uses Title as the ID (like many early wiki apps did), renaming breaks all backlinks. That's the classic bug.

**B. LOCATOR — *Where is it right now?***

Format: Where the note lives in the topology. This is *not* the folder path. It's the physical location.

For a knowledgebase, there are two locators:
1.  **Device Locator:** `phone: /local_db/note_123` vs. `laptop: /local_db/note_123` vs. `central: /cloud_db/note_123`
2.  **Version Locator:** Which version is where? Phone has v5, Laptop has v7, Central has v6.

- **Properties:** Changes constantly. Phone moves offline → locator becomes unreachable. Central is always reachable (if online).
- **States:** `UNLOCATED` → `LOCATED` (on this device) → `REPLICATED` (on multiple devices) → `UNREACHABLE` (device offline) → `DIVERGED` (different versions on different devices)
- **Rules:**
    1.  **Locator ≠ Identity.** The note on your phone is the *same* note as on your laptop, even though locators differ. You must not treat them as two notes.
    2.  **Multi-location rule:** A note is almost always multi-located (phone + laptop + central). You need a selection rule: "Which copy do I show?" — usually "most recent *synced* version" or "local version if offline."

**Failure if you conflate:** If you treat "note on phone" and "note on laptop" as different notes, you get duplicates after sync.

**C. IDENTIFIER — *Who is it, forever?***

Format: UUID / Content Hash. `note_id = 550e8400-e29b-41d4-a716-446655440000`

- **Properties:** Opaque, immutable, never reused. Assigned at creation. Never changes on rename, move, or edit.
- **States:** `ASSIGNED` → `VERIFIED` → `REVOKED` (deleted, tombstoned) → `NEVER REUSE`
- **Rules:**
    1.  **Never reuse:** If you delete a note, its ID goes to a tombstone. You never assign that ID to a new note. Otherwise sync will confuse old and new.
    2.  **Opaque:** ID must not be `Work-Launch-Plan-123`. If it encodes the name, rename breaks it. Use UUID.
    3.  **Verification:** When you receive a note from central, you must verify its ID matches what you expect. Don't trust the title.

**Design decision for this app:**
- **Name:** Title + Folder Path (human, mutable)
- **Locator:** Device + Local Version Vector (where, which version)
- **Identifier:** UUID (permanent)

**Bindings:**
- **Name → Identifier:** Title index: `Launch Plan` → `UUID-123`. Must handle renames via redirect table.
- **Identifier → Locator:** Sync index: `UUID-123` → `[phone:v5, laptop:v7, central:v6]`. Must handle divergence.
- **Name → Locator:** Shortcut, but must go via Identifier. Never bind Name directly to Locator, or rename breaks sync.

## Layer 2: Topology & Knowledge — *What does each instance know?*

This is the sync problem.

### Actors
- **Phone:** Small storage, intermittent connectivity, low power. Knowledge is *local + stale*.
- **Laptop:** Large storage, usually online, more power. Knowledge is *local + fresher*.
- **Central:** Always online (ideally), large storage. Knowledge is *global-ish*, but still stale because devices are offline.

No actor has perfect knowledge. The central doesn't know what you edited on the plane until you land and sync.

### A. DISCOVERY — *How does an instance learn about a new note?*

| Discovery Mode | In Knowledgebase App |
| --- | --- |
| **Active Polling** | App checks central every 30s: "Anything new?" |
| **Passive Listening** | Central pushes via WebSocket: "New note created" |
| **Flood** | Not used — would spam all devices |
| **Registry / Central** | Central is the registry. Phone asks central: "What notes exist?" |
| **Gossip** | Phone and laptop are on same Wi-Fi, sync directly without central (local sync, like AirDrop) |
| **Configured** | Initial setup: "Sync this folder" — seed config |

**States:** `UNDISCOVERED` → `DISCOVERED` (heard about note) → `CONFIRMED` (downloaded metadata) → `LOST` (central says note deleted, but phone still has old copy) → `DEAD` (tombstoned)

**Rules:**
- **Discovery ≠ Download.** Hearing about a note (metadata) is not the same as having its content. You need two stages: discover metadata, then fetch content on demand.
- **Loss ≠ Death.** Phone offline for 2 days doesn't mean central is dead. It means phone's knowledge is stale.

### B. KNOWLEDGE SCOPE — *How much does each instance store?*

| Actor | Scope | Why |
| --- | --- | --- |
| **Phone** | **Partial Global:** Stores metadata for all notes (titles, tags, IDs), but content only for recent / favorited notes. | Storage is limited. Can't store 10GB of attachments. |
| **Laptop** | **Full Global (for this user):** Stores metadata + content for all notes. | Storage is large. Can be offline and still work. |
| **Central** | **Full Global:** Stores metadata + content + history for all notes, all users. | It's the rendezvous point. |

**Key tradeoff:** Phone trades completeness for size. It must know *that* a note exists even if it doesn't have the content, so it can show it in search and fetch on demand.

**Rule:** Scope must match decision. Phone needs to decide "Does this note exist?" — it needs metadata scope. It doesn't need content scope for all notes.

### C. FRESHNESS — *How do I know my copy is stale?*

This is the heart of sync.

**Mechanisms in a knowledgebase:**
- **Version Vector:** Each note has a version per device. `Phone:5, Laptop:7, Central:6`. If my version vector is behind, I'm stale.
- **TTL:** "My cached copy is valid for 5 minutes, then re-check central."
- **Heartbeat:** "Central, are you alive?" — If no heartbeat, go into offline mode.
- **Explicit Withdrawal:** Central says: "Note UUID-123 was deleted. Tombstone it."
- **Invalidation:** When you edit a note on laptop, laptop sends invalidation to central, central pushes invalidation to phone.

**States:** `FRESH` → `AGING` → `STALE` → `INVALID` (deleted) → `DIVERGED` (both sides edited, need merge)

**Rules:**
1.  **Bad news faster than good news.** If a note is deleted, that withdrawal must propagate *immediately*. If a note is edited, you can delay a bit. Why? Deleting and then editing the deleted note creates a conflict. Using a deleted note is worse than using a stale note.
2.  **Stale ≠ Invalid.** If phone is offline, it should still show its stale copy, with a banner: "Offline — showing cached version from 2 hours ago." Don't show blank. Graceful degradation.
3.  **Version must be monotonic per device.** Phone's version only goes up. Central merges vectors. You need vector clocks, not a single integer, because two devices can both increment independently.

**Failure mode:** If you use a single integer version (not vector), you get the "count-to-infinity" problem of sync: Phone says v5, Laptop says v5, but they are *different* v5s. You think they're the same, but they're diverged. You need vector clocks to detect divergence.

### D. TRUST — *Do I believe this sync update?*

- **Cooperative model:** All devices belong to *one user*. Trust is implicit. Phone trusts laptop, laptop trusts central. No adversary inside the system.
- **But:** Central is a third party (if it's a SaaS). You must trust central not to tamper. Solution: End-to-end encryption — central stores ciphertext, can't read content. It can still lie about *existence* (say a note doesn't exist), but can't forge content.
- **Provenance:** Every edit must be signed by device ID. "This edit came from Phone, version 5." If central replays an old edit, you can detect it because version is old.

**Rule:** Trust is scoped. Phone trusts central to *store* and *relay*, but not to *author* content. Only devices can author.

## Layer 3: Decision & Policy — *Which version do we show, and how do we merge?*

This is where sync conflicts are decided.

### A. COST FUNCTION — *How do we score a version?*

For a knowledgebase, cost is not latency. It's **recency + authority + completeness**.

**Cost as a Tuple (Lexicographic):**
`(Is_Deleted?, Is_Conflict?, Version_Vector_Recency, Device_Priority)`

1.  **Is_Deleted?** Deleted beats everything. If one copy says deleted, and another says edited, deleted wins? Or does edit win? This is a *policy* decision, not a cost decision. Most apps: Delete wins only if delete is newer than edit. Otherwise you resurrect deleted notes.
2.  **Is_Conflict?** If versions diverged (neither is ancestor of other), cost is incomparable. You cannot pick one as "better." You must mark as conflict.
3.  **Version Vector:** If A is ancestor of B (B has all of A's edits + more), B is better. This is a partial order — you can compare only if one is ancestor.
4.  **Device Priority:** If still tied, prefer laptop over phone? Or prefer central? This is a tie-breaker, not a real cost.

**Rule:** Cost is *partial*, not total. Two diverged versions are incomparable. You cannot run Dijkstra to pick one. You need a merge.

### B. POLICY FILTER — *What is allowed?*

| Policy | In Knowledgebase App |
| --- | --- |
| **Allowlist** | "Only sync notes in folder `Work` to this device" (selective sync) |
| **Denylist** | "Never sync notes tagged `#private` to central" (local-only notes) |
| **Preference** | "Prefer local edits over remote edits if offline" |
| **Constraint** | "Must not sync attachments > 100MB to phone" (storage constraint) |
| **Quota** | "Only keep last 30 versions of a note" |

**Rule:** Policy runs before cost. If a note is tagged `#private`, it is denied from central *even if* central has newer version. Policy beats recency.

### C. SELECTION — *Which version to show?*

**Cases:**

1.  **One version is ancestor:** Pick descendant. Easy. `Phone v5` is ancestor of `Laptop v7` → Show v7.
2.  **Versions diverged:** Neither is ancestor. This is a conflict. You cannot pick one.
        - **Option A (Last-Writer-Wins):** Pick version with latest timestamp. Simple, but loses work. Bad for knowledgebase.
        - **Option B (Merge):** Use CRDT (Conflict-free Replicated Data Type). For text, use a CRDT that can merge character-by-character. For structured blocks (like Notion), merge block-by-block. This is the correct solution, but complex.
        - **Option C (Duplicate):** Keep both, create `Launch Plan (Conflicted Copy from Phone)`. Simple, but creates duplicates. User has to manually merge. This is what Dropbox did.
3.  **Tie:** Same version vector, same content → Identical, pick any.

**Selection rule for this app:** Use **CRDT for text** (so concurrent edits to different paragraphs merge automatically) + **Duplicate for structural conflicts** (if both rename the same note differently, keep both names as aliases and ask user).

**Stability rule:** Don't switch the displayed version every time a sync packet arrives. If user is currently editing a note, don't swap it underneath them. Show "New version available — Refresh" banner. Hysteresis: only auto-switch if user is not editing.

### D. MULTI-PATH — *Do we pick 1 or N?*

For a knowledgebase, multi-path = **replication**.

- **Single:** Show one version (the merged one).
- **Multi:** Keep N replicas (phone + laptop + central) for resilience. If central dies, laptop still has copy.
- **Distribution:** Not ECMP, but *replication factor*. "Keep 3 copies of each note" is the policy.

### E. CONSTRAINT — *Hard requirements*

- **Additive:** "Sync must complete in < 5s on Wi-Fi" — sum of fetch times.
- **Bottleneck:** "Phone storage must stay > 1GB free" — min free space.
- **Exclusion:** "Never store `#private` notes on central."
- **Inclusion:** "Must store a copy on central before deleting from phone" — ensures durability.

**Rule:** If no feasible sync exists (e.g., phone offline, central unreachable, laptop also offline), return `INFEASIBLE` — show offline banner, don't pretend sync succeeded.

## Layer 4: Execution & Forwarding — *How does sync actually happen, fast?*

### A. LOOKUP — *Find the note*

- **Exact Match:** Lookup by UUID in local DB. O(1) hash table.
- **Most-Specific:** Lookup by title. `[[Launch]]` matches `Launch Plan`, `Launch Checklist`, `Launch Retro`. Pick most specific / most recent. This is LPM for names.
- **Search:** Full-text search is lookup on inverted index: `word → [note IDs]`. Same concept as FIB, but key is word, not IP.

**Rule:** Lookup must be total. If you search for a note that doesn't exist, you must get `MISS` → Show "Create new note?" — not blank.

### B. ACTION — *What do we do with an edit?*

| Action | In Knowledgebase App |
| --- | --- |
| **Forward** | Send edit to central, central forwards to other devices |
| **Drop** | Drop sync packet if it's duplicate / old version |
| **Rewrite** | Transform edit: e.g., resolve backlinks after rename |
| **Encapsulate** | Wrap edit in sync envelope: `{note_id, version_vector, device_id, timestamp, encrypted_content}` |
| **Queue** | If offline, queue edits locally, send when online |
| **Duplicate** | On conflict, duplicate note to preserve both versions |

**Rule:** Queue must be bounded. If phone is offline for 30 days and queues 10,000 edits, you can't send all at once. You need to compact: coalesce edits to same note into one sync packet.

### C. STATE PLACEMENT — *Where does the note live?*

This is the core architecture decision for the app.

| Placement | In Knowledgebase App |
| --- | --- |
| **In Network (Central)** | Central is source of truth. Devices are caches. Update cost: central must push to all devices. |
| **In Packet (Edit)** | Edit carries its own version vector + history. Device can merge without asking central. This is CRDT. |
| **In Controller (Central)** | Central decides merge, devices just apply. Simple, but central is bottleneck. |
| **Stateless (Hash)** | Note ID = hash(content). If content changes, ID changes. No state, but you lose identity across edits. Not good for notes. |

**Hybrid that real apps use:** 
- **State in Packet for edits** (CRDT — edit carries its own causality) 
- **State in Network for storage** (central stores all notes, devices cache)
- **State in Controller for policy** (central enforces "no private notes" policy)

**Rule:** If you use CRDT (state in packet), you can sync phone ↔ laptop directly without central, and still merge correctly. That's why local sync works.

### D. DISTRIBUTION — *How to split sync?*

Not ECMP, but similar: How do you distribute sync load?

- **Hashed:** `hash(note_id) % N shards` — Shard central DB by note ID. Same note always to same shard. This is ECMP for storage.
- **Round-Robin:** Sync queue processes notes in order.
- **Weighted:** Phone syncs small notes first, large attachments later (weighted by size).

**Stickiness:** If you shard by note ID, all edits to same note go to same shard, preserving order. Same as ECMP stickiness for flows.

### E. FAILURE HANDLING — *What if sync fails?*

| Mechanism | In Knowledgebase App |
| --- | --- |
| **Pre-computed Backup** | Keep local copy. If central is unreachable, keep working locally. Sync later. |
| **Queue + Retry** | Queue edits, retry with exponential backoff. |
| **Graceful Degradation** | Show stale copy with "Offline" banner. Don't block editing. |
| **Drop + Signal** | If sync packet is duplicate, drop it silently. If sync fails permanently, signal user: "Sync failed — 3 notes not synced." |

**Rule:** Failure detection must be fast, but recovery must be dampened. If phone flaps between Wi-Fi and cellular, don't sync on every flap. Wait 2 seconds of stable connection before syncing.

**Queue limit:** If queue grows > 1000 edits or > 100MB, stop accepting new edits? No — you must never block user from editing. Instead, compact queue: merge edits to same note.

## The Full Loop for This App

Let's trace one edit:

1.  **You type on Phone (offline):** Layer 1: Note has UUID. Layer 4: Action = Queue. Edit is queued locally with version vector `Phone:6`.
2.  **You land, Phone goes online:** Layer 2: Discovery — Phone polls central. Layer 2: Freshness — Central has `Laptop:7` for same note. Phone's `Phone:6` is diverged, not ancestor.
3.  **Layer 3 Decision:** Cost says incomparable. Policy says no deny. Selection says conflict → Use CRDT merge. If CRDT can merge (different paragraphs), merge automatically. If not, create duplicate.
4.  **Layer 4 Execution:** Lookup by UUID, Action = Rewrite (merge), Encapsulate merged version, Forward to central, Central forwards to laptop.
5.  **Feedback:** Laptop receives merged version, invalidates its cached `v7`, replaces with merged `v8`.

And the user just sees: "Note updated."

---

**The punchline:** A knowledgebase app is not a "note app with sync." It's a distributed system with the same 4 layers as the internet, but the "format" is notes instead of packets, and the "topology" is devices instead of routers.

Deeper on layers for this type of app - The most interesting ones are:
- **Layer 3 Conflict Resolution:** How CRDTs actually merge text without losing work
- **Layer 2 Freshness:** How vector clocks detect divergence
- **Layer 1 Identity:** How backlinks survive renames

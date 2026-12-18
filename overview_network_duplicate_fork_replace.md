Let's lift Duplicate / Fork and Replace out of the knowledgebase app entirely and put them back into the pure taxonomy — because they are not note-app policies. They are **universal resolution policies for non-commutative operations in any distributed system**.

If you understand them here, you can apply them to networks, databases, filesystems, games, supply chains — anywhere two actors act concurrently.

## The Core Problem, Format-Agnostic

We have an object `X`. Two actors perform operations concurrently — neither saw the other's operation.

- **Actor A:** `Op_A`
- **Actor B:** `Op_B`

We need a merge function `M(Op_A, Op_B)` that is commutative, associative, idempotent.

**CRDTs work when `Op_A` and `Op_B` commute.** That is, `Op_A then Op_B == Op_B then Op_A`.

**Duplicate / Fork and Replace exist for when they *don't* commute.**

The two classic non-commutative pairs are:

1.  **Delete vs. Edit** — Delete removes the object, Edit assumes it exists.
2.  **Replace vs. Edit** — Replace discards old state, Edit builds on old state.

Both are the same root problem: **One operation invalidates the precondition of the other.**

Let's build the taxonomy for each.

## Part 1: Duplicate / Fork — *When You Can't Choose, Keep Both*

### Definition, Format-Agnostic

**Duplicate / Fork:** When two concurrent operations conflict and neither can be discarded without losing work, create two distinct objects: one preserving Op_A, one preserving Op_B. Link them with a provenance relation.

This is not a failure. It's a *valid* resolution strategy. It's the only strategy that guarantees **no work loss** and **no violation of intent**.

### The Primitive Operations

| Operation | Definition | Precondition | Effect |
| --- | --- | --- | --- |
| **Create** | Bring object into existence | Object does not exist | Object exists, version = initial |
| **Edit** | Mutate object, preserving identity | Object exists | Object exists, version = advanced |
| **Delete** | Remove object from active set | Object exists | Object is tombstoned, not active |
| **Fork** | Create a new object that is a copy of an existing object, with new identity, preserving history link | Object exists (or existed) | New object exists, with `forked_from = old_id` |

**Key insight:** Fork is not Duplicate as in "copy-paste." Fork is a *first-class operation* with its own identity and causality.

- **Duplicate:** Same content, same ID — this is a bug. Two objects with same ID diverge.
- **Fork:** Same content (at fork time), *new* ID, with a pointer to parent. This is correct. The two objects can now diverge independently without confusion.

### The Taxonomy of Fork Triggers

When do you fork? Only when operations are **concurrent and non-commutative and both are valuable**.

| Conflict Pair | Why It Doesn't Commute | Fork? | Format-Agnostic Example |
| --- | --- | --- | --- |
| **Delete vs. Edit** | Edit assumes existence, Delete removes it | Yes — Fork Edit | Network: Delete route vs. Update route. Fork = keep update as new route. |
| **Replace vs. Edit** | Replace discards old, Edit builds on old | Yes — Fork Edit | Database: Replace row vs. Update row. Fork = keep update as new row. |
| **Move vs. Move** | Move to A vs. Move to B — final location ambiguous | Yes or Pick One | File system: Move file to Folder A vs. Folder B. Fork = duplicate file in both folders. |
| **Edit vs. Edit (same field)** | Both change same field to different values | No — Use MV-Map, not Fork | Config: Two actors set `timeout=5` vs. `timeout=10`. Forking config is wrong. Keep both values in a set and let policy pick. |
| **Add vs. Remove (set)** | Add wins — they commute via OR-Set | No — CRDT handles it | Shopping cart: Add item vs. Remove item. No fork needed. |

**Rule:** Fork only when the object is **the unit of identity**. If the conflict is inside the object (same field), don't fork the object — keep both values inside the object (MV-Map). If the conflict is about the object's *existence* or *replacement*, fork the object.

### States for Fork

```
ALIVE
  ↓ (Delete concurrent with Edit)
TOMBSTONED (original)
  ↓ (Fork created)
FORKED → New object ALIVE with forked_from = original
  ↓ (User resolves)
RESOLVED (Fork kept, or Fork deleted, or Fork merged back)
```

**States:**
- `SINGLE` → One object, no fork
- `FORKED` → Two objects exist, linked by `forked_from`
- `FORK_DIVERGED` → Fork has evolved independently, cannot be auto-merged back
- `FORK_MERGED` → Fork's changes have been merged back into original (or vice versa), fork is now tombstoned
- `FORK_DISCARDED` → User chose to discard fork, work in fork is lost (but was visible, so it's intentional)

**Rules:**
1.  **Fork must have new identity.** Never reuse the old ID for the fork. The fork is a new object. This is the #1 bug in naive "duplicate" implementations — they copy the file but keep the same ID, and sync then thinks they're the same object and overwrites.
2.  **Fork must preserve provenance.** Fork must store: `forked_from_id`, `forked_at_version_vector`, `forked_by_actor`, `fork_reason = Delete_vs_Edit`. Without provenance, you can't explain why there are two objects, and you can't merge back.
3.  **Fork must be visible.** A silent fork is a bug. The user / operator must be able to discover that a fork happened. In a network, this is a log: "Route forked due to Delete vs. Update." In a knowledgebase, it's a banner. In a database, it's a conflict flag.
4.  **Fork must be mergeable or discardable.** A fork is a temporary state, not a permanent state. You need a path to resolve it: merge back, keep both permanently (promote fork to first-class object), or discard fork.
5.  **Fork must not fork infinitely.** If you fork on every conflict, and the fork itself conflicts, you get a fork tree. You need a rule: Forks can fork, but depth must be bounded, or you must coalesce forks that are identical.

### Fork in the Network Taxonomy

Let's map Fork to networking, to show it's format-agnostic:

- **BGP:** Two ASes advertise same prefix with different paths. BGP doesn't fork — it picks one (best path) and discards the other. That's Policy, not Fork. But **BGP with multiple RIBs** (e.g., VPNs) is Fork: same prefix exists in two VRFs with different paths, both kept, with different identities (Route Distinguisher). The RD is the new ID. The fork is the VRF.
- **Filesystem:** You move a file to Folder A on Laptop, move same file to Folder B on Phone, concurrently. **Dropbox forks:** It keeps file in both folders as two files with different IDs, but same content. That's Fork.
- **Git:** You delete a branch on remote, but someone pushes a commit to that branch concurrently. Git doesn't fork — it rejects the push. That's "Delete Wins." But **Git fork (GitHub fork)** is Fork: you fork the whole repo, new identity, same history, can diverge.
- **Database:** Two transactions: one deletes row, one updates row. **Postgres:** Delete wins, update is discarded (or blocked). **CouchDB / CRDT DB:** Fork — both versions kept, with conflict flag. User must resolve.
- **Supply Chain:** You cancel an order (Delete), but warehouse already shipped it (Edit). Fork: Order is cancelled in system, but shipment is a new object: "Shipment for cancelled order" that must be handled (return, or re-invoice). You don't just discard the shipment.

**Generalized rule:** Fork is the correct policy when **both operations represent real-world work that already happened**. You cannot un-ship a package. You cannot un-edit a note that was edited offline. You must preserve both realities.

### Fork vs. Other Policies — When to Choose Fork

| Policy | When to Use | Work Loss? | Intent Violation? |
| --- | --- | --- | --- |
| **Delete Wins** | Delete is authoritative, Edit is low-value, or compliance requires deletion | Yes (Edit lost) | No (Delete intent respected) |
| **Edit Wins (Resurrect)** | Edit is high-value, Delete was accidental / weak | No | Yes (Delete intent violated — object comes back) |
| **Fork** | Both are high-value, both represent real work, you can afford duplication | No | No (Both intents preserved, but duplication created) |
| **Ask User** | Both are high-value, duplication is expensive, user is available | No (if user chooses correctly) | No (User decides) |

**Decision:** If duplication cost is low (notes, files, routes), use Fork. If duplication cost is high (money, inventory, network loops), use Ask User or Delete Wins.

**In networking:** Duplication cost for a route is low — you can keep two routes in RIB. Duplication cost for a packet is high — you cannot duplicate a packet without causing a loop. That's why routers use Delete Wins / Policy for packets, but Fork for routes (multiple VRFs).

## Part 2: Replace — *When You Discard Old State, Not Edit It*

### Definition, Format-Agnostic

**Replace:** An operation that says: "The current state of object X is invalid / irrelevant. Discard it entirely and use this new state instead."

This is different from Edit.

- **Edit:** `New_State = f(Old_State, Delta)` — Edit depends on Old_State.
- **Replace:** `New_State = New_Value` — Replace does *not* depend on Old_State's content, only on its identity. It discards Old_State.

**Examples, format-agnostic:**
- **Knowledgebase:** Import file overwrites note.
- **Network:** `Replace FIB entry` — "Forget old next-hop, use this new next-hop, don't merge."
- **Database:** `PUT /users/123` vs. `PATCH /users/123`. PUT is Replace. PATCH is Edit.
- **Config:** "Replace entire config file" vs. "Change one line."
- **Game:** "Load save game" — Replace entire world state with saved state, discard current state.
- **Supply Chain:** "Cancel old order, place new order" — Replace order, not edit it.

### Why Replace Doesn't Commute

Replace vs. Edit is non-commutative because Edit assumes Old_State exists and is relevant, but Replace says Old_State is irrelevant.

- **Replace then Edit:** Replace discards old, Edit builds on new. Final = New + Edit. Correct, if Edit saw Replace.
- **Edit then Replace:** Edit builds on old, Replace discards old *and* edit. Final = Replace's new value. Edit is lost, but that's okay — Replace saw Edit and chose to discard it.
- **Concurrent Replace and Edit:** Neither saw the other. Replace didn't see Edit, so it didn't intentionally discard it. Edit didn't see Replace, so it built on old state that Replace says is invalid. What to do?

**The Replace Problem is a Causality Problem.** Replace is only safe if it *knows* what it's replacing.

### The Primitive: Replace Must Carry a Version Vector

**Rule:** Every Replace operation must carry the version vector it is replacing.

```
Replace(X, replaces_vector = V, new_value = N)
```

Meaning: "I saw X at version V, and I am replacing it with N. Any edit with version vector that is *dominated* by V was seen by me and I intentionally discarded it. Any edit that is *concurrent* with V (not dominated) was not seen by me, and must not be silently discarded."

This is the same as **optimistic concurrency control** in databases: `UPDATE ... WHERE version = V`. If version doesn't match, reject.

**States for Replace:**
- `REPLACE_INTENDED` → Replace issued, with replaces_vector
- `REPLACE_APPLIED` → Replace's vector dominated current, so Replace wins, old discarded
- `REPLACE_CONCURRENT` → Replace's vector is concurrent with current, so Replace did not see current edits
- `REPLACE_REJECTED` → Replace's vector is ancestor of current, but current has newer edits that Replace didn't see — reject or fork
- `REPLACE_FORKED` → Replace applied to original, concurrent edits forked to new object

### The 3 Policies for Replace vs. Edit

#### Policy 1: Replace Wins (Blind Overwrite)

**Logic:** Replace always wins, regardless of causality. Discard concurrent edits.

**Implementation:** `New_State = Replace_Value`, ignore version vector.

**Pros:** Simple. Predictable. User who did Replace gets what they asked for.
**Cons:** Loses work. Silent data loss. This is the classic "I imported a file and it overwrote my edits" bug.

**When to use:** When Replace is authoritative and edits are low-value, or when you have a backup. Example: **Factory reset** — Replace entire device config with factory defaults, discard all edits. That's intentional. **Deploy from Git** — Replace running config with Git version, discard manual edits. That's intentional, but you must warn.

**Format-agnostic example:** In networking, `BGP hard reset` — Replace RIB with new peer's routes, discard old. That's Blind Replace.

**Rule:** Blind Replace must be explicit and logged. User must *know* it's blind. UI should say: "This will discard all concurrent edits. Are you sure?" If you do blind replace silently, it's a bug.

#### Policy 2: Replace Rejected (Optimistic Concurrency)

**Logic:** If Replace's `replaces_vector` does not dominate current version, reject Replace. Don't apply it. Tell issuer to re-fetch and re-try.

**Implementation:** Compare vectors. If `Current` dominates `Replaces_Vector` (Current has edits Replace didn't see), reject.

**Pros:** Never loses work. Forces issuer to see latest state before replacing.
**Cons:** Annoying. User has to retry. Doesn't work offline — if you're offline, you can't know current version, so you can't replace.

**When to use:** When correctness is more important than availability, and user is online. Example: **Database `PUT` with `If-Match: ETag`** — HTTP 412 Precondition Failed if version mismatched. **Git push** — Rejected if remote has commits you didn't see.

**Format-agnostic example:** In networking, **Config commit with version check** — "I will only apply this config if current version is V." If not, reject.

#### Policy 3: Replace + Fork (Replace Wins for Original, Edit Forks)

**Logic:** Apply Replace to original object. Fork concurrent edits to a new object. Both preserved.

**Implementation:**
1.  Check if Replace's vector dominates Current. If yes, apply Replace, discard old (it was seen).
2.  If Replace's vector is concurrent with Current, apply Replace to original (original now has Replace's value), and create Fork with Current's edits (the edits Replace didn't see).

**Pros:** Never loses work. Replace intent is respected for original. Edit intent is preserved in fork.
**Cons:** Creates duplication. User must clean up fork.

**When to use:** When both Replace and Edit are high-value, and you can afford duplication. This is the **recommended policy** for most systems, including knowledgebase.

**Example in knowledgebase:**
- Laptop: Replace note with imported file. `Replaces_Vector = {P:5, L:5}`, New = "Imported content"
- Phone (concurrent, offline): Edit note. `Version = {P:6, L:5}`, Edit = "Added paragraph"
- Merge: Replace's vector `{P:5, L:5}` does *not* dominate Phone's `{P:6, L:5}`. They are concurrent.
- Result: Original note becomes "Imported content" (Replace wins). Fork created: "Launch Plan (Edits from Phone)" with Phone's paragraph. User sees banner: "Import replaced note, your edits saved as copy."

User can then merge fork back manually, or discard it.

**Example in networking:**
- Controller: Replace FIB entry for prefix `10.0.0.0/8` with new next-hop. `Replaces_Vector = v5`
- Router: Locally updated FIB entry for same prefix with a better next-hop. `Version = v6` (concurrent)
- Merge: Replace wins for main FIB, but local update is forked to a separate VRF / policy table. Operator can see both.

### Replace vs. Delete — A Special Case

Replace and Delete are similar — both discard old state. But they differ:

- **Delete:** Object should not exist.
- **Replace:** Object should exist, but with new state.

**Policy for Replace vs. Delete (concurrent):**
- If Replace and Delete are concurrent, what wins?
- **Delete Wins:** Object stays deleted. Replace is discarded. This is correct if Delete was intentional (e.g., GDPR).
- **Replace Wins (Resurrect):** Object comes back with Replace's value. This is correct if Replace represents new work (e.g., you deleted a file, but then imported a new version with same name — you want it back).
- **Fork:** Keep tombstone for original, create new object with Replace's value. This is safest: Delete intent preserved for original, Replace intent preserved in new object.

**Rule:** For Replace vs. Delete, use **Fork** unless you have a strong reason to use Delete Wins (e.g., compliance). Fork preserves both.

### The Complete Taxonomy: Fork + Replace in the 4 Layers

| Layer | Fork | Replace |
| --- | --- | --- |
| **Layer 1: Identity** | Fork creates new Identifier, preserves `forked_from` link. Old Identifier is tombstoned or kept. | Replace keeps same Identifier, but changes content. Identifier must stay same, or it's not Replace, it's Delete + Create. |
| **Layer 2: Knowledge** | Fork must propagate as "new object exists." All actors must learn about fork. If one actor doesn't learn, it will think original is still the only one. | Replace must propagate as "object at version V replaced with new value." Actors with older version must update. Actors with concurrent version must detect concurrency via version vector. |
| **Layer 3: Decision** | Fork is a Selection decision: "I cannot pick one, so I keep both." Cost is incomparable. | Replace is a Cost decision: "Replace's vector dominates or is concurrent. If concurrent, I need Fork policy." |
| **Layer 4: Execution** | Fork is an Action: `Duplicate` + `Rewrite ID` + `Forward` to all devices. Must be atomic — don't create fork without provenance. | Replace is an Action: `Rewrite` (discard old, write new). Must be atomic — don't leave half-replaced state. |

### The Decision Tree for Any Concurrent Conflict

Use this for any system — notes, routes, configs, orders, game state:

```
Are Op_A and Op_B commutative?
  → YES → CRDT Merge (union, sort, etc.)
  → NO → Are they about same object?
    → NO → No conflict, apply both.
    → YES → Is one a Delete?
      → YES → Is the other an Edit / Replace?
        → YES → Is Edit high-value?
          → YES → FORK (keep both)
          → NO → DELETE WINS (discard Edit)
    → Is one a Replace?
      → YES → Does Replace's vector dominate other's vector?
        → YES → REPLACE WINS (discard other, it was seen)
        → NO → Is other high-value?
          → YES → REPLACE + FORK (Replace original, Fork other)
          → NO → REPLACE WINS (blind, but log it)
    → Otherwise (Edit vs. Edit, same field)
      → MV-MAP (keep both values, policy picks)
```

This decision tree is format-agnostic. The nodes are operations (Create, Edit, Delete, Replace, Fork), not formats (note, packet, row, config).

---

**The punchline for Fork and Replace:**

- **CRDTs** handle the 95% case where operations commute. They are about *mechanical* merging.
- **Fork** handles the 5% case where operations don't commute and both are valuable. It's about *preserving realities*.
- **Replace** handles the case where you *intentionally* want to discard old state. It's about *declaring* that old state is irrelevant — but you must prove you saw it (via version vector), or you must fork the part you didn't see.

If you don't have Fork and Replace policies, you will either lose work (Delete Wins / Blind Replace) or you will resurrect deleted things (Edit Wins). There is no third option.

Deeper on one of these in the network taxonomy - The most useful would be:
- **Fork in BGP / Routing:** How VRFs and Route Distinguishers are literally Forks for routes
- **Replace in Config / SDN:** How `PUT` vs. `PATCH` and config versioning implement Replace policies
- **Fork in Databases:** How CouchDB / Datomic handle Delete vs. Edit with forks

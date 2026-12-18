## Lifecycle Template — *How does an object live and die?*

### Part 0: The Object in One Sentence

**Fill in:**

> An **[object]** is created by **[actor]** via **[operation]**, lives in **[namespace]**, can be **[operations]**, and is eventually **[terminal state]** after **[condition]**.

**Examples:**
- *Knowledgebase:* A **note** is created by a **device** via **Create**, lives in a **vault**, can be **edited, moved, replaced, forked, deleted**, and is eventually **garbage collected** after **30 days in Trash and all devices have acked the delete**.
- *Network:* A **route** is created by a **router** via **Advertise**, lives in a **VRF**, can be **updated, replaced, withdrawn, leaked**, and is eventually **garbage collected** after **hold timer expires and all peers have acked withdrawal**.
- *Database:* A **row** is created by a **transaction** via **Insert**, lives in a **table / tenant**, can be **updated, replaced, soft-deleted, forked (MVCC)**, and is eventually **vacuumed** after **no transaction needs that version**.
- *Config:* A **config** is created by a **controller** via **Commit**, lives in an **environment**, can be **edited, replaced, rolled back**, and is eventually **archived** after **superseded by 10 newer versions**.

If you can't write this sentence, you don't have a lifecycle — you have a pile of operations.

---

### Part 1: Identity & Namespace — *What is the object, and where does it live?*

This is a repeat of the Fork/Replace template, but now with lifecycle in mind: **Identity must survive the whole lifecycle, even after death.**

| # | Question | Your Answer |
| --- | --- | --- |
| 1.1 | **What is the Object?** | Example: `Note`, `Route`, `Row`, `Config`, `Order`, `Packet`, `File` |
| 1.2 | **What is the Local ID?** | Example: `note_id`, `prefix`, `row_id`, `config_path` |
| 1.3 | **What is the Namespace?** | Example: `vault_id`, `VRF / RD`, `tenant_id`, `environment` |
| 1.4 | **What is the Global ID?** Formula: `Namespace + Local ID` | Example: `vault_id + note_id`, `RD + prefix` |
| 1.5 | **Is ID ever reused?** | Must be: **Never.** Even after GC. If you reuse, you create confusion between old and new object. |
| 1.6 | **What is the Name?** Human label, separate from ID, mutable. | Example: `Title`, `Description` |
| 1.7 | **What is the Version?** How do you distinguish versions of the same object? | Example: `Version Vector`, `Generation`, `Revision ID`, `Commit Hash` |

**Rule:** Global ID must be stable from creation to garbage collection, *including* while tombstoned. If you delete the ID when you delete the object, you lose the ability to say "this object was deleted." You need the ID to carry the tombstone.

---

### Part 2: States — *What states can an object be in?*

This is the core. Every object has a state machine. If you don't draw it, you will have implicit states that different actors interpret differently.

**The Universal State Taxonomy**

There are only 8 kinds of states. Every system uses a subset. Pick the ones you need, and define them precisely.

| State Kind | Definition | Example in Knowledgebase | Example in Network | Example in Database |
| --- | --- | --- | --- | --- |
| **NON-EXISTENT** | Object has never been created, or ID is unknown | Note ID not yet assigned | Prefix not yet advertised | Row ID not yet inserted |
| **DRAFT / CANDIDATE** | Object exists but is not yet active / published | Note in Draft, not yet synced | Candidate Config, not yet committed | Transaction in-progress, not yet committed |
| **ACTIVE** | Object exists and is usable | Note is synced and editable | Route is in FIB and forwarding | Row is committed and readable |
| **STALE / DIVERGED** | Object exists, but there are multiple versions that haven't converged | Note has conflicting copies on Phone vs. Laptop | Route has different paths from different peers | Row has MVCC versions, transaction sees old snapshot |
| **FORKED** | Object has been forked into two objects | Note has Conflicted Copy | Route exists in two VRFs | Row has conflicting revisions in CouchDB |
| **TOMBSTONED / DELETED** | Object is deleted, but tombstone is kept to prevent resurrection | Note in Trash, tombstone kept 30 days | Route withdrawn, withdrawal kept until hold timer | Row soft-deleted, tombstone kept |
| **ARCHIVED** | Object is no longer active, but history is kept for audit | Note archived to cold storage | Old config archived | Row archived to history table |
| **GARBAGE COLLECTED** | Object and tombstone are permanently gone, ID will never be reused (but you keep a hash to prove it existed) | Note permanently deleted, ID in GC log | Route fully withdrawn, no state left | Row vacuumed, no version left |

**Fill in your State Machine:**

Draw it as a table. For each state, list: What does it mean? Who can see it? What operations are allowed in that state?

| State | Meaning | Visible To? | Allowed Operations | Example |
| --- | --- | --- | --- | --- |
| `NON-EXISTENT` |  |  | `Create` only |  |
| `DRAFT` |  |  | `Edit`, `Discard`, `Publish` |  |
| `ACTIVE` |  |  | `Edit`, `Replace`, `Delete`, `Fork`, `Move` |  |
| `STALE / DIVERGED` |  |  | `Merge`, `Fork`, `Resolve` |  |
| `FORKED` |  |  | `Merge Back`, `Keep Both`, `Discard Fork` |  |
| `TOMBSTONED` |  |  | `Restore`, `Permanently Delete`, `Fork` (if Edit vs. Delete) |  |
| `ARCHIVED` |  |  | `Restore`, `Read-Only` |  |
| `GARBAGE COLLECTED` |  |  | `None` (except audit) |  |

**Rules:**
1.  **Every object must be in exactly one state at a time, per namespace.** If an object can be in two states at once (e.g., Active in VRF-A, Tombstoned in VRF-B), that's fine — because they're different namespaces. But within one namespace, one state.
2.  **Transitions must be explicit.** You must be able to list: "From `ACTIVE`, `Delete` goes to `TOMBSTONED`. From `TOMBSTONED`, `Restore` goes to `ACTIVE`. From `TOMBSTONED`, `GC` goes to `GARBAGE COLLECTED`." If a transition is not listed, it's not allowed.
3.  **No implicit transitions.** Don't have a transition like "If no one touches it for 30 days, it becomes Archived." That's a timer, not an operation. Make it explicit: "GC job moves `TOMBSTONED` to `GARBAGE COLLECTED` after 30 days if all actors have acked."
4.  **TOMBSTONED is a state, not the absence of state.** This is the #1 lifecycle bug. People think Delete = remove from DB. Delete = move to TOMBSTONED state, keep ID + version + timestamp. If you remove it, you lose the ability to tell a stale actor "this was deleted, don't resurrect it."

**Check:** Can you draw your state machine on one page, with all transitions labeled? If you need two pages, it's too complex. Simplify.

---

### Part 3: Transitions — *How does an object move between states?*

For each transition, fill in this row. This is where Fork/Replace policies live — they are transitions.

| From → To | Trigger / Operation | Who Can Trigger? | Precondition | Effect | Is It Reversible? |
| --- | --- | --- | --- | --- | --- |
| `NON-EXISTENT → DRAFT` | `Create` | Any actor with Create permission | ID not yet used | Object created, version = initial | Yes, via `Discard Draft` |
| `DRAFT → ACTIVE` | `Publish / Commit` | Owner of draft | Version matches fork point | Object becomes visible, version advanced | Yes, via `Delete` |
| `ACTIVE → ACTIVE` | `Edit` | Any actor with Edit permission | Object is Active | Version advanced, content mutated | Yes, via `Undo / Restore previous version` |
| `ACTIVE → ACTIVE` | `Replace` | Any actor with Replace permission | `replaces_vector` dominates or is concurrent (see Fork/Replace template) | Old content discarded, new content used | Yes, via `Rollback` if history kept |
| `ACTIVE → FORKED` | `Fork` on Delete vs. Edit | System (auto) on conflict | Delete and Edit are concurrent | New object created, `forked_from` = original | Yes, via `Merge Back` or `Discard Fork` |
| `ACTIVE → TOMBSTONED` | `Delete` | Any actor with Delete permission | Object is Active | Tombstone created, content may be kept or cleared | Yes, via `Restore` within retention period |
| `TOMBSTONED → ACTIVE` | `Restore` | Any actor with Restore permission | Tombstone not yet GC'd | Object becomes Active again, version advanced | Yes, via `Delete` again |
| `TOMBSTONED → GARBAGE COLLECTED` | `GC` | System GC job | All actors have acked delete AND retention period passed | Tombstone removed, ID marked as GC'd in audit log | **No** — irreversible |
| `ACTIVE → ARCHIVED` | `Archive` | System or actor | Object is old / not accessed | Object moved to cold storage, still readable | Yes, via `Restore from Archive` |
| `FORKED → ACTIVE` | `Merge Back` | User / Operator | Fork and original can be merged | Fork is tombstoned, original now has merged content | No (fork is gone) |
| `FORKED → ACTIVE` (keep both) | `Promote Fork` | User / Operator | User decides to keep both | Fork becomes independent Active object, `forked_from` kept as provenance | No (now two independent objects) |

**Rules:**
1.  **Every transition must have a precondition.** If you don't check precondition, you get bugs. Example: `Restore` precondition is "Tombstone not yet GC'd." If you try to restore after GC, it must fail, not create a new object with same ID.
2.  **Every transition must be atomic.** Either the whole transition happens, or none of it does. Half-transition (e.g., object is both Active and Tombstoned) is a bug.
3.  **Reversible transitions must be logged.** If you can undo a transition, you must log the undo. Otherwise you can't audit.
4.  **Irreversible transitions must be explicit and confirmed.** `TOMBSTONED → GARBAGE COLLECTED` is irreversible. It must require explicit confirmation, or a system policy (e.g., "30 days have passed"), and it must be logged. Never GC silently.

**Check:** For each transition, can you answer "What happens if two actors try this transition concurrently?" If you can't, you need to go back to Fork/Replace template.

---

### Part 4: Invariants — *What must always be true?*

Invariants are the rules that must hold in *every* state, for *every* object. If an invariant is violated, you have a bug, even if the system "works."

**Fill in:**

| # | Invariant | Why It Matters | What Happens If Violated? |
| --- | --- | --- | --- |
| 4.1 | **ID never reused.** Global ID is never assigned to a different object, even after GC. | Prevents confusion between old and new object. | Stale actor thinks old object is new object. Data corruption. |
| 4.2 | **Tombstone before GC.** An object must go through TOMBSTONED before GARBAGE COLLECTED. No direct ACTIVE → GC. | Gives stale actors time to learn about delete. | Stale actor resurrects deleted object. Zombie. |
| 4.3 | **Version is monotonic per actor.** Each actor's version counter only goes up. | Allows dominance check. | Cannot detect divergence. |
| 4.4 | **Fork always has provenance.** Every fork stores `forked_from`, `forked_at_version`, `fork_reason`. | Allows merge back and audit. | Fork looks like independent object, can't explain why there are two. |
| 4.5 | **Namespace is in lookup key.** Lookup is always `(Namespace, Local ID)`, never Local ID alone. | Prevents cross-namespace leak. | Tenant A sees Tenant B's data. Security bug. |
| 4.6 | **Replace always carries version.** Replace operation always includes `replaces_vector`. | Prevents blind replace. | Silent data loss on concurrent edit. |
| 4.7 | **No object is in two Active states in same namespace.** Within one namespace, an object has one Active version. | Prevents split-brain within namespace. | Two different contents both claim to be current. |
| 4.8 | **GC requires ack.** GC only happens after all actors that could have a copy have acked delete, OR after retention period (whichever is policy). | Prevents GC while stale actor still has copy. | Stale actor re-creates object after GC, causing resurrection. |
| 4.9 | **History is append-only.** You never mutate or delete history / log entries. You only append. | Allows audit and rollback. | Cannot prove what happened. |
| 4.10 | **[Your invariant]** |  |  |

**Check:** Can you write a test that checks each invariant? If you can't test it, you can't enforce it.

---

### Part 5: Garbage Collection — *When can we safely forget?*

This is the hardest part of lifecycle, and the most skipped. Everyone designs creation. No one designs deletion of the deletion.

**Fill in:**

| # | Question | Your Answer |
| --- | --- | --- |
| 5.1 | **What is GC'd?** Tombstones, old versions, forks, archived objects, or all? | Example: `Tombstones after 30 days, old versions after 30 versions, forks after resolved` |
| 5.2 | **What is the GC Condition?** When is it safe to GC? | Must be one of: **(a)** All actors have acked delete, **(b)** Retention period has passed, **(c)** Both (a) and (b). Pick one and justify. |
| 5.3 | **What is the GC Retention Period?** How long do you keep tombstones? | Example: `30 days`, `2x max offline period`, `7 days for routes, 30 days for notes` |
| 5.4 | **How do you know all actors have acked?** | Example: `Central tracks ack vector: {Phone: acked, Laptop: acked}`, `Gossip ack`, `No ack needed, use retention only` |
| 5.5 | **What happens if a stale actor returns after GC?** It has a copy of an object that was GC'd. What does system do? | Must be: **Reject stale actor's version.** Stale actor's version is ancestor of tombstone, so it's discarded. Or: **Re-create as new object with new ID** if stale actor's edit is valuable (Fork). |
| 5.6 | **What is the GC Audit?** After GC, what do you keep to prove object existed? | Example: `Keep hash of ID + delete timestamp in audit log`, `Keep nothing, but log "GC'd ID X at time T"` |
| 5.7 | **Can GC be undone?** | Must be: **No**, after GC, restore is impossible. That's the point of GC. If you need undo after GC, your retention is too short. |
| 5.8 | **What is the GC Blast Radius?** If GC job bugs and deletes too much, how much is lost? | Example: `GC job only deletes tombstones, not active objects, so blast radius is limited to deleted objects` |

**Rules:**
1.  **GC must be conservative.** It's better to keep a tombstone too long (waste storage) than to GC too early (cause resurrection). Storage is cheap. Resurrection is expensive.
2.  **GC must be idempotent.** Running GC twice must be same as running it once. GC must not delete something that was already GC'd and then re-created.
3.  **GC must be observable.** You must be able to see: How many tombstones were GC'd? How many old versions? If GC suddenly spikes, that's a bug.
4.  **GC must not GC Active objects.** GC job must only touch Tombstoned / Archived / Resolved Forks. If it touches Active, it's a bug. Add a guard: `If state != TOMBSTONED, do not GC`.

**Example — Knowledgebase:** Tombstone kept for 30 days. GC condition is (b) retention only, because phone could be offline for 30 days and never ack. If phone returns after 31 days with an edit to a GC'd note, system treats it as: "This note was GC'd, your edit is to a deleted note, we will Fork your edit as a new note." This is safe.

**Example — Network:** Route withdrawal kept until hold timer (e.g., 90 seconds) *and* all peers have acked. If peer returns after hold timer with old route, router rejects it because its version is older than withdrawal.

---

### Part 6: Time & Retention — *How long does each state last?*

Every state has a TTL. If you don't define it, objects will stay in a state forever and you'll leak.

| State | Max Duration | What Happens on Expiry? | Example |
| --- | --- | --- | --- |
| `DRAFT` | Example: `7 days` | Auto-discard draft, or promote to Active? | Note draft auto-discarded after 7 days |
| `ACTIVE` | Example: `Unlimited` | No expiry, stays Active until Delete / Archive | Route stays Active until withdrawn |
| `STALE / DIVERGED` | Example: `24 hours` | Auto-fork if not resolved, or auto-merge with policy | Note conflict auto-forked after 24h if user hasn't resolved |
| `FORKED` | Example: `30 days` | Auto-promote to independent object if not merged | Fork becomes permanent after 30 days |
| `TOMBSTONED` | Example: `30 days` | GC to GARBAGE COLLECTED | Note in Trash auto-deleted after 30 days |
| `ARCHIVED` | Example: `1 year` | GC to GARBAGE COLLECTED, or keep forever for audit | Old config archived for 1 year, then GC'd |
| `GARBAGE COLLECTED` | Example: `Forever (audit log only)` | No further transition | ID is in audit log forever, but no state |

**Rule:** Every state except ACTIVE and GARBAGE COLLECTED must have a TTL. DRAFT, STALE, FORKED, TOMBSTONED, ARCHIVED — all must expire to something. If they don't, you'll have infinite drafts, infinite conflicts, infinite tombstones.

---

### Part 7: Concurrency in Lifecycle — *What happens when two actors trigger transitions at the same time?*

This is where Lifecycle meets Fork/Replace.

| Concurrent Transitions | Your Policy | Example |
| --- | --- | --- |
| `Delete` vs. `Edit` (both from ACTIVE) | Example: `Fork` (see Fork/Replace template) | Note: Delete vs. Edit → Fork |
| `Delete` vs. `Delete` (both from ACTIVE) | Example: `Idempotent, second Delete is no-op, tombstone stays` | Route: Two peers withdraw same route → one tombstone |
| `Replace` vs. `Edit` (both from ACTIVE) | Example: `Replace + Fork` | Config: Replace vs. Edit → Fork Edit |
| `Replace` vs. `Replace` (both from ACTIVE) | Example: `Last Replace wins if version dominates, else Fork` | Config: Two controllers replace same config → Fork |
| `Restore` vs. `GC` (TOMBSTONED → ACTIVE vs. TOMBSTONED → GC) | Example: `GC wins if retention passed, Restore fails. If retention not passed, Restore wins, GC is cancelled.` | Note: Restore vs. GC race — who wins depends on retention check at GC time |
| `Create` vs. `Create` (same ID, from NON-EXISTENT) | Example: `First Create wins, second Create is rejected or Forked with new ID` | DB: Two transactions insert same ID → one wins, one gets unique constraint violation |
| `Fork` vs. `Delete` (FORKED vs. TOMBSTONED) | Example: `Fork is independent, Delete of original does not delete Fork` | Note: Delete original does not delete Conflicted Copy |

**Rule:** For every pair of transitions that can happen concurrently, you must have a policy. If you don't, the system will pick one arbitrarily based on arrival order, and different actors will pick differently — split-brain.

---

### Part 8: The One-Page Lifecycle Summary

Fill this in last. It should be the README for any new engineer.

**My Object Lifecycle:**

- **Object:** [What?]
- **States:** [List them in order: NON-EXISTENT → DRAFT → ACTIVE → ... → GARBAGE COLLECTED]
- **Terminal State:** [GARBAGE COLLECTED — irreversible]
- **Tombstone Retention:** [How long? What condition for GC?]
- **History Retention:** [How many versions? How long?]
- **Fork Policy:** [When do we fork? What is fork provenance?]
- **Replace Policy:** [Does Replace carry version? What happens on concurrent Edit?]
- **GC Condition:** [Ack + Retention, or Retention only?]
- **Guarantee:** [What do we never do? Example: "We never GC an Active object. We never reuse an ID. We never silently discard an Edit."]

**Example — Knowledgebase Note:**
- **Object:** Note
- **States:** `NON-EXISTENT → ACTIVE → (Edited)* → TOMBSTONED (Trash) → GARBAGE COLLECTED`
- **Terminal:** GARBAGE COLLECTED, irreversible after 30 days
- **Tombstone:** 30 days, retention only (no ack needed, because phone could be offline)
- **History:** Last 30 versions kept
- **Fork:** On Delete vs. Edit, Fork Edit as new note with new ID, `forked_from` = original
- **Replace:** Replace carries version vector, on concurrent Edit, Replace + Fork
- **GC:** Retention only, 30 days
- **Guarantee:** We never reuse a note ID. We never GC an Active note. We never silently discard an edit.

**Example — Network Route:**
- **Object:** Route
- **States:** `NON-EXISTENT → ACTIVE → (Updated)* → TOMBSTONED (Withdrawn) → GARBAGE COLLECTED`
- **Terminal:** GARBAGE COLLECTED after hold timer + ack
- **Tombstone:** Hold timer 90s + ack from all peers
- **History:** Only current + previous path kept
- **Fork:** Route exists in two VRFs — that's a namespace fork, not a conflict fork
- **Replace:** Replace FIB entry only if version dominates, else reject
- **GC:** Ack + Retention
- **Guarantee:** We never leak a route between VRFs without RT. We never reuse an RD.

---

## How To Use This Template With The Fork/Replace Template

They are not separate. They are two views of the same system:

- **Lifecycle** tells you *what states* an object can be in, and *how* it moves.
- **Fork/Replace** tells you *what to do* when two actors try to move it at the same time.

**Workflow:**
1.  Fill in Lifecycle first — draw the state machine.
2.  For each transition in Lifecycle that can happen concurrently, go to Fork/Replace template and fill in the policy for that pair.
3.  If you find a transition in Lifecycle that has no Fork/Replace policy, you have a gap.

**Audit:** Take an existing system and try to fill in Part 5 (GC). If you can't answer "What is the GC condition?" or "What happens if a stale actor returns after GC?" — that's your bug. It's almost always GC.

---

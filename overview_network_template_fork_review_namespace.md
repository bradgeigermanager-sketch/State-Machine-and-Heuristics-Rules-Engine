One template you can use for *any* system — knowledgebase, network, config, database, game, supply chain, anything.

If you fill this in before you build, you will not have the classic bugs. If you fill it in after you build and find blanks, those blanks are your bugs.

## The Universal Design Template: Fork / Replace / Namespace

Use this as a checklist. For each question, you must have an answer. "We don't need that" is not an answer — it's a decision you must write down and justify.

---

### Part 0: The System in One Sentence

**Fill in:**

> This system manages **[objects]** for **[actors]**, where **[actors]** can **[operations]** concurrently, and the system must **[guarantee]**.

**Examples:**
- *Knowledgebase:* Manages **notes** for **devices** (phone, laptop), where devices can **edit, delete, replace** concurrently, and the system must **never lose work**.
- *Network:* Manages **routes** for **routers**, where routers can **advertise, withdraw, replace** concurrently, and the system must **never leak routes between tenants**.
- *Config:* Manages **configs** for **controllers and operators**, where they can **edit, replace, rollback** concurrently, and the system must **never apply a broken config**.
- *Database:* Manages **rows** for **transactions**, where transactions can **insert, update, delete** concurrently, and the system must **never lose a committed write**.

If you can't write this sentence, stop. You don't know what you're building yet.

---

### Part 1: Identity — *What is a thing?*

| # | Question | Your Answer | Why It Matters |
| --- | --- | --- | --- |
| 1.1 | **What is the Local ID?** What identifies the object *within* its namespace? | Example: `note_id`, `prefix`, `row_id`, `config_path` | Local ID can be reused in different namespaces. |
| 1.2 | **What is the Namespace?** What scopes the Local ID? | Example: `vault_id`, `VRF / RD`, `tenant_id / schema`, `branch` | This is your RD / VRF. If you don't have one, you have a single namespace — is that intentional? |
| 1.3 | **What is the Global ID?** How do you make Local ID globally unique? | Formula: `Global ID = Namespace + Local ID` Example: `vault_id + note_id`, `RD + prefix`, `tenant_id + row_id` | If Global ID is just Local ID, you will have collisions when you scale to multi-tenant. |
| 1.4 | **Is Global ID opaque?** Does it encode name, location, or meaning? | Yes / No. If No, what does it encode and what breaks when that changes? | If ID encodes name (`Work-Launch-Plan`), rename breaks it. Use UUID / opaque. |
| 1.5 | **How is ID generated?** Central registry, random UUID, hash, or sequential? | Example: `UUIDv4`, `Central sequencer`, `Content hash` | Random = no coordinator, but need collision check. Central = simple, but SPOF. |
| 1.6 | **Is ID ever reused?** What happens when an object is deleted? | Must be: **Never reused.** Tombstone for at least 2x max TTL. | Reuse creates confusion between old and new object. This is a security bug. |
| 1.7 | **What is the Name?** What is the human label, separate from ID? | Example: `Title`, `Route Description`, `Config Name` | Name is mutable. ID is not. If you use Name as ID, rename breaks everything. |

**Check:** If you deleted your Namespace (1.2) and kept only Local ID, would two different tenants collide? If yes, you need Namespace. If no, you are truly single-tenant — write that down as a deliberate decision.

---

### Part 2: Namespace / Fork — *When do we need two versions of the same thing?*

This is the VRF / Vault / Schema / Branch part.

| # | Question | Your Answer | Why It Matters |
| --- | --- | --- | --- |
| 2.1 | **What are my Namespaces?** List all namespaces in the system. | Example: `Vaults`, `VRFs`, `Tenants`, `Branches`, `Environments (prod/staging)` | Each namespace is a forked world where same Local ID can exist independently. |
| 2.2 | **What is the Namespace ID?** How do you identify a namespace? | Example: `RD = 65000:1`, `vault_id`, `tenant_id`, `branch_name` | Namespace ID must be unique and never reused — same rules as Object ID. |
| 2.3 | **How is a Namespace created?** Who can create one, and what is the cost? | Example: `User creates Vault`, `Admin creates VRF`, `App creates Tenant` | Creating a namespace should be cheap. Merging namespaces is expensive. Fork early. |
| 2.4 | **How is Lookup done?** What is the lookup key? | Must be: `(Namespace, Local ID)` Example: `(vault_id, note_id)`, `(VRF, prefix)` | If lookup key is only Local ID, you will leak across namespaces. This is the #1 multi-tenant bug. |
| 2.5 | **What is the Leak Policy?** When can an object move from Namespace A to Namespace B? | Example: `Route Target`, `Share folder`, `Cross-tenant API`, `Git merge` | Leak must be explicit. No implicit leak. If you don't have a leak policy, you have an implicit leak — which is a bug. |
| 2.6 | **What is the Fork Policy?** When do we fork an object (create a new object with new ID, linked to parent)? | Example: `On Delete vs. Edit conflict`, `On Replace vs. Edit conflict`, `On Branch creation` | Fork is for when you can't pick one. If you don't have a fork policy, you will silently discard. |
| 2.7 | **What is Fork Provenance?** What do you store on the fork? | Must store: `forked_from_id`, `forked_at_version`, `forked_by_actor`, `fork_reason` | Without provenance, you can't explain why there are two objects, and you can't merge back. |
| 2.8 | **How is a Fork resolved?** How does a fork get merged back, kept permanently, or discarded? | Example: `Merge back`, `Promote to first-class`, `Discard to Trash`, `Ask User` | A fork is a temporary state. If you have no resolution path, forks accumulate forever. |
| 2.9 | **What is the Fork Limit?** How deep can forks fork? Can a fork fork? | Example: `Max depth 3`, `Forks cannot fork`, `Unlimited but coalesce identical forks` | Unlimited forking without coalescing = fork tree explosion. |

**Check:** Take one object and put it in two namespaces with same Local ID but different content. Can your system distinguish them? Can it show both? If not, your Namespace design is broken.

---

### Part 3: Versioning — *How do we know which version is newer?*

This is the Version Vector / Generation / ETag part.

| # | Question | Your Answer | Why It Matters |
| --- | --- | --- | --- |
| 3.1 | **What is the Version?** Single integer, vector, timestamp, hash, or something else? | Example: `Version Vector: {Phone:6, Laptop:7}`, `Generation: 42`, `ETag: abc123`, `Git commit hash` | Single integer fails for multi-writer. You need vector or causal history if you have >1 writer. |
| 3.2 | **Who increments Version?** Only owner, any writer, or central sequencer? | Example: `Each device increments its own counter`, `Central increments on commit` | If multiple writers increment same counter, you need vector clocks. If only one writer, integer is fine. |
| 3.3 | **What is the Causality Rule?** How do you know if Version A dominates Version B? | Rule: `A dominates B iff for all actors, A[actor] >= B[actor] and at least one >` | If you can't define dominance, you can't detect divergence. You will use timestamp and lose work. |
| 3.4 | **What is the Timestamp Policy?** Do you use wall-clock time for ordering? | Must be: **Never use wall-clock as primary ordering.** Use it only as tie-breaker, with actor ID as final tie-breaker. | Clocks skew. If you use timestamp as primary, you will pick wrong version when clocks are skewed. |
| 3.5 | **What is the Tombstone Policy?** How long do you keep deleted objects as tombstones? | Example: `30 days`, `2x max sync TTL`, `Until all actors have seen delete` | If you garbage-collect tombstone too early, a stale actor will resurrect deleted object. |
| 3.6 | **What is the History Policy?** How many old versions do you keep? | Example: `Last 30 versions`, `All versions for 90 days`, `Only current + tombstone` | History is your undo. If you keep only current, you can't undo a bad Replace. |

**Check:** Two actors edit same object concurrently, offline. Both have version `5` before edit. After edit, both have version `6` but different content. Can your system detect that these are *different* `6`s? If you use single integer, you cannot. You need vector.

---

### Part 4: Operations — *What can actors do?*

Define each operation with its precondition, effect, and concurrency rule.

| Operation | Precondition | Effect | Concurrent With? | Your Policy |
| --- | --- | --- | --- | --- |
| **Create** | Object does not exist | Object exists, version = initial | Create (same ID) | Example: `Reject second Create, or Fork second Create with new ID` |
| **Edit** | Object exists | Object exists, version advanced, content mutated | Edit (different parts) | Example: `CRDT Merge` |
| **Edit** | Object exists | Object exists, version advanced | Edit (same field) | Example: `MV-Map, keep both, policy picks` |
| **Delete** | Object exists | Object tombstoned | Edit | **Your Delete vs. Edit Policy** (see Part 5) |
| **Delete** | Object exists | Object tombstoned | Delete | Example: `Idempotent, second Delete is no-op` |
| **Replace** | Object exists | Object exists, old content discarded, new content used | Edit | **Your Replace vs. Edit Policy** (see Part 6) |
| **Replace** | Object exists | Object exists, old discarded | Replace | Example: `Last Replace wins if version dominates, else Fork` |
| **Replace** | Object exists | Object exists, old discarded | Delete | Example: `Fork Replace as new object, keep Delete for original` |
| **Fork** | Object exists (or existed) | New object exists, with `forked_from` | Any | Example: `Fork is always allowed, creates new ID` |
| **Move** | Object exists | Object in new namespace / location | Move | Example: `Deterministic pick + save loser to history` |

**Fill in:** For each row, what is your policy? If you leave a row blank, that conflict will happen in production and you will have no policy — which means you will have a bug.

---

### Part 5: Delete vs. Edit — *The Fork Policy*

This is the most important decision in the whole template. You must pick one, and you must write it down.

| # | Question | Your Answer |
| --- | --- | --- |
| 5.1 | **When Delete and Edit are concurrent, what wins?** | Choose one: **Delete Wins** / **Edit Wins (Resurrect)** / **Fork (Both)** / **Ask User** |
| 5.2 | **Why did you choose that?** What is the cost of losing Edit vs. cost of violating Delete? | Example: `Edit is high-value (user typed for 1 hour), Delete was accidental, so Fork` Example: `Delete is compliance (GDPR), Edit must be discarded, so Delete Wins` |
| 5.3 | **If you chose Fork, what is the Fork's identity?** | New ID = ? `forked_from` = original ID `fork_reason` = `Delete_vs_Edit` |
| 5.4 | **If you chose Fork, what does the user / operator see?** | Example: `Banner: "You edited a deleted note — saved as new note"`, `Log: "Route forked due to Delete vs. Update"`, `Conflict flag in DB` |
| 5.5 | **If you chose Delete Wins, how do you prevent data loss?** | Example: `Keep Edit in Trash for 30 days`, `Log Edit to audit trail`, `Notify user that Edit was discarded` |
| 5.6 | **If you chose Edit Wins, how do you prevent resurrection?** | Example: `User must delete again explicitly`, `Show "This object was resurrected" badge` |
| 5.7 | **If you chose Ask User, what happens if user is offline / unavailable?** | Example: `Fork temporarily, ask later`, `Queue conflict until user online`, `Auto-Fork after 24h` |

**Check:** If you chose Delete Wins, can you show me the audit log where the discarded Edit is stored? If not, you are losing work silently.

---

### Part 6: Replace — *The Version-Checked Overwrite*

Replace is the most dangerous operation because it *intentionally* discards. You must constrain it.

| # | Question | Your Answer |
| --- | --- | --- |
| 6.1 | **What is Replace in your system?** | Example: `Import file overwrites note`, `Config commit`, `PUT /users/123`, `Deploy from Git`, `Load save game` |
| 6.2 | **Does Replace carry a Version Vector?** What version did the replacer see? | Must be: **Yes.** `Replace(X, replaces_vector=V, new_value=N)` If No, you are doing Blind Replace — write down why that's safe. |
| 6.3 | **What happens if Replace's version does NOT dominate current?** (i.e., concurrent Edit exists) | Choose one: **Replace Wins (Blind, log it)** / **Replace Rejected (ask to retry)** / **Replace + Fork (Replace original, Fork Edit)** |
| 6.4 | **Why did you choose that?** | Example: `Replace + Fork because both Replace (import) and Edit (user typed) are high-value` |
| 6.5 | **What is the Replace Atomicity?** Is Replace all-or-nothing? | Must be: **Yes.** Either entire new value replaces old, or none does. Half-replaced is a bug. |
| 6.6 | **What is the Rollback Policy?** Is Rollback a Replace? | Must be: **Yes.** Rollback = `Replace(X, replaces_vector=current, new_value=old_version)`. It must carry version and be version-checked. |
| 6.7 | **What is the Blind Replace Policy?** When is Blind Replace allowed, if ever? | Example: `Factory Reset only, requires explicit confirmation`, `Never allowed`, `Allowed for admin with audit log` |
| 6.8 | **What does the user / operator see on Replace?** | Example: `Diff shown before Replace`, `Banner: "This will discard 2 concurrent edits — saved as copy"`, `Log: "Replace applied, 1 edit forked"` |

**Check:** Can you Replace an object that was edited 1 second ago by someone else, offline, without seeing it? If yes, you are doing Blind Replace. Is that intentional?

---

### Part 7: Merge / Resolution — *How do concurrent edits become one?*

| # | Question | Your Answer |
| --- | --- | --- |
| 7.1 | **What is your Merge Type for Sets?** (Tags, members, checklist) | Example: `OR-Set, Add wins over concurrent Remove` |
| 7.2 | **What is your Merge Type for Sequences?** (Text, ordered lists) | Example: `Sequence CRDT (RGA), Causality + ID tie-breaker, Tombstone for delete` |
| 7.3 | **What is your Merge Type for Maps?** (Title, single-value fields) | Example: `MV-Map, keep both if concurrent, deterministic pick + history` |
| 7.4 | **What is your Merge Type for Existence?** (Object exists or not) | Example: `OR-Set, Add wins, Delete is tombstone` |
| 7.5 | **What is your Deterministic Tie-Breaker?** When two versions are tied, who wins? | Example: `Higher timestamp, then higher actor ID`, `Lower actor ID`, `Hash of content` |
| 7.6 | **What is your Stability / Hysteresis?** When do you switch displayed version? | Example: `Only if user not editing`, `Only if new version dominates by >1 edit`, `Debounce 500ms` |
| 7.7 | **Can you explain a merge?** Can you answer "Why is this the current version?" | Must be: **Yes.** You must log: `Inputs, Policy Version, Tie-Breaker, Result`. If not, you can't debug. |

---

### Part 8: Execution — *How does it actually run?*

| # | Question | Your Answer |
| --- | --- | --- |
| 8.1 | **Where does state live?** In Network / In Packet / In Controller / Stateless? | Example: `State in Network (central) + State in Packet (CRDT edit carries version)` |
| 8.2 | **What is the Lookup Key?** | Must be: `(Namespace, Local ID)` or `(Namespace, Version)` |
| 8.3 | **What is the Action Set?** | Example: `Forward, Drop, Rewrite, Queue, Fork, Replace` |
| 8.4 | **What is the Queue Policy?** When offline, how do you queue? | Example: `Bounded queue, coalesce edits to same object, max 1000 ops, compact on reconnect` |
| 8.5 | **What is the Failure Policy?** What happens when next step is dead? | Example: `Pre-computed backup, Queue + Retry with backoff, Graceful Degradation (show stale)` |
| 8.6 | **What is the Feedback Policy?** How does Execution tell Decision that a decision failed? | Example: `Invalidates candidate, triggers re-selection` |
| 8.7 | **What is the Observability?** Can you count drops, forks, replaces by reason? | Must be: **Yes.** `drop: policy_deny`, `fork: delete_vs_edit`, `replace: version_mismatch` |

---

### Part 9: The Failure Checklist — *What happens when it breaks?*

For each failure, write what your system does. If you can't, it's a bug.

| Failure | What Happens? | How Do You Detect It? |
| --- | --- | --- |
| **Actor offline for 7 days, then comes online with 1000 edits** | Example: `Queue compacts to 100 ops, syncs, forks on conflicts` |  |
| **Two actors edit same object, same field, concurrently** | Example: `MV-Map, both kept, deterministic pick, loser in history` |  |
| **Actor deletes object, another actor edits it concurrently** | Example: `Fork, per Part 5` |  |
| **Actor replaces object, another actor edits it concurrently** | Example: `Replace + Fork, per Part 6` |  |
| **Namespace ID reused for different namespace** | Example: `Collision detected via hash, reject new namespace` |  |
| **Clock skew of 5 minutes** | Example: `Timestamp not used for ordering, only vector, so no effect` |  |
| **Tombstone garbage collected too early, stale actor resurrects object** | Example: `Tombstone kept for 30 days, stale actor's edit is rejected as ancestor` |  |
| **Fork creates fork, which forks again, infinite fork tree** | Example: `Max depth 3, coalesce identical forks` |  |
| **Replace applied blindly, loses concurrent edit, user complains** | Example: `Audit log has discarded edit, can restore from history` |  |
| **Leak: Object from Namespace A appears in Namespace B** | Example: `Lookup includes namespace, so leak is impossible unless RT explicitly allows` |  |

---

### Part 10: The One-Page Summary — *Fill This In Last*

After you fill in Parts 1-9, you can write this summary. It should fit on one page and be the README for your system.

**My System:**

- **Objects:** [What are they?]
- **Namespaces:** [What are they? How is Global ID = Namespace + Local ID?]
- **Version:** [Vector / Integer / Hash? Who increments?]
- **Delete vs. Edit:** [Delete Wins / Edit Wins / Fork / Ask User] because [reason].
- **Replace vs. Edit:** [Replace Wins / Reject / Replace + Fork] because [reason].
- **Merge:** [CRDT type for Sets / Sequences / Maps]
- **Leak:** [How does an object move between namespaces? What policy?]
- **History:** [How long do we keep tombstones / old versions?]
- **Guarantee:** [What do we never do? Example: "We never silently discard an edit."]

**Example — Knowledgebase App:**
- **Objects:** Notes
- **Namespaces:** Vaults. Global ID = `vault_id + note_id`.
- **Version:** Version Vector per device.
- **Delete vs. Edit:** **Fork** because edits are high-value and delete was likely accidental / concurrent.
- **Replace vs. Edit:** **Replace + Fork** because import is high-value but so is concurrent edit.
- **Merge:** OR-Set for tags, Sequence CRDT for text, MV-Map for title.
- **Leak:** Note can move Vaults only via explicit Move, which creates new Global ID.
- **History:** Tombstones 30 days, versions 30 versions.
- **Guarantee:** We never silently discard an edit.

**Example — Network (MPLS VPN):**
- **Objects:** Routes
- **Namespaces:** VRFs. Global ID = `RD + prefix`.
- **Version:** BGP path attributes + sequence.
- **Delete vs. Edit:** **Fork** — route exists in two VRFs, both kept.
- **Replace vs. Edit:** **Replace Wins** for same VRF if version dominates, else Fork to separate VRF.
- **Merge:** Best-path selection (lexicographic).
- **Leak:** Route Target controls leak between VRFs.
- **History:** Withdrawals are tombstones, kept until all peers ack.
- **Guarantee:** We never leak a route between VRFs without RT.

---

## How To Use This Template

**For a new system:** Fill it in top to bottom, before you write code. If you can't answer a question, that's a design gap. Don't code around it — decide it.

**For an existing system:** Fill it in as an audit. Where you write "We don't know" or "We do Blind Replace," that's your bug list. Prioritize the ones in Part 5 and 6 — Delete vs. Edit and Replace — because those are the ones that lose work.

**For a review:** Ask the team to fill in Parts 5 and 6 independently. If they give different answers, you don't have a policy — you have an implicit policy that different people interpret differently. That's a bug.

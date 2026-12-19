## Consistency / Fork / Replace Template — *What happens when two actors act at once?*

### Part 0: The System in One Sentence

**Fill in:**

> This system manages **[objects]** for **[actors]**, where **[actors]** can **[operations]** concurrently, and the system must **[guarantee]**.

**Examples:**
- *Knowledgebase:* Manages **notes** for **devices**, where devices can **edit, delete, replace** concurrently, and the system must **never lose work**.
- *Network:* Manages **routes** for **routers**, where routers can **advertise, withdraw, replace** concurrently, and the system must **never leak between tenants**.
- *Config:* Manages **configs** for **controllers and operators**, where they can **edit, replace, rollback** concurrently, and the system must **never apply a broken config**.
- *Database:* Manages **rows** for **transactions**, where transactions can **insert, update, delete** concurrently, and the system must **never lose a committed write**.

**Check:** If your guarantee is "eventual consistency," write down *what* is eventually consistent, and *how long* is eventual. "Eventual" without a bound is not a guarantee.

---

### Part 1: Identity — *What is a thing?*

This is the foundation. If you get this wrong, your Fork will create duplicates with the same ID, and your Replace will overwrite the wrong object.

| # | Question | Your Answer |
| --- | --- | --- |
| 1.1 | **What is the Object?** | Example: `Note`, `Route`, `Row`, `Config`, `Order` |
| 1.2 | **What is the Local ID?** What identifies the object *within* its namespace? | Example: `note_id`, `prefix`, `row_id` |
| 1.3 | **What is the Namespace?** What scopes the Local ID? | Example: `vault_id`, `VRF / RD`, `tenant_id / schema`, `branch` |
| 1.4 | **What is the Global ID?** Formula: `Namespace + Local ID` | Example: `vault_id + note_id`, `RD + prefix`, `tenant_id + row_id` |
| 1.5 | **Is Global ID opaque?** Does it encode name, location, or meaning? | Must be: **Yes, opaque.** If it encodes name, rename breaks it. If it encodes location, move breaks it. |
| 1.6 | **How is ID generated?** | Example: `UUIDv4 (random)`, `Central sequencer`, `Hash of content + namespace` |
| 1.7 | **Is ID ever reused?** | Must be: **Never.** Even after GC. Keep a hash in audit log to prove it existed. |
| 1.8 | **What is the Name?** Human label, separate from ID, mutable. | Example: `Title`, `Description`, `Config name` |
| 1.9 | **What is the Version?** How do you distinguish versions of the same object? | See Part 3 — this is critical, don't answer with "timestamp" alone. |

**Check:** Take two objects in two different namespaces with the same Local ID. Can your system distinguish them? If your lookup key is only Local ID, you have a leak bug.

---

### Part 2: Operations — *What can actors do?*

Define each operation precisely. Don't use vague words like "update." Use the 6 canonical operations.

| Operation | Definition | Precondition | Effect | Example in Your System |
| --- | --- | --- | --- | --- |
| **Create** | Bring object into existence | Object does not exist | Object exists, version = initial | `Create note`, `Advertise route`, `Insert row` |
| **Edit** | Mutate object, preserving identity, building on old state | Object exists | Object exists, version advanced | `Edit paragraph`, `Update next-hop`, `PATCH row` |
| **Delete** | Remove object from active set | Object exists | Object is tombstoned | `Delete note`, `Withdraw route`, `Delete row` |
| **Replace** | Discard old state entirely, use new state, same identity | Object exists | Object exists, old content discarded | `Import overwrites note`, `PUT row`, `Deploy config` |
| **Fork** | Create new object, copy of existing, with new identity + provenance | Object exists (or existed) | New object exists, `forked_from` = original | `Branch`, `Conflicted Copy`, `VRF copy` |
| **Move** | Change namespace / location, preserving identity or creating new identity? | Object exists | Object in new namespace | `Move note to other Vault`, `Leak route to other VRF` |

**For each operation, fill in:**

- **Who can do it?** Which actors have permission?
- **Is it atomic?** Either whole operation happens, or none does. If not atomic, you have half-states.
- **Is it idempotent?** Doing it twice = doing it once. `Delete` should be idempotent. `Edit` is not idempotent — doing it twice applies delta twice.
- **Does it carry causality?** Does it carry the version it saw? Edit and Replace *must* carry version. Create and Delete *should* carry version if they are conditional.

**Rules:**
1.  **Edit vs. Replace must be distinct.** If your API has only `Update`, you are conflating Edit and Replace. Split them. `PATCH` = Edit, `PUT` = Replace. If you don't, you will have Replace bugs disguised as Edit bugs.
2.  **Delete is not Remove.** Delete = Move to Tombstoned state. Remove = Delete from storage. Never do Remove directly. Always go through Tombstoned.
3.  **Fork is not Duplicate.** Duplicate = same ID, same content — this is a bug. Fork = new ID, same content at fork time, + provenance. If your "duplicate" doesn't create a new ID, it's not a fork, it's a bug.

---

### Part 3: Versioning & Causality — *How do we know what happened first?*

This is the heart of consistency. If you get this wrong, you will use timestamps and lose work.

| # | Question | Your Answer |
| --- | --- | --- |
| 3.1 | **What is the Version?** | Choose one: **Single Integer** / **Version Vector** / **Lamport Clock** / **Vector Clock + Hash** / **Git-style DAG** |
| 3.2 | **Why did you choose that?** | Example: `Single writer → Integer is enough. Multi-writer → Must use Version Vector. If you have >1 writer and you use Integer, you will have false "newer" and lose work.` |
| 3.3 | **Who increments Version?** | Example: `Each actor increments only its own counter`, `Central increments on commit`, `Any actor increments global counter` |
| 3.4 | **What is the Dominance Rule?** How do you know if A dominates B? | Rule: `A dominates B iff for all actors X, A[X] >= B[X] and at least one >` If you use Single Integer: `A dominates B iff A > B` — but this is wrong for multi-writer. |
| 3.5 | **What are the Causality States?** For two versions A and B, what are the possibilities? | Must list all 4: **Identical** (same vector), **A dominates B** (A is descendant), **B dominates A** (B is descendant), **Diverged** (neither dominates — concurrent) |
| 3.6 | **What is the Timestamp Policy?** | Must be: **Never use wall-clock as primary ordering.** Use it only as tie-breaker, after version vector, with actor ID as final tie-breaker. Clock skew will break you otherwise. |
| 3.7 | **What is the Tie-Breaker?** When versions are tied / concurrent, how do you pick deterministically? | Example: `Higher timestamp, then higher actor ID`, `Lower actor ID`, `Hash of content` — Must be deterministic and same on all actors. |
| 3.8 | **What is the Tombstone Version?** What version does a tombstone carry? | Example: `Tombstone carries the version vector at delete time, +1 for deleter` |
| 3.9 | **What is the History Retention?** How many versions do you keep? | Example: `Last 30 versions`, `All versions for 90 days`, `Only current + tombstone` |

**Check:** Two actors edit same object concurrently, offline. Both start at version `{A:5, B:5}`. Actor A edits → `{A:6, B:5}`. Actor B edits → `{A:5, B:6}`. Can your system detect that these are diverged, not that one is newer? If you use single integer, both will be `v6` and you will think they are identical. That's a bug.

---

### Part 4: Commutativity — *Which operations can be reordered?*

This is the decision that determines whether you need CRDT, Fork, or Policy.

Fill in this matrix. For each pair, answer: **Do they commute?** That is, does `Op_A then Op_B == Op_B then Op_A`?

| Pair | Commutes? | Why / Why Not? | Your Merge Policy |
| --- | --- | --- | --- |
| **Edit + Edit (different parts)** | Yes | They touch different fields / paragraphs | `CRDT Merge` |
| **Edit + Edit (same field)** | No | Both change same field to different values | `MV-Map, keep both, policy picks` |
| **Edit + Delete** | No | Edit assumes existence, Delete removes it | See Part 5 |
| **Edit + Replace** | No | Edit builds on old, Replace discards old | See Part 6 |
| **Delete + Delete** | Yes | Idempotent, second Delete is no-op | `Tombstone stays` |
| **Delete + Replace** | No | Replace assumes existence, Delete removes it | See Part 6, Replace vs. Delete |
| **Replace + Replace** | No | Both discard old, second discards first's work if concurrent | `Fork or Last Wins with version check` |
| **Create + Create (same ID)** | No | Second Create would overwrite first | `Reject second, or Fork second with new ID` |
| **Move + Move** | No | Both move to different locations | `Deterministic pick + history, or Fork` |
| **Add (set) + Remove (set)** | Yes (with CRDT) | OR-Set makes them commute via unique IDs | `OR-Set, Add wins over concurrent Remove` |
| **Fork + Any** | Yes | Fork creates new object, doesn't affect original | `Fork is always allowed` |

**Rule:** If a pair does not commute, you *must* have a policy for it. If you leave it blank, the system will pick arbitrarily based on arrival order, and different actors will pick differently — split-brain.

---

### Part 5: Delete vs. Edit — *The Fork Decision*

This is the most important policy in the whole template. You must pick one, write it down, and justify it.

#### 5.1 The Choice

**Choose ONE as your default:**

| Policy | Logic | Work Loss? | Intent Violation? | When to Use |
| --- | --- | --- | --- | --- |
| **A. Delete Wins** | Delete discards concurrent Edit | Yes — Edit lost | No — Delete intent respected | Delete is compliance (GDPR), Edit is low-value, or duplication is expensive |
| **B. Edit Wins (Resurrect)** | Edit resurrects deleted object | No | Yes — Delete intent violated, object comes back | Edit is high-value, Delete was accidental / weak |
| **C. Fork (Both)** | Keep tombstone + create forked object with Edit | No | No — Both preserved, but duplication created | Both are high-value, duplication is cheap, you can afford cleanup |
| **D. Ask User** | Present both, user picks | No (if user picks correctly) | No (user decides) | Both high-value, duplication is expensive, user is available |

**Your Default:** [A / B / C / D] because [reason]

**Check:** If you chose A, can you show the audit log where the discarded Edit is stored? If not, you are losing work silently.

#### 5.2 If You Chose Fork (Recommended for Most Systems)

Fill in:

| # | Question | Your Answer |
| --- | --- | --- |
| 5.2.1 | **What is the Fork's Identity?** | New Global ID = ? Must be new, never reuse original. Example: `New UUID, forked_from = original ID` |
| 5.2.2 | **What is Fork Provenance?** What do you store on fork? | Must store: `forked_from_id`, `forked_at_version`, `forked_by_actor`, `fork_reason = Delete_vs_Edit`, `forked_at_timestamp` |
| 5.2.3 | **What does the Fork Contain?** | Example: `Fork contains Edit's content, not original's content` / `Fork contains merged content` |
| 5.2.4 | **What happens to Original?** | Example: `Original stays tombstoned` / `Original stays deleted, fork is independent` |
| 5.2.5 | **What does User / Operator See?** | Example: `Banner: "You edited a deleted note — saved as new note"`, `Log: "Route forked due to Delete vs. Update"`, `DB flag: conflicted` |
| 5.2.6 | **How is Fork Resolved?** | Example: `Merge Back`, `Promote to first-class (keep both)`, `Discard Fork`, `Ask User` |
| 5.2.7 | **What is Fork TTL?** How long can fork stay unresolved? | Example: `30 days, then auto-promote to independent` / `Unlimited until user resolves` |
| 5.2.8 | **Can Fork Fork?** Can a fork itself be forked? | Example: `Yes, max depth 3`, `No, forks cannot fork` — If yes, you need depth limit or coalescing. |

#### 5.3 If You Chose Delete Wins

Fill in:

| # | Question | Your Answer |
| --- | --- | --- |
| 5.3.1 | **Where is discarded Edit stored?** | Must be: `Audit log`, `Trash for 30 days`, `History` — If nowhere, you are losing work silently. |
| 5.3.2 | **How does user know Edit was discarded?** | Example: `Notification: "Your edit was discarded because object was deleted"` |
| 5.3.3 | **Can Edit be recovered?** | Example: `Yes, from Trash for 30 days` / `No, irreversible` — If No, why is that safe? |

#### 5.4 If You Chose Edit Wins

Fill in:

| # | Question | Your Answer |
| --- | --- | --- |
| 5.4.1 | **How do you prevent resurrection loop?** User deletes, edit resurrects, user deletes again, another edit resurrects... | Example: `User must delete again explicitly, second delete is stronger` / `Resurrection only happens once` |
| 5.4.2 | **What does user see on resurrection?** | Example: `Badge: "This object was resurrected from an edit"` |

#### 5.5 Exceptions

**Are there objects where Delete vs. Edit policy is different from default?**

Example:
- *Default:* Fork
- *Exception:* For objects in `Trash` (already deleted once), Delete Wins — second delete is permanent.
- *Exception:* For GDPR deletion, Delete Wins — compliance overrides work preservation.
- *Exception:* For high-stakes objects (legal, financial), Ask User.

Fill in your exceptions:

| Object Type / Condition | Policy | Why Different? |
| --- | --- | --- |
|  |  |  |
|  |  |  |

---

### Part 6: Replace vs. Edit / Delete — *The Version-Checked Overwrite*

Replace is the most dangerous operation because it *intentionally* discards. You must constrain it.

#### 6.1 What is Replace?

| # | Question | Your Answer |
| --- | --- | --- |
| 6.1.1 | **What is Replace in your system?** | Example: `Import file overwrites note`, `PUT /users/123`, `Deploy config from Git`, `Load save game`, `FIB Replace` |
| 6.1.2 | **How is Replace different from Edit?** | Replace discards old state. Edit builds on old state. If your API has only `Update`, you are conflating them — split it. |
| 6.1.3 | **Who can Replace?** | Example: `Only owner`, `Only controller`, `Any actor with Replace permission` |

#### 6.2 The Version Check

| # | Question | Your Answer |
| --- | --- | --- |
| 6.2.1 | **Does Replace carry a Version Vector?** | Must be: **Yes.** `Replace(X, replaces_vector=V, new_value=N)` If No, you are doing Blind Replace — write down why that's safe. |
| 6.2.2 | **What is the Check?** | `If Current dominates Replaces_Vector → Replace saw all edits, safe to apply.` `If Current is concurrent with Replaces_Vector → Replace did NOT see some edits.` `If Replaces_Vector dominates Current → Replace is based on newer version than current, apply.` |
| 6.2.3 | **What happens if Replace is concurrent with Edit?** | Choose ONE: **Replace Wins (Blind)** / **Replace Rejected** / **Replace + Fork** |

**Your Choice:** [Blind / Rejected / Replace+Fork] because [reason]

#### 6.3 If You Chose Replace + Fork (Recommended)

| # | Question | Your Answer |
| --- | --- | --- |
| 6.3.1 | **What happens to Original?** | Example: `Original gets Replace's new value` |
| 6.3.2 | **What happens to Concurrent Edit?** | Example: `Edit is forked to new object with new ID, provenance = Replace_vs_Edit` |
| 6.3.3 | **What does user see?** | Example: `Banner: "Import replaced note, your edits saved as copy"` |
| 6.3.4 | **Can Replace be undone?** | Example: `Yes, via history / rollback, because Replace is logged with old value` |

#### 6.4 If You Chose Replace Rejected

| # | Question | Your Answer |
| --- | --- | --- |
| 6.4.1 | **What error does replacer get?** | Example: `412 Precondition Failed, version mismatch, please re-fetch` |
| 6.4.2 | **What happens if replacer is offline?** | Example: `Cannot Replace offline, must be online to check version` — Is that acceptable? |
| 6.4.3 | **How does replacer retry?** | Example: `Fetch latest, merge manually, retry Replace` |

#### 6.5 If You Chose Blind Replace

| # | Question | Your Answer |
| --- | --- | --- |
| 6.5.1 | **Why is Blind Replace safe here?** | Example: `Factory Reset — intentional discard`, `Admin override with audit` |
| 6.5.2 | **What confirmation is required?** | Example: `Explicit "I know this will discard concurrent edits" checkbox` |
| 6.5.3 | **Where is discarded Edit logged?** | Must be: `Audit log with old value` — If nowhere, you are losing work silently. |

#### 6.6 Replace vs. Delete

| # | Question | Your Answer |
| --- | --- | --- |
| 6.6.1 | **What happens if Replace and Delete are concurrent?** | Choose: **Delete Wins** / **Replace Wins (Resurrect)** / **Fork** |
| 6.6.2 | **Why?** | Example: `Fork because both are high-value. Delete intent preserved for original, Replace intent preserved in fork.` |

#### 6.7 Rollback

| # | Question | Your Answer |
| --- | --- | --- |
| 6.7.1 | **Is Rollback a Replace?** | Must be: **Yes.** `Rollback = Replace(X, replaces_vector=current, new_value=old_version)` |
| 6.7.2 | **Does Rollback carry version?** | Must be: **Yes.** Otherwise Rollback is Blind Replace. |
| 6.7.3 | **What happens if Rollback is concurrent with Edit?** | Same as Replace vs. Edit — use same policy. |

---

### Part 7: Merge — *How do concurrent Edits become one?*

This is the CRDT part. For pairs that *do* commute (or can be made to commute), you merge.

| Data Type | CRDT Type | Merge Rule | Loses Work? | Example in Your System |
| --- | --- | --- | --- | --- |
| **Set** (tags, members, checklist) | OR-Set | Union, Add wins over concurrent Remove, Remove only wins if it saw Add | No | `Tags`, `Backlinks`, `Collaborators` |
| **Sequence** (text, ordered list) | Sequence CRDT (RGA / Yjs) | Causality + ID tie-breaker, Tombstone for delete, never actually delete | No (except ordering of concurrent inserts at same position is arbitrary but deterministic) | `Note text`, `Block order`, `Bullet list` |
| **Map, Single-Value** (title, folder) | MV-Map | Keep both if concurrent, policy picks one, loser in history | No if you keep both, Yes if you use LWW | `Title`, `Folder`, `Status` |
| **Map, Multi-Value** | OR-Map | Union of values | No | `Metadata` |
| **Counter** | PN-Counter | Add increments, subtract decrements, merge = sum | No | `Like count`, `Version counter` |
| **Immutable Blob** | Set of blobs | Union, never edit blob, only add/remove reference | No | `Attachments`, `Images` |
| **Existence** | OR-Set | Add wins over concurrent Remove | Depends on Delete vs. Edit policy | `Note exists?` |

**Fill in:**

- **What is your Merge for Sets?**
- **What is your Merge for Sequences?** What is your ID format for characters / blocks? What is your tombstone policy?
- **What is your Merge for Maps?** Do you use LWW (loses work) or MV-Map (keeps both)? If LWW, why is losing work safe here?
- **What is your Deterministic Tie-Breaker?** When two operations are concurrent and at same position, how do you order them? Must be same on all actors.
- **Can you explain a merge?** Can you log: `Inputs, Policy Version, Tie-Breaker, Result`? If not, you can't debug.

**Rule:** CRDTs don't solve *semantic* conflicts. They solve *mechanical* conflicts. If two people edit different paragraphs, CRDT merges and it's semantically correct. If two people edit the same sentence with different intent, CRDT will merge mechanically (interleave) but semantically it's garbage. You still need Layer 3 policy to detect semantic conflict.

---

### Part 8: Namespace Fork — *When do we need two versions of the same thing in different namespaces?*

This is the VRF / RD part, but in consistency terms.

| # | Question | Your Answer |
| --- | --- | --- |
| 8.1 | **What are your Namespaces?** | Example: `Vaults`, `VRFs`, `Tenants`, `Branches`, `Environments` |
| 8.2 | **What is Namespace ID?** | Example: `RD`, `vault_id`, `tenant_id` — Must be unique, never reused. |
| 8.3 | **How is Lookup done?** | Must be: `(Namespace, Local ID)` |
| 8.4 | **What is Leak Policy?** When can object move from Namespace A to B? | Example: `Route Target`, `Share`, `Git merge`, `Explicit Move` — Leak must be explicit. |
| 8.5 | **Is Namespace Fork different from Object Fork?** | Yes. **Namespace Fork** = Same Local ID, different Namespace, both Active. **Object Fork** = New ID, same Namespace (or new), linked by provenance. Don't confuse them. |

**Example:**
- *Namespace Fork:* `10.0.0.0/8` in VRF-A and `10.0.0.0/8` in VRF-B — same Local ID, different Namespace, both Active, no conflict.
- *Object Fork:* Note `UUID-123` deleted, edited concurrently → Fork creates `UUID-456` with `forked_from=UUID-123` — new ID, same Namespace, both Active, linked.

---

### Part 9: The Decision Tree — *Use this for every conflict*

Use this for any system. The nodes are operations, not formats.

```
Are Op_A and Op_B commutative?
  → YES → CRDT Merge (union, sort, etc.)
  → NO → Are they about same object in same namespace?
    → NO → No conflict, apply both. (Different namespaces = Namespace Fork, no conflict)
    → YES → Is one a Delete?
      → YES → Is the other an Edit / Replace?
        → YES → Use your Delete vs. Edit policy from Part 5
          → Delete Wins / Edit Wins / Fork / Ask User
    → Is one a Replace?
      → YES → Does Replace's vector dominate other's vector?
        → YES → REPLACE WINS (it saw the other, intentionally discarded it)
        → NO → Use your Replace vs. Edit policy from Part 6
          → Replace Wins (Blind, log it) / Replace Rejected / Replace + Fork
    → Otherwise (Edit vs. Edit, same field)
      → MV-MAP (keep both values, policy picks, loser in history)
```

**Check:** Can you walk through this tree for every pair in your Part 4 matrix and get a policy? If any pair leads to "I don't know," that's a gap.

---

### Part 10: Failure & Audit — *What happens when consistency breaks?*

| # | Question | Your Answer |
| --- | --- | --- |
| 10.1 | **What is the Fork Rate?** How many forks per hour is normal? What rate triggers an alert? | Example: `Normal < 1/hour, Alert > 10/hour` |
| 10.2 | **What is the Merge Rate?** How many merges per hour? |  |
| 10.3 | **What is the Replace Rate?** How many blind replaces per hour? | If blind replaces spike, someone is overwriting work. |
| 10.4 | **Can you trace one object?** Can you show all versions, forks, merges, deletes for one object, in order? | Must be: **Yes.** If not, you can't debug "Where did my edit go?" |
| 10.5 | **Can you answer "Why is this the current version?"** | Must be: **Yes.** Log: `Inputs, Policy Version, Tie-Breaker, Result` |
| 10.6 | **What is the GC Policy for Forks?** When are resolved forks GC'd? | Example: `Forks GC'd after 30 days if resolved` |
| 10.7 | **What happens if Fork Forks infinitely?** | Example: `Max depth 3, coalesce identical forks` |

---

### Part 11: The One-Page Summary

Fill this in last. It should be the README for consistency in your system.

**My Consistency:**

- **Objects:** [What?]
- **Namespaces:** [What? Global ID = Namespace + Local ID]
- **Version:** [Vector / Integer / Hash? Who increments?]
- **Delete vs. Edit:** [Delete Wins / Edit Wins / Fork / Ask User] because [reason].
- **Replace vs. Edit:** [Replace Wins / Reject / Replace + Fork] because [reason].
- **Replace vs. Delete:** [Delete Wins / Replace Wins / Fork] because [reason].
- **Merge:** [CRDT type for Sets / Sequences / Maps]
- **Leak:** [How does object move between namespaces?]
- **History:** [How long do we keep tombstones / old versions?]
- **Guarantee:** [What do we never do? Example: "We never silently discard an edit. We never do Blind Replace without audit."]

**Example — Knowledgebase:**
- Objects: Notes. Namespaces: Vaults. Global ID = `vault_id + note_id`.
- Version: Version Vector per device.
- Delete vs. Edit: **Fork** because edits are high-value.
- Replace vs. Edit: **Replace + Fork** because import is high-value but so is edit.
- Replace vs. Delete: **Fork**.
- Merge: OR-Set for tags, Sequence CRDT for text, MV-Map for title.
- Leak: Explicit Move only.
- History: Tombstones 30 days, versions 30.
- Guarantee: We never silently discard an edit.

**Example — Network (MPLS VPN):**
- Objects: Routes. Namespaces: VRFs. Global ID = `RD + prefix`.
- Version: BGP path + sequence.
- Delete vs. Edit: **Fork** — route exists in two VRFs.
- Replace vs. Edit: **Replace Wins** if version dominates, else Fork to separate VRF.
- Replace vs. Delete: **Delete Wins** (withdrawal is authoritative).
- Merge: Best-path selection (lexicographic).
- Leak: Route Target.
- History: Withdrawals kept until ack.
- Guarantee: We never leak between VRFs without RT.

---

## How To Use This With Lifecycle

They are two sides of the same coin:

- **Lifecycle** = What states can an object be in, and how does it move?
- **Consistency** = What happens when two actors try to move it at the same time?

**Workflow:**
1. Fill in Lifecycle — draw the state machine.
2. For each transition in Lifecycle that can happen concurrently, go to Consistency Part 4 and Part 5/6 and fill in the policy.
3. If you find a concurrent pair with no policy, you have a gap.

**Audit:** Take an existing system and ask: "What is your Delete vs. Edit policy?" If different people on the team give different answers, you don't have a policy — you have an implicit policy. That's a bug.

---

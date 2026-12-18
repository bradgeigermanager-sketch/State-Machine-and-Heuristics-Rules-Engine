**How do you handle an operation that is not commutative?**

CRDTs work when operations *are* commutative. Delete vs. Edit is the case where operations are *not* commutative, and you have to invent a policy to make them behave.

## Part 1: CRDT Merging — *How to make edits commute*

### The Problem, Format-Agnostic

You have a shared object. Two actors edit it concurrently, without seeing each other's edit. You need a merge function `M(A, B)` that satisfies:

1.  **Commutative:** `M(A, B) == M(B, A)` — Order of arrival doesn't matter. Phone's edit arriving first vs. Laptop's edit arriving first must give the same result.
2.  **Associative:** `M(M(A, B), C) == M(A, M(B, C))` — Grouping doesn't matter.
3.  **Idempotent:** `M(A, A) == A` — Applying same edit twice is same as once.

If your merge satisfies those three, you have a CRDT. If it doesn't, you have a conflict.

Most naive merges fail #1. Example: "Pick latest timestamp" is not commutative if clocks are skewed — A thinks its edit is newer, B thinks its edit is newer, they disagree.

### The Core Idea: Don't Edit In Place. Append Operations.

The format-agnostic trick of CRDTs is: **Never mutate. Only append an operation with a unique ID.**

Instead of storing:

```
Note = "Hello world"
```

You store:

```
Note = [ Op1: Insert("Hello", id=Phone:1), Op2: Insert(" world", id=Laptop:1) ]
```

Merging is just **union of operation sets, sorted by a deterministic order**. Since union is commutative, associative, idempotent, merge is too.

**The 3 primitives of any CRDT:**

| Primitive | What It Does | Format-Agnostic Example |
| --- | --- | --- |
| **Unique ID per operation** | Every insert / delete / update gets a globally unique ID: `(actor_id, sequence_number)` | Phone's 6th operation = `(Phone, 6)`. No two operations ever have same ID. |
| **Causality (Happens-Before)** | Operation A depends on B if A was created after seeing B. | If you edit a paragraph that you saw, your edit causally depends on the paragraph's creation. |
| **Deterministic Tie-Breaker** | If two operations are concurrent (neither depends on the other), order them by ID. | `(Phone, 6)` < `(Laptop, 7)` because `Phone < Laptop` lexicographically. Arbitrary, but deterministic. |

### Type 1: The Set CRDT — For Tags, Links, Checklists

This is the simplest CRDT, and it maps to a knowledgebase perfectly.

**Problem:** Phone adds tag `#urgent`. Laptop adds tag `#review`. Both are concurrent. What are the final tags?

**Naive:** Pick one set, lose the other.

**CRDT — Observed-Remove Set (OR-Set):**

- **State:** Set of `(element, unique_id, is_tombstoned)`
- **Add:** Add `(tag, new_id, false)`. Never add same element twice with same ID — always new ID.
- **Remove:** Don't delete. Mark as tombstoned: `(tag, id, true)`.
- **Merge:** Union of all entries. If an entry is tombstoned, it's removed. If there are two entries for same tag with different IDs, one tombstoned and one not, the non-tombstoned wins if its ID is newer than the tombstone's causality.

**Example in knowledgebase:**
- Initial: `{}` 
- Phone: Add `#urgent` with ID `(Phone, 6)` → `{(#urgent, P6, false)}`
- Laptop: Add `#review` with ID `(Laptop, 7)` → `{(#review, L7, false)}`
- Merge: Union → `{(#urgent, P6, false), (#review, L7, false)}` → Tags = `{#urgent, #review}`. Both preserved.

- Phone: Remove `#urgent` (tombstone P6) → `{(#urgent, P6, true)}`
- Laptop (concurrent, didn't see removal): Add `#urgent` again with new ID `(Laptop, 8)` → `{(#urgent, L8, false)}`
- Merge: Union → `{(#urgent, P6, true), (#urgent, L8, false)}` → Since L8 is not causally dependent on P6's tombstone (it was concurrent), L8 wins. Tag stays. This is correct: Laptop re-added it after Phone removed it, but Laptop didn't know about removal, so it should stay.

**Format-agnostic rule:** For sets, **add wins over concurrent remove**. Remove only wins if it causally *saw* the add.

**Use in knowledgebase:** Tags, backlinks, checklist items, folder members, collaborators. Anywhere you have a set.

### Type 2: The Sequence CRDT — For Text, Ordered Lists

This is the hard one. Text is ordered. You can't just union.

**Problem:** Phone inserts "Hello " at position 0. Laptop inserts "World" at position 0, concurrently. What is final order? Must be deterministic and preserve both.

**CRDT — RGA / Yjs / Automerge style:**

Don't store positions (positions shift). Store **causal order**.

Each character / block gets:
- `id = (actor, seq)`
- `left_origin` = ID of character to its left at insertion time (or null for start)
- `right_origin` = ID of character to its right at insertion time

**Example:**

Initial text: Empty. No characters.

- Phone inserts "A" at start. ID = `(Phone, 6)`, left=null, right=null.
- Laptop (concurrent, also thinks it's empty) inserts "B" at start. ID = `(Laptop, 7)`, left=null, right=null.

Merge: Both have left=null, right=null. They are concurrent inserts at same position. Tie-breaker: Sort by ID. `(Laptop, 7) < (Phone, 6)` if we sort by actor name? Or by `(actor, seq)` lexicographically. Let's say `Laptop < Phone`. So order is `B` then `A` → `"BA"`.

Both devices, when they merge, will compute the same order `"BA"`, because tie-breaker is deterministic. It doesn't matter who arrived first. Commutative.

**If Phone inserts after seeing Laptop's edit:**
- Laptop inserts "B". ID `(Laptop, 7)`.
- Phone sees "B", inserts "A" *after* "B". ID `(Phone, 8)`, left=`(Laptop, 7)`, right=null.
- Merge: "A" must come after "B" because left_origin says so. Order = `"BA"`. This respects causality.

**Deletion in Sequence CRDT:**
Never delete a character. Mark it as tombstoned. Keep it in the sequence for ordering, but don't display it.

Why? Because if Phone deletes "B" and Laptop concurrently inserts "C" after "B", Laptop's insert has `left_origin = B`. If you actually delete B, you lose the anchor for C. You need the tombstone to know where C goes.

**Example in knowledgebase:**
- Note has blocks: `[Block1, Block2, Block3]`
- Phone deletes Block2 (tombstone it). Phone also inserts Block4 after Block3.
- Laptop (concurrent) edits Block2 (adds text). Laptop didn't see delete.
- Merge: Block2 is tombstoned, but Laptop's edit to Block2 is an operation on a tombstoned block. What to do?
    - **Policy:** Edit to tombstoned block resurrects it? Or is edit discarded?
    - This is where CRDT meets Delete vs. Edit policy — see Part 2 below. Pure CRDT says: Tombstone wins if delete causally saw the edit, but if edit is concurrent with delete, edit wins (because delete didn't see edit). So Block2 would be resurrected with Laptop's edit.

**Format-agnostic rule for sequences:** Order is determined by **causality first, ID second**. Causality preserves intent ("I inserted after this"). ID breaks ties deterministically.

**Use in knowledgebase:** Note text, ordered list of blocks, ordered list of bullet points, table rows.

### Type 3: The Map CRDT — For Note Metadata, Frontmatter

A note has metadata: Title, Folder, Created Date, etc. This is a map: `key -> value`.

**Problem:** Phone changes Title to "V2". Laptop changes Title to "Final". Concurrent. Which wins?

**CRDT — Last-Writer-Wins Map (LWW-Map):**

- Each key has a value + a timestamp + a tie-breaker (actor ID).
- `Title: ("V2", timestamp=100, actor=Phone)` vs. `Title: ("Final", timestamp=101, actor=Laptop)` → Laptop wins because timestamp is higher.
- If timestamps are equal (clock skew), use actor ID as tie-breaker: `Laptop > Phone`.

**But LWW is dangerous.** It loses work. If Phone changed Title and Laptop changed Title, one is lost. That's okay for Title (it's a single field, you can recover from history), but not okay for text.

**Better: Multi-Value Map (MV-Map):**

- Keep *both* values if concurrent. `Title: {("V2", Phone), ("Final", Laptop)}`
- Merge doesn't pick one. It keeps both and marks as conflict.
- Layer 3 then has to resolve: either pick one deterministically and save loser to history, or ask user.

**Rule:** For single-value fields (Title, Folder), use **MV-Map + Policy** to resolve, not pure LWW. LWW is a policy disguised as a CRDT — it silently discards. MV-Map is honest: it says "we have a conflict, here are both."

**Use in knowledgebase:** Title, Folder, Status, Priority — any single-value metadata.

### The CRDT Taxonomy for This App

| Data Type in Knowledgebase | CRDT Type | Merge Rule | Loses Work? |
| --- | --- | --- | --- |
| **Tags, Backlinks, Checklist** | OR-Set | Union, Add wins over concurrent Remove | No |
| **Note Text, Block Order** | Sequence (RGA) | Causality + ID tie-breaker, Tombstone for delete | No (except ordering is arbitrary for concurrent inserts at same spot) |
| **Title, Folder, Single-Value Metadata** | MV-Map | Keep both if concurrent, policy resolves | No if you keep both, Yes if you use LWW |
| **Attachments, Images** | Set of immutable blobs | Union. Never edit blob, only add/remove reference. | No |
| **Note Existence** | OR-Set of notes | Add wins over concurrent remove (see Part 2) | Depends on policy |

**Key insight:** CRDTs don't solve *semantic* conflicts. They solve *mechanical* conflicts. If two people edit different paragraphs, CRDT merges mechanically and it's semantically correct. If two people edit the *same* sentence with different intent, CRDT will merge mechanically (e.g., interleave characters) but semantically it's garbage. You still need Layer 3 policy to detect semantic conflict.

## Part 2: Delete vs. Edit / Replace Policies — *When Operations Don't Commute*

Delete vs. Edit is the classic non-commutative case. Let's formalize it format-agnostically.

### The Operations

You have an object `X` with state `S`. Two concurrent operations:

- **Op1: Delete(X)** — "Remove X from the set"
- **Op2: Edit(X, new_value)** — "Change X to new_value"

What is `M(Delete, Edit)`?

If Delete and Edit were commutative, `M(Delete, Edit) == M(Edit, Delete)`. But they're not:

- **Edit then Delete:** You edit, then delete. Final = Deleted. Edit is lost, but that's okay — you deleted after editing, you knew about the edit.
- **Delete then Edit:** You delete, then edit a deleted thing. What does that mean? Either (a) Edit resurrects it, (b) Edit is ignored, (c) Edit creates a new thing.

The problem is **concurrent** Delete and Edit: Neither saw the other. So you can't order them by causality.

### The 4 Policies — Format-Agnostic Taxonomy

There are only 4 possible policies for Delete vs. Edit. Every system picks one (often implicitly, without realizing it).

#### Policy 1: Delete Wins (Tombstone Wins)

**Logic:** If an object is deleted, any concurrent edit is discarded. Delete is absolute.

**Implementation:** Keep a tombstone with a version vector. When merging, if tombstone exists and edit's causality does not *dominate* tombstone (i.e., edit didn't see delete), discard edit.

**States:**
- `ALIVE` → Object exists
- `TOMBSTONED` → Object deleted, tombstone kept for T days
- `EDIT_DISCARDED` → Edit arrived for tombstoned object, discarded, logged

**Pros:** Simple, predictable. User intent "I wanted it gone" is respected. No resurrection.
**Cons:** Loses work. If user edited on plane (offline) and another user deleted on laptop, the plane edit is lost. User will be angry.

**When to use:** For objects where delete is a strong intent, and edit is low-value. Example: **Trash / Temporary notes, or a checklist item that was completed and deleted.** Also good for **GDPR deletion** — if user requests deletion, you *must* discard concurrent edits, or you violate compliance.

**In knowledgebase:** If user deletes a note from Trash (permanent delete), Delete Wins is correct. The note is gone.

#### Policy 2: Edit Wins (Resurrection / Add Wins)

**Logic:** If an object is edited concurrently with delete, the edit resurrects it. Add wins over remove.

**Implementation:** This is the OR-Set rule. Delete is just a tombstone on the *set*. Edit is an add to the *set* with a new ID. Since add has a new ID that is not causally dependent on tombstone, it wins.

**States:**
- `ALIVE` → Object exists
- `TOMBSTONED` → Object deleted, but tombstone can be overridden by new edit
- `RESURRECTED` → Object was deleted, then edited, now alive again with edited content

**Pros:** Never loses work. The edit is preserved.
**Cons:** User intent "I wanted it gone" is violated. Deleted notes keep coming back. This is the "zombie note" problem.

**When to use:** For objects where edit is high-value and delete is weak. Example: **Collaborative document where someone deletes a paragraph while someone else is editing it.** You don't want to lose the edit.

**In knowledgebase:** If user deletes a note on Laptop while user edits same note on Phone (offline), Edit Wins would resurrect the note on Phone with the edit. User who deleted will see it come back and be confused. But at least work isn't lost.

#### Policy 3: Duplicate / Fork (Both Win, Neither Loses)

**Logic:** Don't pick. Keep both: the deleted version (as tombstone) and the edited version (as a new object).

**Implementation:** When Delete and Edit are concurrent, create a new object with a new ID for the edited version. Keep tombstone for old ID. The edited version is a fork.

**States:**
- `ORIGINAL_TOMBSTONED` → Old ID is deleted
- `FORK_CREATED` → New ID created with edited content, with a link to original: `Forked from UUID-123`
- `CONFLICT` → User must decide to keep fork or discard it

**Pros:** Never loses work, never violates delete intent for original. Both intents preserved.
**Cons:** Creates duplicates. User has to clean up. This is the Dropbox "Conflicted Copy" model.

**When to use:** When both operations are high-value and you cannot afford to lose either. This is the safest policy.

**In knowledgebase:** This is the **recommended policy for Delete vs. Edit for notes**. Example:
- Phone edits note "Launch Plan" offline.
- Laptop deletes note "Launch Plan".
- Merge: Keep tombstone for "Launch Plan" (original). Create new note "Launch Plan (Edited on Phone)" with phone's edits. Show banner: "You edited a note that was deleted. We saved your edits as a new note."

User can then decide: keep the new note, or delete it again (now intentionally, having seen it).

#### Policy 4: Ask User / Manual Resolution

**Logic:** Don't auto-resolve. Present both to user and ask: "Keep edit or keep delete?"

**Implementation:** Mark note as `CONFLICT_AWAITING_USER`. Show diff: "Laptop deleted this note. Phone edited it. Which do you want?" User picks.

**States:**
- `CONFLICT_PENDING` → Waiting for user
- `CONFLICT_RESOLVED_DELETE` → User chose delete, edit discarded (but kept in history for 30 days)
- `CONFLICT_RESOLVED_EDIT` → User chose edit, note resurrected

**Pros:** Most correct semantically. User knows intent.
**Cons:** Interrupts flow. Doesn't scale if many conflicts. User might not be available (e.g., sync happens in background).

**When to use:** For high-stakes objects where auto-resolution is risky. Example: **Legal document, financial record, or a note with many links.**

**In knowledgebase:** Use Ask User only if the note is important (has many backlinks, is in a shared folder, or has been edited by multiple people). For normal notes, use Duplicate (Policy 3) to avoid interruption.

### The Replace Policy — A Special Case

Replace is not Delete + Add. It's a distinct operation.

**Replace(X, old_value, new_value):** "I am replacing the *content* of X, not editing it incrementally."

Examples in knowledgebase:
- **Replace note content with imported file** (e.g., import from Markdown overwrites note)
- **Replace attachment** (new version of PDF)
- **Replace title** (rename is a replace of title field)

**Problem:** Replace is not commutative with Edit.

- Phone: Replace entire note with "New version from import"
- Laptop: Edit one paragraph in old version

If you merge with CRDT, you get a Frankenstein: part import + part old edit. That's wrong. Replace means "discard old, use new."

**Policy for Replace:**

Replace must be treated as **Delete of old content + Add of new content, atomically**. That is, Replace has a *causal dependency* on the old version.

- If Replace's version vector dominates Edit's vector (Replace saw Edit), Replace wins. Edit is included in Replace? No — Replace saw Edit, so Replace's new content *should* include Edit if the replacer was aware. If it doesn't, that's user error in the Replace, but Replace wins.
- If Edit is concurrent with Replace (Edit didn't see Replace, Replace didn't see Edit), then you have Delete vs. Edit again. Use Duplicate policy: Keep Replace as new version, keep Edit as fork.

**Rule:** Replace must carry the version vector it is replacing. If you replace without a version vector, you have no way to know if you saw the concurrent edit. This is why "overwrite" without version check is a bug.

**In knowledgebase:** When you import a file and choose "Replace note," the app must store: `Replace( note_id, replaces_vector = {P:5, L:5}, new_content )`. If Laptop's edit is `{P:5, L:7}` (concurrent, not seen by Replace), the system detects that Replace did not see Laptop's edit, and it must fork, not overwrite.

### The Complete Policy Table for This App

| Operation Pair (Concurrent) | Policy | Result | User Sees |
| --- | --- | --- | --- |
| **Edit Text (different paragraphs) + Edit Text** | CRDT Merge | Merged, both edits kept | Nothing, seamless |
| **Edit Text (same paragraph) + Edit Text** | CRDT Merge (char-level) | Interleaved, both kept, deterministic order | Nothing, but might be weird text — user can fix |
| **Add Tag + Add Tag** | CRDT OR-Set | Union, both tags kept | Nothing |
| **Add Tag + Remove Tag** | CRDT OR-Set (Add wins) | Tag kept (if Add is concurrent) | Nothing |
| **Edit Title + Edit Title** | MV-Map + Deterministic Pick | Pick one (higher timestamp), save loser to history | Small badge: "Title changed — see history" |
| **Move Folder + Move Folder** | MV-Map + Deterministic Pick | Pick one, save loser to history | Small badge: "Moved — see history" |
| **Delete Note + Edit Note** | **Duplicate / Fork** | Keep tombstone + create forked note with edits | Banner: "You edited a deleted note — saved as new note" |
| **Delete Note + Delete Note** | Idempotent | Tombstone, no duplicate | Nothing |
| **Replace Note + Edit Note** | **Duplicate / Fork** | Replace wins for original, Edit becomes fork | Banner: "Import replaced note, your edits saved as copy" |
| **Delete Attachment + Edit Attachment Reference** | Duplicate / Fork | Keep delete for attachment, but keep edit as new note version | Banner: "Attachment was deleted, your edit saved" |
| **Delete Folder + Add Note to Folder** | **Edit Wins (Resurrect Folder)** | Folder is resurrected with new note, because Add is new content | Folder reappears, with new note. User can delete again if wanted. |

**The Golden Rule for This App:**
- **For content (text, tags, blocks):** CRDT Merge — never lose work.
- **For existence (delete vs. edit):** Duplicate / Fork — never lose work, never violate delete for original.
- **For single-value metadata (title, folder):** Deterministic Pick + History — pick one, but keep loser recoverable.

### Why This Matters Format-Agnostically

CRDTs and Delete vs. Edit policies are not about notes. They are about **any system where two actors can act concurrently on the same object**.

- **Google Docs:** Same CRDT for text, same Delete vs. Edit policy for paragraphs.
- **Git:** Merge is CRDT-like for text, but Delete vs. Edit in Git is "Ask User" (merge conflict) — it doesn't auto-duplicate.
- **Shopping Cart:** Add item + Remove item concurrently — OR-Set, Add wins. That's why your cart sometimes has an item you removed.
- **Database:** Two transactions update same row — MV-Map + Last-Writer-Wins is the default in many DBs, but it loses work. That's why CRDT DBs (like Riak, Automerge) exist.

The format changes (note vs. doc vs. cart vs. row), but the policy taxonomy is identical.

---

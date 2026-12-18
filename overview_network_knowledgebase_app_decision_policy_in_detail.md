## Layer 3 in the Knowledgebase App — Decision & Policy in Detail

Layer 3 is where your app decides: **Given that my phone has one version, my laptop has another, and central has a third — what do I show the user, and what do I keep?**

This is the only layer the user *feels*. If you get it wrong, they lose work. If you get it right, sync feels like magic.

Let's build it from first principles, for this specific system.

### The Core Problem

You have a note, `UUID-123`, with three copies:

- **Phone:** Edited on plane, offline. Added a paragraph to the end. Version vector: `{Phone: 6, Laptop: 5, Central: 5}`
- **Laptop:** Edited at home, online. Fixed a typo in the first paragraph. Version vector: `{Phone: 5, Laptop: 7, Central: 5}`
- **Central:** Has old version. `{Phone: 5, Laptop: 5, Central: 5}`

Neither Phone nor Laptop is "newer" in absolute terms. They diverged from a common ancestor (v5). They both made progress, in different places.

Your decision layer has to answer 3 questions, in order:

1.  **Are these versions comparable?** (Can I just pick one?)
2.  **If not comparable, can I merge them automatically?**
3.  **If not mergeable, what do I do to not lose work?**

## 1. COST FUNCTION — *How do we score a version?*

For a knowledgebase, "cost" is not a number. It's a **causality relation**.

We need to define a cost function that can say: "A is better than B" only when A actually contains B's work.

### The Primitive: Version Vector

Every note doesn't have a single version number. It has a **vector**:

```
Version = { Phone: int, Laptop: int, Tablet: int, Central: int }
```

Each device increments *only its own* counter when it edits. It never increments another device's counter.

**Rule:** Version A dominates Version B if:
- For every device D, `A[D] >= B[D]`
- And for at least one device, `A[D] > B[D]`

If A dominates B, A *contains* B's history. B is an ancestor of A.

**Examples:**

- `Phone:6, Laptop:5` dominates `Phone:5, Laptop:5` → Phone's edit is descendant. Pick Phone.
- `Phone:5, Laptop:7` dominates `Phone:5, Laptop:5` → Laptop's edit is descendant. Pick Laptop.
- `Phone:6, Laptop:5` vs. `Phone:5, Laptop:7` → Neither dominates. **Incomparable.** This is divergence.

**Cost States:**
- `ANCESTOR` → This version is contained in another version
- `DESCENDANT` → This version contains another version
- `IDENTICAL` → Same vector, same content
- `DIVERGED` → Neither dominates, need merge
- `TOMBSTONED` → Version is a delete marker

**Why this matters:** If you use a single integer version (`v6` vs `v7`), you would think Laptop v7 is "newer" than Phone v6 and you'd discard Phone's work. That's data loss. Version vectors are the *only* correct cost function for a multi-writer system.

**Cost as a Tuple:**

When versions *are* comparable, we still need a tie-breaker for selection. The full cost tuple for this app is:

```
Cost = (Is_Tombstoned, Is_Diverged, Dominance, Last_Edit_Timestamp, Device_Priority)
```

Lexicographic order — first element wins:

1.  **Is_Tombstoned:** `False` beats `True`? Or vice versa? This is policy, not math. Let's define it in Policy below.
2.  **Is_Diverged:** If diverged, you cannot pick one. You must merge. This is not a cost, it's a signal to go to merge logic.
3.  **Dominance:** If A dominates B, A wins.
4.  **Timestamp:** If still tied (shouldn't happen with vectors, but can if clocks are skewed), use timestamp as tie-breaker.
5.  **Device_Priority:** Last resort tie-breaker: Laptop > Phone > Tablet. Arbitrary but deterministic.

**Rule:** Cost must be *partial*. You must allow the answer "incomparable." Any cost function that forces a total order (e.g., "always pick latest timestamp") will lose work. This is the most important rule in Layer 3 for this app.

## 2. POLICY FILTER — *What is allowed, even if it's newer?*

Policy runs *before* cost. It can veto a version even if it dominates.

For a knowledgebase, policy is about **privacy, scope, and user intent**.

### Policy Table for This App

| Policy | Logic | Example |
| --- | --- | --- |
| **Local-Only Denylist** | Notes tagged `#private` or in folder `Local Only` are denied from syncing to Central. | Phone has a `#private` note. Laptop has an older version of same note without tag. Policy says: Deny the phone version from going to Central, even though it dominates. |
| **Selective Sync Allowlist** | Device only syncs a subset. | Phone allowlist = `Work/*` only. Laptop has a note in `Personal/*` that dominates. Phone must *not* select it, even if it's newer. It stays on Laptop + Central only. |
| **Retention Constraint** | Only keep last N versions. | Central has 30 versions. New version arrives. Policy says: Delete oldest version, even though it's still valid. |
| **Attachment Size Constraint** | Phone cannot receive attachments > 50MB. | Laptop adds a 200MB video to a note. Phone's policy filter denies that *attachment*, but allows the text. You get a partial sync: text syncs, attachment shows as "Tap to download." |
| **Delete vs. Edit Preference** | What wins when one side deletes and other side edits? | This is the hardest policy. Options: (a) Delete wins (you wanted it gone), (b) Edit wins (you edited it, so you must want it back), (c) Ask user. Most apps pick (c) for safety, but that annoys users. Good apps pick: If delete is newer than edit *and* edit was made offline without seeing delete, delete wins but keep a copy in Trash for 30 days. |

**Policy States:**
- `UNFILTERED` → Not yet checked
- `ALLOWED` → Passes all policy, eligible
- `DENIED_LOCAL_ONLY` → Blocked from leaving device
- `DENIED_SIZE` → Blocked from this device, but allowed elsewhere
- `DENIED_SELECTIVE` → Not in this device's sync scope
- `QUARANTINED` → Temporarily denied because it's flapping / conflicting too often

**Rules:**
1.  **Policy is per-device, per-note.** Phone's policy is different from Laptop's policy. Central's policy is different again. You cannot have a single global policy.
2.  **Policy changes trigger re-selection.** If user adds `#private` tag to a note on Phone, Phone must immediately re-run policy filter and *withdraw* that note from Central. It doesn't wait for next sync. It sends a tombstone.
3.  **Deny must be explicit.** If a note is denied from Central, Central must not have a copy. If it already had a copy before the tag was added, you must delete it from Central and log it. Silent retention is a privacy bug.

**Decision:** What is denied even if it's newest?
- For this app: `#private` notes are denied from Central even if they are newest. That's the policy that defines the product.

## 3. SELECTION — *Which version do we show?*

This is the decision the user sees. It has 4 cases.

### Case 1: One Version Dominates — Trivial Pick

```
Phone: {P:6, L:5}
Laptop: {P:5, L:5}
Central: {P:5, L:5}
```

**Logic:** Phone dominates. Select Phone. Discard others as ancestors.

**Action:** Update Laptop and Central to Phone's version. No conflict, no user prompt.

### Case 2: Identical — No Decision

```
Phone: {P:6, L:7}
Laptop: {P:6, L:7}
```

**Logic:** Same vector. Content should be identical. If content differs despite same vector, you have a bug (hash mismatch) or a malicious device. Verify content hash. If hash matches, pick any. If hash mismatches, treat as diverged.

### Case 3: Diverged, But Mergeable — CRDT Merge

This is the magic case. The one that makes sync feel seamless.

```
Phone: {P:6, L:5} — Added paragraph at end
Laptop: {P:5, L:7} — Fixed typo at start
Common Ancestor: {P:5, L:5}
```

**Logic:** They edited *different parts* of the note. A CRDT can merge them automatically.

**How CRDT works in this app, concretely:**

Don't think of a note as a string. Think of it as a **list of blocks** (paragraphs, headings, list items). Each block has its own UUID.

- Phone added Block `B-999` (new paragraph) at end.
- Laptop edited Block `B-001` (first paragraph) — changed "teh" to "the".

Merge is just: **Union of blocks + apply edits to blocks that exist in both.**

Result: Note has Laptop's typo fix *and* Phone's new paragraph. No work lost. No user prompt.

**For text inside a block:** If both edited the *same* paragraph, you need a character-level CRDT (like Yjs or Automerge). It works by:
- Each character has an ID: `(device_id, sequence_number)`
- Insertions are ordered by ID, not by position.
- Deletions are tombstones, not removals.
- Merge = sort all characters by ID, skip tombstoned ones.

Result: If Phone inserted "hello " at position 0 and Laptop inserted "world" at position 0, CRDT will deterministically order them (e.g., by device ID) to "hello world" or "worldhello" — but it will *not* lose either. It's deterministic, so all devices converge to same result.

**Selection rule for mergeable divergence:**
- If CRDT merge succeeds and produces a version that dominates *both* inputs, select the merged version.
- Merged version vector = element-wise max: `{P:6, L:7}` — it contains both.
- No user prompt needed. This is the 95% case for a good knowledgebase.

**States:**
- `MERGEABLE` → Diverged, but CRDT can merge without conflict
- `MERGED` → Merged version created, dominates both inputs
- `MERGE_FAILED` → CRDT cannot merge (e.g., structural conflict)

### Case 4: Diverged, Not Mergeable — Conflict

This is the 5% case where you *must* involve the user or duplicate.

**Examples of non-mergeable conflicts:**

**a) Same block, same position, different intent:**
- Phone: Changed title from "Launch Plan" to "Launch Plan V2"
- Laptop: Changed title from "Launch Plan" to "Final Launch Plan"
Both edited the same field. CRDT cannot know which title the user wants. It's a semantic conflict, not a textual one.

**b) Move conflict:**
- Phone: Moved note from `Work/` to `Archive/`
- Laptop: Moved note from `Work/` to `Projects/`
Both moved it. Which folder wins? CRDT can pick one deterministically (e.g., higher device priority), but user might be surprised.

**c) Delete vs. Edit:**
- Phone: Deleted note (tombstone)
- Laptop: Edited note (offline, didn't see delete)
This is the hardest. If you pick delete, you lose laptop's work. If you pick edit, you resurrect a note user wanted gone.

**Selection logic for non-mergeable:**

You have 3 strategies, and you must pick one per conflict type — you cannot use one strategy for all.

| Strategy | Logic | When to Use | User Experience |
| --- | --- | --- | --- |
| **Duplicate** | Keep both versions as separate notes. | For delete vs. edit, and for move conflicts where both moves are meaningful. | Creates `Launch Plan (Conflicted Copy - Phone)` and `Launch Plan`. User manually merges. Annoying, but never loses work. |
| **Ask User** | Show diff, ask to pick. | For title conflicts, or when you have UI to show diff. | Best for correctness, worst for flow. User is interrupted. |
| **Deterministic Pick + Trash** | Pick one deterministically (e.g., higher timestamp), move loser to Trash / History, not delete. | For move conflicts, where you can recover from trash. | Seamless, but user might not notice. Must log it and allow undo. |

**Recommended policy for this app:**
- **Text edits:** CRDT merge (automatic)
- **Title / Folder moves:** Deterministic pick (higher timestamp wins) + keep loser as alias / in history. User can undo.
- **Delete vs. Edit:** Duplicate. Keep edited version as new note, keep delete as tombstone for original. Show banner: "You edited a note that was deleted on another device. We kept your edits as a new note." This never loses work.
- **Tag / Metadata conflicts:** Union. If Phone adds tag `#urgent` and Laptop adds tag `#review`, merged note has both tags. Metadata merges by union, not by pick.

**Conflict States:**
- `CONFLICT_DETECTED` → Diverged and not auto-mergeable
- `CONFLICT_DUPLICATED` → Both versions kept as separate notes
- `CONFLICT_AWAITING_USER` → Shown to user, waiting for choice
- `CONFLICT_RESOLVED` → User picked, or deterministic rule applied, loser moved to history
- `CONFLICT_STALE` → Conflict is old (>30 days), auto-resolve by keeping both

**Rules:**
1.  **Never silently discard.** If you cannot merge, you must duplicate or ask. Silently picking one version is data loss.
2.  **Conflict must be visible.** User must know a conflict happened, even if you auto-resolved it. Show a small badge: "Merged from Phone + Laptop" or "Conflicted copy created."
3.  **Conflict resolution must be reversible.** If you pick Laptop's title over Phone's title, Phone's title must still be in version history. User can revert.
4.  **Timestamp is a bad tie-breaker, but it's the best bad one.** Clocks are skewed. Phone clock might be 2 minutes ahead. If you use timestamp, you might pick the wrong one. That's why we use version vector first, timestamp only as last resort, and always keep history.

## 4. MULTI-PATH — *Do we keep 1 or N copies?*

For a knowledgebase, multi-path is not about load balancing. It's about **durability**.

**Decision:** Replication factor = 3 (Phone + Laptop + Central). 

- **Primary:** Central is primary for durability. If Phone and Laptop both die, Central has it.
- **Backup:** Phone and Laptop are backups for offline access. If Central dies, Laptop has it.
- **Distribution:** When a note is edited, it must be replicated to all 3. If one is offline, queue for later.

**Rule:** A note is not "saved" until it has been replicated to at least 2 places (e.g., Phone + Central, or Laptop + Central). If you only have 1 copy, it's at risk. This is why apps show "Syncing..." vs. "Synced" — Synced means replication factor reached.

## 5. CONSTRAINT — *Hard Requirements*

For this app, constraints are:

| Constraint Type | Example |
| --- | --- |
| **Additive** | Total sync time for a note must be < 2s on Wi-Fi. If it takes longer, split into chunks. |
| **Bottleneck** | Phone must have > 500MB free. If not, don't sync large attachments. Show "Tap to download." |
| **Exclusion** | Note with `#private` must never be on Central. If it is, it's a violation — delete from Central immediately. |
| **Inclusion** | Note must be encrypted before leaving device if it contains `#private` or is in `Vault` folder. |
| **Affinity** | Notes in `Work` must sync to Work Central, not Personal Central. Different central for different vaults. |

**Rule:** If no feasible version exists (e.g., Phone wants `#private` note, but Central is the only place with a newer version, and policy says Phone can't fetch from Central because Central shouldn't have it), return `INFEASIBLE`. Don't fetch it. Show "This note is not available on this device due to policy."

## 6. STABILITY — *Don't Flap The User's Note*

This is the UX part of Layer 3 that engineers forget.

**Problem:** User is editing a note on Laptop. Phone syncs a new version. If Laptop auto-switches to the new version mid-typing, user loses their cursor position, their unsaved typing, and their mind.

**Stability Rules:**
1.  **Hysteresis for display:** Only auto-switch displayed version if user is *not* editing. If user is editing, show banner: "New version available — Refresh to see." Don't switch.
2.  **Hysteresis for selection:** Only switch selection if new version dominates current by a significant amount (e.g., new version has edits from 2 devices, not just 1). Small edits can wait.
3.  **Debounce:** If 5 sync packets arrive in 1 second for the same note, don't re-run selection 5 times. Debounce for 500ms, then run once.

**States:**
- `DISPLAY_STABLE` → Showing a version, no new version pending
- `DISPLAY_STALE` → Showing old version, new version available but user is editing
- `DISPLAY_FLAPPING` → Version is changing too fast, need to debounce

## 7. The Full Decision Pipeline for This App

Here's the exact pipeline that runs every time a sync packet arrives:

```
NEW VERSION ARRIVES (from Phone, Laptop, or Central)
  ↓
[1] POLICY FILTER
    - Is this note allowed on this device? (Selective sync, #private)
    - Is this attachment too large for this device?
    - If DENIED → Stop. Do not select. Log denial.
  ↓
[2] CONSTRAINT FILTER
    - Does this version violate storage / encryption constraints?
    - If INFEASIBLE → Stop. Return INFEASIBLE.
  ↓
[3] CAUSALITY CHECK (Cost)
    - Compare version vector to current version.
    - If NEW dominates CURRENT → Select NEW. Done.
    - If CURRENT dominates NEW → Discard NEW. Done.
    - If IDENTICAL → Discard NEW (duplicate). Done.
    - If DIVERGED → Go to Merge.
  ↓
[4] MERGE (if diverged)
    - Try CRDT merge (block-level, then char-level).
    - If MERGEABLE → Create merged version, vector = max(NEW, CURRENT). Select merged.
    - If NOT MERGEABLE → Go to Conflict.
  ↓
[5] CONFLICT (if not mergeable)
    - If Delete vs Edit → Duplicate. Keep both.
    - If Title/Move → Deterministic pick + save loser to history.
    - If Metadata → Union.
    - If Ask User → Mark as CONFLICT_AWAITING_USER, show UI.
  ↓
[6] STABILITY CHECK
    - Is user editing this note? If yes → Mark as DISPLAY_STALE, show banner, don't switch.
    - If not editing → Switch display to selected version.
  ↓
SELECTED VERSION INSTALLED
  ↓
[7] FEEDBACK TO LAYER 4
    - Tell Layer 4 to forward merged version to other devices.
    - Tell Layer 2 to update version vector.
```

**Audit:** For any note, you must be able to answer: "Why is this the current version?" The answer is: "Because it dominates v5, it merged v6 from Phone and v7 from Laptop, policy allowed it, and user was not editing, so we switched."

If you can't answer that, your Layer 3 is not auditable.

---

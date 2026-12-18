The same pattern in three different clothes: **How do you keep two versions of the same thing alive, without confusing them, and how do you replace one version without losing the other?**

The pattern is: **Fork = New Identity + Provenance. Replace = Same Identity + Version Check.**

Route Distinguisher, VRF, Config Version, and Database Revision are all just different formats for the same two primitives.

## The Universal Pattern

Every system that forks or replaces needs three things:

1.  **Identity:** What is the thing?
2.  **Namespace:** In which scope does that identity live?
3.  **Version:** Which version of that thing in that namespace?

Fork changes **Namespace** (or Identity). Replace changes **Version** (keeping Identity and Namespace).

If you confuse those, you get bugs.

| Operation | Identity | Namespace | Version | Effect |
| --- | --- | --- | --- | --- |
| **Edit** | Same | Same | New (advanced) | Mutate in place |
| **Fork** | New (or Same ID, New Namespace) | New | New (copy of old at fork time) | Two things now exist |
| **Replace** | Same | Same | New (discards old) | One thing, new content |

Now let's see how each domain implements it.

## 1. Route Distinguisher (RD) + VRF — *Fork for Routes*

### The Problem, Format-Agnostic

You have a route: `10.0.0.0/8 → Next-Hop A`

Two customers both use `10.0.0.0/8` in their private networks. Customer 1's `10.0.0.0/8` is *not* Customer 2's `10.0.0.0/8`. They are different objects that happen to have the same identifier (the prefix).

If you put both in one table, you have a collision. You can't distinguish them. You will send Customer 1's traffic to Customer 2.

**This is exactly the Delete vs. Edit / Fork problem, but for identity collision, not for concurrency.**

You have two objects with same ID. You need to fork them so they can coexist.

### The Solution: RD is a Namespace Fork

**Route Distinguisher:** A 64-bit prefix that is prepended to the route to make it globally unique.

Format in networking: `RD: 65000:1` + `10.0.0.0/8` = `65000:1:10.0.0.0/8`

Format-agnostic translation:

- **Original Identity:** `10.0.0.0/8` — This is the *local* identifier, only unique within a customer.
- **Namespace:** `RD = 65000:1` — This is the fork's namespace. It says "this route lives in Customer 1's world."
- **New Global Identity:** `RD + Prefix` — This is the *global* identifier, unique across all customers.

**This is Fork, not Replace.**

- **Fork:** You did not change the route. You created a new *global* identity for it by adding a namespace. The local identity (`10.0.0.0/8`) stays the same, but the global identity is now unique.
- **Provenance:** RD encodes provenance: `65000:1` means "this route was forked from Customer 1's VRF." You can trace it back.

### VRF — *The Forked Table*

**VRF (Virtual Routing and Forwarding):** A separate routing table, with its own namespace.

Format-agnostic translation:

- **VRF = Forked Namespace.** Each VRF is a fork of the global routing table, scoped to one customer / tenant / purpose.
- **VRF has its own Layer 1, 2, 3, 4:**
    - **Layer 1 Identity:** Prefixes are only unique *within* a VRF. `10.0.0.0/8` in VRF-A is a different object from `10.0.0.0/8` in VRF-B.
    - **Layer 2 Knowledge:** Each VRF has its own topology. VRF-A doesn't know about VRF-B's topology, unless you leak routes between them.
    - **Layer 3 Decision:** Each VRF runs its own selection. VRF-A can pick Next-Hop A for `10.0.0.0/8`, VRF-B can pick Next-Hop B for same prefix. No conflict, because they're in different namespaces.
    - **Layer 4 Execution:** Lookup must include VRF. Lookup key is not just `prefix`, it's `(VRF, prefix)`. If you forget VRF in lookup, you get cross-tenant leak.

**States for VRF / RD:**
- `SINGLE_NAMESPACE` → One table, all routes share namespace. Collision = bug.
- `FORKED_NAMESPACE` → Multiple VRFs, each with its own table. Same prefix can exist in multiple VRFs.
- `LEAKED` → Route from VRF-A is intentionally imported into VRF-B (via Route Target). This is a controlled fork-merge.
- `COLLIDED` → Two routes with same RD + prefix but different content. This is a bug — RD was reused. RD must be unique per VRF.

**Rules:**
1.  **RD must be unique per VRF, never reused.** If you reuse an RD for a different VRF, you get a collision again. RD is an identifier for the *namespace*, not for the route. It must follow the Identifier rules from Layer 1: never reuse, opaque.
2.  **Lookup must include namespace.** If your lookup key is only `prefix`, you will pick the wrong route. Lookup key must be `(namespace, prefix)`. In networking, this is `(VRF, prefix)` or `(RD, prefix)`. In a database, this is `(tenant_id, row_id)`. In a knowledgebase, this is `(vault_id, note_id)`.
3.  **Leak must be explicit.** If you want VRF-A's route in VRF-B, you must explicitly import it via Route Target (RT). You don't just merge tables. RT is the *policy* that says "this fork is allowed to leak into that fork."
4.  **Fork is cheap, merge is expensive.** Creating a VRF is cheap — it's just a new table. Merging two VRFs back together is expensive — you have to resolve all collisions. This is why you fork early and merge late.

### Format-Agnostic Equivalents of RD + VRF

| Networking Format | Format-Agnostic Concept | Other Format |
| --- | --- | --- |
| **Route Distinguisher (RD)** | Namespace prefix to make local ID globally unique | **Tenant ID** in a multi-tenant DB: `tenant_id + user_id` = global ID. **Vault ID** in knowledgebase: `vault_id + note_id`. **Schema** in Postgres: `schema.table` |
| **VRF** | Forked namespace with its own table, knowledge, decision | **Schema / Namespace** in DB, **Workspace** in Notion, **Vault** in Obsidian, **Git Branch** (a forked namespace for commits) |
| **Route Target (RT)** | Policy for leaking a fork into another namespace | **Shared folder permission**, **Cross-tenant share**, **Git merge** (leak branch A into branch B) |
| **VPNv4 (RD + Prefix)** | Global identity = Namespace + Local ID | **Composite Key** in DB: `(tenant_id, id)` |

**Key insight:** A VRF is not a routing feature. It's a **Fork as a Namespace**. Any system that needs multi-tenancy needs VRFs, even if it calls them something else.

## 2. Config Versioning — *Replace with Fork for Safety*

### The Problem, Format-Agnostic

You have a config object: `Router_Config` with state `S`.

Two actors:
- **Actor A (Controller):** Wants to Replace config with new version from Git. `Replace(Config, replaces_vector=V5, new_value=S_Git)`
- **Actor B (Operator):** Manually edited config on device via CLI, offline. `Edit(Config, delta=Change_Timeout, version=V6)`

They are concurrent. Replace didn't see Edit. Edit didn't see Replace.

If you do Blind Replace, you lose Operator's edit. If you do Edit Wins, you lose Controller's intent.

This is exactly Replace vs. Edit from the previous discussion.

### The Solution: Config Versioning as Fork + Replace

Config systems have three mechanisms that map directly to Fork / Replace:

#### A. Version Vector / Generation — *The Replace Precondition*

**Format in networking:** Config generation number, or `commit-id`, or `config version`.

**Format-agnostic:** This is the `replaces_vector` from before.

- **Config has a version:** `Config_v5`, `Config_v6`
- **Replace carries the version it saw:** `Replace(Config, saw_v5, new_config)`
- **System checks:** Is current version `v5`? If yes, apply Replace. If current is `v6` (concurrent edit), Replace is concurrent — don't blindly apply.

**States:**
- `CLEAN` → Config matches last committed version
- `DIRTY` → Config has manual edits not yet committed (version diverged)
- `REPLACE_PENDING` → Replace arrived, waiting for version check
- `REPLACE_APPLIED` → Replace's version matched, applied
- `REPLACE_CONCURRENT` → Replace's version did not match, concurrent edit exists

**Rule:** Never apply Replace without checking version. If you do, you are doing Blind Replace. This is the #1 bug in config management: "I pushed from Git and it overwrote my manual fix."

#### B. Candidate / Running / Startup — *Fork as Staging*

**Format in networking:** In Junos / IOS XR, you have `Candidate Config` (fork), `Running Config` (current), `Startup Config` (persisted).

**Format-agnostic:** This is Fork as a staging area.

- **Running Config:** The current, active object. Identity = `Running`.
- **Candidate Config:** A fork of Running. Identity = `Candidate`, `forked_from = Running`, `forked_at_version = v5`.
- **You edit Candidate, not Running.** You can make many edits to Candidate, test them, discard them, without affecting Running.
- **Commit:** Commit is **Replace(Running, replaces_vector=v5, new_value=Candidate)**. It replaces Running with Candidate, *if* Running hasn't changed since you forked. If Running *has* changed (operator edited Running directly), commit is rejected — Replace is concurrent.

**This is Fork + Replace in one workflow:**

1.  **Fork:** Create Candidate as fork of Running. New namespace (`Candidate`), same content at fork time.
2.  **Edit Fork:** Edit Candidate freely. No risk to Running.
3.  **Replace:** Commit = Replace Running with Candidate. Version check ensures you didn't miss concurrent edits to Running.

**States:**
- `CANDIDATE_FORKED` → Candidate exists, diverged from Running
- `CANDIDATE_DIRTY` → Candidate has edits not yet committed
- `CANDIDATE_DISCARDED` → Candidate discarded, fork deleted, no effect on Running
- `CANDIDATE_COMMITTED` → Candidate replaced Running, fork is now merged, fork is tombstoned

**Rules:**
1.  **Fork must be isolated.** Edits to Candidate must not affect Running until commit. If they do, it's not a fork, it's an edit.
2.  **Commit must be atomic.** Either entire Candidate replaces Running, or none of it does. Half-committed config is a bug. This is why config commit is transactional.
3.  **Commit must be version-checked.** If Running changed since fork, commit must be rejected or forked again. This is Replace with version check.

**Format-agnostic equivalents:**

| Networking Format | Format-Agnostic | Other Format |
| --- | --- | --- |
| **Candidate Config** | Forked staging object | **Git Branch**, **Draft in Notion**, **Staging DB**, **Feature Branch** |
| **Running Config** | Current active object | **Main Branch**, **Published Note**, **Production DB** |
| **Commit** | Replace Running with Candidate, if version matches | **Git Merge**, **Publish**, **Deploy** |
| **Rollback** | Replace Running with previous version (Startup) | **Git Revert**, **Restore from History**, **Undo** |

**Rollback is Replace, not Edit.** Rollback says: "Discard current state, replace with old state." It must carry a version vector: "I am rolling back to v3, discarding v4 and v5." If someone edited v5 concurrently, rollback must fork that edit, not discard it.

#### C. Config Diff / Merge — *Fork Resolution*

When Replace is concurrent, you have two configs: Running (with manual edit) and Candidate (from Git). You need to resolve.

**Options:**
- **Replace Wins (Blind):** Discard manual edit. This is what `git push --force` does. Dangerous.
- **Fork (Keep Both):** Keep Running as `Running-Manual`, keep Candidate as `Candidate-Git`. Operator manually merges. This is what `git` does when you have a merge conflict — it creates a conflicted file (a fork) and asks you to resolve.
- **Ask User:** Show diff, ask to pick. This is what a config UI does: "Running has manual change to timeout. Git has change to timeout. Which do you want?"

**Rule:** For config, **Ask User** is often the right policy, because config errors can take down the network. You don't want to auto-merge config and get a broken config. For notes, auto-merge is fine. For config, ask.

## 3. Databases — *Fork / Replace as First-Class Operations*

Databases are the purest example, because they have to handle Fork / Replace at scale, with formal guarantees.

### A. Multi-Version Concurrency Control (MVCC) — *Fork for Reads*

**Format:** Postgres, MySQL InnoDB, etc. Every row has multiple versions.

**Format-agnostic:** MVCC is **Fork for Reads**.

- **Row:** Identity = `row_id`. Namespace = `table`.
- **Version:** Each update creates a new version, with a transaction ID. Old version is not discarded immediately — it's kept as a fork.
- **Read:** A transaction reads the version that was current when it started. It doesn't see concurrent edits. That's a fork: the transaction sees a *snapshot* (a fork) of the DB at a point in time.
- **Write:** A transaction writes a new version. If two transactions write concurrently, one wins (or one is rejected).

**States:**
- `COMMITTED` → Version is visible to all
- `IN-PROGRESS` → Version is in a transaction, not yet visible (a fork)
- `ABORTED` → Transaction failed, version is tombstoned, fork discarded
- `VACUUMED` → Old version is no longer needed by any transaction, can be garbage collected

**Rules:**
1.  **Fork for reads is cheap.** Creating a snapshot is cheap — it's just a version number. You don't copy the whole DB.
2.  **Fork must be garbage collected.** Old versions must be vacuumed when no transaction needs them. If you don't vacuum, you leak storage. This is the same as tombstone garbage collection in CRDTs.
3.  **Write-write conflict is Replace vs. Edit.** Two transactions update same row concurrently. One must win. In MVCC, the second writer is *rejected* (Replace Rejected policy) — it must retry. In CRDT DBs (CouchDB, Riak), the second writer *forks* — both versions kept, with conflict flag.

### B. CouchDB / Datomic / CRDT DBs — *Fork as Conflict*

**Format:** CouchDB keeps conflicting revisions. Datomic keeps entire history as immutable facts.

**Format-agnostic:** These DBs implement **Fork as the default** for Delete vs. Edit and Replace vs. Edit.

- **Document:** Identity = `doc_id`. Namespace = `database`.
- **Revision:** Each edit creates a new revision with a new ID: `doc_id + rev_id`. Rev ID is like a version vector.
- **Conflict:** If two actors edit same doc concurrently, CouchDB keeps *both* revisions. It marks the doc as `conflicted`. It does not pick one. It forks.
- **Resolution:** Application must pick one revision as winner, or merge them. The loser is not deleted — it's kept in history, but marked as non-winning.

**States:**
- `SINGLE_REVISION` → One version, no conflict
- `CONFLICTED` → Multiple revisions, forked, awaiting resolution
- `RESOLVED` → One revision chosen as winner, others kept as history but not active

**Rule:** In CouchDB, **Fork is the default, not the exception.** The DB never loses work. It always forks on conflict. The application must resolve. This is the safest policy, but it pushes complexity to the application.

### C. Event Sourcing — *Replace as Append, Never Delete*

**Format:** Instead of storing current state, store a log of events: `Created, Edited, Edited, Deleted, Replaced`.

**Format-agnostic:** Event Sourcing is **Replace implemented as Fork + Append**.

- **State is derived:** Current state = fold all events. You never mutate state in place. You append a new event.
- **Replace:** Replace is just an event: `Replaced(new_value)`. It doesn't delete old events. Old events are still in the log. You can replay to any point in time.
- **Delete:** Delete is just an event: `Deleted`. It doesn't delete old events. You can un-delete by appending `Undeleted` or by replaying to before Delete.
- **Fork:** If two actors append events concurrently, you have two branches of the log. You need to merge logs. This is exactly the CRDT problem, but for event logs.

**States:**
- `APPENDED` → Event appended to log
- `REPLAYED` → State derived from log up to point X
- `SNAPSHOTTED` → State at point X is materialized for fast reads (a fork of the log)

**Rules:**
1.  **Log is append-only.** Never mutate or delete events. If you do, you lose history and you can't audit.
2.  **Replace is an event, not a mutation.** `Replaced` event says "discard previous state *for purposes of current state*, but keep history." This is how you get both Replace semantics and auditability.
3.  **Fork is a branch in the log.** If two actors append concurrently, you have a branch. You must merge branches. This is Git's model.

### D. The Database Taxonomy for Fork / Replace

| DB Feature | Format-Agnostic Operation | Fork / Replace? |
| --- | --- | --- |
| **MVCC Snapshot** | Fork for reads | Fork — new snapshot, same data at point in time |
| **Transaction** | Fork for writes, then Replace on commit | Fork (in-progress) + Replace (commit if version matches) |
| **Optimistic Locking (Version Check)** | Replace with version check | Replace — reject if concurrent |
| **CouchDB Conflict** | Fork on concurrent edit | Fork — keep both revisions |
| **Event Sourcing** | Append-only log, Replace is event | Replace as event, Fork as branch |
| **Soft Delete** | Mark as deleted, keep row | Delete as tombstone, not hard delete — allows Fork / Undelete |
| **Hard Delete** | Actually remove row | Delete Wins — loses work, cannot fork |
| **Upsert (INSERT ... ON CONFLICT)** | Create or Replace | Replace if exists, Create if not — must be atomic |

## The Unified Taxonomy: RD / VRF / Config / DB

Let's put it all in one table, format-agnostic:

| Concept | Networking Format | Config Format | Database Format | Knowledgebase Format | Format-Agnostic Definition |
| --- | --- | --- | --- | --- | --- |
| **Namespace Fork** | VRF | Candidate Config | Schema / Tenant | Vault / Workspace | New namespace where same local ID can exist independently |
| **Global ID** | RD + Prefix | Config Path + Version | Tenant ID + Row ID | Vault ID + Note ID | Namespace + Local ID = Globally Unique |
| **Fork for Edit** | VRF Leaking (RT) | Branch / Candidate | MVCC Snapshot | Conflicted Copy | Create new object with new ID, linked to parent |
| **Replace** | FIB Replace | Commit | UPDATE with Version Check | Replace Note Content | Discard old state, use new, same ID, version-checked |
| **Blind Replace** | Hard Reset | `push --force` | `UPDATE` without `WHERE version=` | Import without version check | Replace without version check — loses concurrent edits |
| **Version Check** | Config Generation | `If-Match: ETag` | Optimistic Locking | Version Vector Check | Replace only if `current == replaces_vector` |
| **Tombstone** | Route Withdrawal | Config Delete | Soft Delete | Note in Trash | Mark as deleted, keep marker to prevent resurrection |
| **Leak / Merge** | Route Target | Merge Branch | Merge Transaction | Merge Fork Back | Explicit policy to copy from one namespace to another |

### The 3 Rules That Apply Everywhere

**Rule 1: Identity is Namespace + Local ID.**
Never use Local ID alone as global ID. Always include namespace. If you do, you get collisions. RD, Tenant ID, Vault ID, Schema — all are namespaces.

**Rule 2: Replace must carry version.**
Never do Blind Replace. Always carry the version you saw. If you don't, you will lose concurrent edits and you won't know it. Config generation, ETag, version vector — all are version checks.

**Rule 3: Fork must have new identity + provenance.**
Never duplicate with same ID. Always create new ID and store `forked_from`. If you don't, sync / merge will confuse fork with original and overwrite. VRF with new RD, DB with new revision ID, Git branch with new name, Knowledgebase with new UUID — all are new identities with provenance.

---

If you internalize those three rules, you can design any system — network, config, DB, or knowledgebase — and you will never have the classic bugs: cross-tenant leak, lost edit on import, or zombie note that keeps coming back.

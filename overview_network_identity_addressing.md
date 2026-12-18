#1: Identity & Addressing**

## 1. The Problem

You have a system with many things. You need to:
- Refer to a thing
- Find a thing
- Prove a thing is *that* thing
- Move a thing without breaking references to it

Those are four different problems. Most systems fail because they try to solve all four with one field.

## 2. The Three Primitives

Every system needs three distinct kinds of labels. They are not interchangeable.

### A. NAME — *What is it?*

**Definition:** A human-meaningful, human-assigned label used for reference and discovery.

**Properties:**
- **For humans:** Must be memorable, pronounceable, meaningful
- **Unstable:** Can change if the thing is renamed, rebranded, or moved to a different namespace
- **Hierarchical or flat:** Hierarchy helps delegation, flat helps uniqueness
- **Not unique globally unless you enforce it:** Two people can be named "Alex Smith"

**States:**
- `UNNAMED` → Thing exists but has no referenceable label
- `NAMED` → Has at least one name
- `ALIASED` → Has multiple names pointing to same thing
- `RENAMED` → Old name is deprecated, new name is canonical
- `DELETED` → Name is tombstoned, must not be reused immediately

**Rules:**
1.  **Name ≠ Thing.** Deleting a name must not delete the thing. Deleting a thing must tombstone its names.
2.  **Scope rule:** A name only has to be unique within its scope. `photos/vacation.jpg` is unique in `/home/alex/`, not in the world.
3.  **Alias rule:** If you allow aliases, you must define which one is canonical. Otherwise you get split-brain: two names for same thing diverge.
4.  **Rename rule:** Rename is not an update. It's `Create new binding + Deprecate old binding + Redirect`. If you do it as an in-place overwrite, you break anyone caching the old name.

**Decision:** What is your naming structure?
- **Hierarchical:** `/org/team/project/file` — Good for delegation, bad for moves (move = rename)
- **Flat:** `UUID-like name` — Good for moves, bad for humans
- **Hybrid:** Human name is an alias to a flat canonical name. This is what good systems do.

### B. LOCATOR — *Where is it right now?*

**Definition:** A position in a topology. A locator tells you how to *reach* the thing, not what it is.

**Properties:**
- **For machines / routing:** Must be structured to allow aggregation and efficient lookup
- **Unstable by design:** Must change when the thing moves in the topology
- **Aggregatable:** You must be able to summarize a set of locators with a prefix / range / region
- **Topological:** Locators that are close numerically / lexicographically should be close in the graph

**States:**
- `UNLOCATED` → Thing exists but has no position (not yet placed)
- `LOCATED` → Has a current locator
- `MOVED` → Locator changed, old locator is stale
- `UNREACHABLE` → No known path to locator exists right now
- `MULTI-LOCATED` → Thing is replicated at multiple locators (anycast / replica)

**Rules:**
1.  **Locator ≠ Identity.** If you use locator as identity, moving breaks identity. This is the #1 bug in distributed systems.
2.  **Aggregation rule:** If you cannot summarize locators, your lookup table grows O(N). If you can summarize, it grows O(log N) or O(number of regions).
3.  **Move rule:** A move must be atomic: `Withdraw old locator + Advertise new locator + Update binding`. If you advertise new before withdrawing old, you get duplicates. If you withdraw old before advertising new, you get a blackhole.
4.  **Multi-location rule:** If a thing has multiple locators, you must define a selection rule: nearest, lowest load, random, hashed. You cannot leave it ambiguous.

**Decision:** What is your topology?
- **Tree:** Locator is a path from root. Easy to aggregate, single point of failure at root.
- **Graph:** Locator is coordinates / region. Harder to aggregate, more resilient.
- **Flat + Index:** Locator is random, you need an external index to find it. No aggregation, but perfect load balancing.

### C. IDENTIFIER — *Who is it, forever?*

**Definition:** A stable, unique, unchanging token that proves identity across time, location, and renames.

**Properties:**
- **For verification:** Must be unique, unforgeable (or hard to forge), and persistent
- **Stable:** Must NOT change when name changes or locator changes
- **Flat:** No topology, no hierarchy. Flatness is a feature — it prevents you from inferring location from identity
- **Opaque:** Should carry no meaning. Meaningful identifiers leak information and become locators

**States:**
- `UNASSIGNED` → Thing exists but has no identifier
- `ASSIGNED` → Has a permanent identifier
- `VERIFIED` → Identifier has been cryptographically / authoritatively proven
- `REVOKED` → Identifier is no longer valid, must never be reused
- `COMPROMISED` → Identifier is still assigned but cannot be trusted

**Rules:**
1.  **Never reuse:** An identifier, once revoked, must never be reassigned. Reuse creates confusion between old and new thing. This is why you tombstone.
2.  **Opaque rule:** Identifier must not encode name or locator. If your identifier is `user-alex-sales`, it's a name, not an identifier. When Alex moves teams, it breaks.
3.  **Verification rule:** Assignment ≠ Verification. Anyone can claim an identifier. You need a verification step: signature, registry lookup, challenge-response.
4.  **Separation rule:** Identifier must be checked *independently* of locator. "I reached the locator, therefore it's the right thing" is false. You must verify identifier *at* the locator.

**Decision:** How do you generate identifiers?
- **Central registry:** Sequential IDs. Simple, but needs a coordinator and leaks creation order.
- **Random / UUID:** No coordinator, but need collision handling (probabilistically unique).
- **Content hash:** Identifier = hash(content). Self-verifying, but changes if content changes.
- **Public key:** Identifier = public key. Self-verifying, revocable via private key.

## 3. The Binding Layer — The Glue That Makes It Work

Names, locators, and identifiers are useless alone. You need **bindings** between them.

There are three bindings, and you need at least two:

| Binding | Question it answers | Example (Generic) |
| --- | --- | --- |
| **Name → Locator** | "Where do I go to find this name right now?" | Phone book: Name → Phone number |
| **Locator → Identifier** | "Is the thing at this location really who I want?" | At address, check ID card |
| **Name → Identifier** | "What is the permanent ID for this name?" | Employee directory: Name → Employee ID |

**Binding States:**
- `UNBOUND` → No mapping exists
- `BOUND` → Mapping exists and is fresh
- `STALE` → Mapping exists but may be outdated (TTL aging)
- `CONFLICT` → Two different mappings claim same name/locator
- `TOMBSTONED` → Mapping was deleted, kept as a marker to prevent reuse

**Binding Rules:**
1.  **TTL rule:** Every binding must have a lifetime. Infinite bindings = infinite staleness.
2.  **Invalidation rule:** When a thing moves or is renamed, you must invalidate *all* bindings that point to the old value. If you miss one, you have a stale pointer.
3.  **Conflict rule:** If two bindings conflict, you need a deterministic winner: higher version, authoritative source, or last-writer-wins with vector clock. "First wins" is not deterministic in a distributed system.
4.  **Cache rule:** Any cache of a binding must respect TTL *and* must be able to be purged. A cache you can't purge is a liability.

**Decision:** Where do bindings live?
- **Centralized:** One registry (fast lookup, single point of failure, needs trust)
- **Hierarchical:** Delegated tree (scales, but root is critical, updates propagate slowly)
- **Distributed Hash:** Flat hash ring (no center, but no human names)
- **Flood / Gossip:** Ask everyone (simple, doesn't scale)

## 4. The Failure Modes — If You Get Identity Wrong

This taxonomy predicts failures. Let's test it:

**Failure 1: Conflation**
You use Locator as Identifier.
*Symptom:* Thing moves → all references break, sessions drop, caches poisoned.
*Fix:* Split them. Add a separate Identifier field.

**Failure 2: Mutable Identifier**
You use Name as Identifier.
*Symptom:* Thing is renamed → it looks like a new thing. History is lost. Permissions break.
*Fix:* Identifier must be immutable. Name is just an alias.

**Failure 3: No Tombstone**
You delete a Name and immediately reuse it.
*Symptom:* Old cached bindings point to new thing. Security hole.
*Fix:* Tombstone for at least 2x max TTL.

**Failure 4: Stale Binding**
You cache Name → Locator forever.
*Symptom:* You keep going to old location after move.
*Fix:* TTL + explicit invalidation on move.

**Failure 5: No Verification**
You trust Locator → Identifier without checking.
*Symptom:* Attacker claims locator, impersonates thing.
*Fix:* Verify Identifier at locator via signature / challenge.

## 5. Design Template for #1

If you're designing any system, answer these 8 questions for Identity & Addressing before you write any code:

1.  **What is my Name format?** Hierarchical? Flat? Who assigns it?
2.  **What is my Locator format?** Is it aggregatable? What topology does it encode?
3.  **What is my Identifier format?** Is it opaque? How is it generated? How is it revoked?
4.  **Do I conflate any of the three?** If yes, what breaks when something moves / renames?
5.  **What are my bindings?** Name→Locator, Locator→Identifier, Name→Identifier. Which do I need?
6.  **Where do bindings live?** Central, hierarchical, hash, flood?
7.  **What is my TTL / invalidation strategy?** How do I purge stale bindings?
8.  **How do I verify Identifier at Locator?** Signature? Registry? Challenge?

If you can answer those, you have Layer 1 done.

---

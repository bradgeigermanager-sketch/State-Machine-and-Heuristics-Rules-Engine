## Decision & Policy Template — *How do we pick, and who gets to say no?*

### Part 0: The System in One Sentence

**Fill in:**

> This system has **[actors]** that need to decide **[what]** from **[candidates]**, using **[cost]** and **[policy]**, to achieve **[goal]**.

**Examples:**
- *Knowledgebase:* Has **devices** that need to decide **which version of a note to show** from **multiple versions (phone, laptop, central)**, using **causality (version vector)** and **policy (#private, selective sync)**, to achieve **never lose work, never show wrong version**.
- *Network:* Has **routers** that need to decide **which next-hop to use** from **multiple paths to same prefix**, using **cost (LocalPref, AS-Path, MED)** and **policy (never via competitor, must avoid country X)**, to achieve **forward packets reliably, respect policy**.
- *Database:* Has **replicas** that need to decide **which write to apply** from **multiple concurrent writes**, using **cost (version, timestamp)** and **policy (quota, tenant isolation)**, to achieve **consistent reads**.
- *Config:* Has **devices** that need to decide **which config to apply** from **multiple candidates (Git, manual, rollback)**, using **cost (version, freshness)** and **policy (must pass validation, must not break)**, to achieve **never apply broken config**.

**Check:** If you can't list your candidates, you don't have a decision — you have a single option. Decision only matters when N > 1.

---

### Part 1: Candidates — *What are we choosing between?*

| # | Question | Your Answer |
| --- | --- | --- |
| 1.1 | **What is the Decision?** What are we deciding? | Example: `Which version of a note to show`, `Which next-hop to use`, `Which config to apply`, `Which replica to read from` |
| 1.2 | **What are the Candidates?** What are the options? | Example: `Versions: Phone v6, Laptop v7, Central v5`, `Paths: via Peer A, via Peer B, via Peer C`, `Configs: Git v10, Manual edit, Rollback v9` |
| 1.3 | **How many candidates can there be?** 1, 2, N? | Example: `N versions, but usually 2-3`, `N paths, up to 100` |
| 1.4 | **Where do candidates come from?** | Example: `From Topology: devices, central, gossip`, `From BGP peers`, `From transactions` |
| 1.5 | **Are candidates complete?** Do we have all candidates, or only a subset? | Example: `Partial — phone may not have heard about laptop's edit yet`, `Partial — router may not have heard all paths` — If partial, decision is based on incomplete knowledge. Write that down. |
| 1.6 | **Can candidates be added / removed during decision?** | Example: `Yes — new sync arrives while deciding`, `Yes — new BGP UPDATE arrives` — Decision must handle churn. |

**Rule:** Decision must be based on *known* candidates, not *true* candidates. If you assume you have all candidates, you will make a decision that is wrong when a new candidate arrives 1ms later. Your decision must be re-runnable when new candidates arrive.

---

### Part 2: Cost Function — *How do we score a candidate?*

Cost is not "how expensive is it." Cost is "how good is it, according to our goal."

**The Cost Taxonomy — Pick Yours:**

| Cost Type | Definition | Example | When to Use |
| --- | --- | --- | --- |
| **Scalar** | Single number, lower is better, total order | `Latency = 10ms`, `AS-Path length = 3` | Simple, one dimension, easy to compare |
| **Tuple (Lexicographic)** | Ordered list, compare first, then second, then third | `(LocalPref, AS-Path, MED)`, `(Is_Deleted, Is_Diverged, Dominance)` | Multiple dimensions, priority order matters |
| **Predicate** | True / False, candidate is feasible or not | `Is_Valid_Config?`, `Is_Allowed?` | Feasibility, not ranking — used for Policy, not Cost |
| **Partial Order** | Some candidates are incomparable | `Version Vector: A dominates B, or B dominates A, or diverged` | Multi-writer, causality matters — you cannot force total order |
| **Multi-Objective** | Multiple costs, no single best, need tradeoff | `Latency vs. Cost vs. Reliability` | Need Pareto frontier, not single best |
| **No Cost (First Wins)** | First candidate wins, no scoring | `First write wins` | Simple, but arbitrary — use only if order is meaningful |

**Fill in:**

| # | Question | Your Answer |
| --- | --- | --- |
| 2.1 | **What is the Cost Function?** | Example: `Version Vector dominance`, `(LocalPref, AS-Path length, MED)`, `(Is_Tombstoned, Is_Diverged, Dominance, Timestamp, Actor Priority)` |
| 2.2 | **Is Cost Total or Partial?** Can you always compare two candidates? | Must be: **If multi-writer, Partial.** If you force total order (e.g., timestamp), you will lose work. Write down when candidates are incomparable. |
| 2.3 | **Is Cost Monotonic?** If a candidate gets better, does its cost improve? | Example: `If version advances, cost improves (dominance)`, `If AS-Path shortens, cost improves` — If cost is not monotonic, decision will flap. |
| 2.4 | **Is Cost Stable?** Does cost change over time without candidate changing? | Example: `Latency changes over time, version does not`, `BGP MED changes, version vector does not` — If cost is unstable, decision will flap. You need hysteresis. |
| 2.5 | **What is the Cost of No Candidate?** What happens if no candidate is feasible? | Example: `INFEASIBLE — show offline banner`, `INFEASIBLE — drop packet, no route`, `INFEASIBLE — block write` |
| 2.6 | **What is the Cost Calculation Cost?** How expensive is it to compute cost? | Example: `O(1) — version vector compare`, `O(N) — sum of latencies` — If cost is expensive, you cannot recompute on every packet. You need caching. |

**Your Cost Function:**

Write it as a formula, with order:

```
Cost = ( __________ , __________ , __________ , __________ )
```

First element wins, then second, etc.

**Examples:**
- *Knowledgebase:* `Cost = (Is_Tombstoned, Is_Diverged, Dominance, Last_Edit_Timestamp, Device_Priority)`
- *Network:* `Cost = (LocalPref, AS-Path Length, Origin, MED, eBGP over iBGP, Lowest Router ID)`
- *Config:* `Cost = (Is_Valid, Is_Fresh, Version, Timestamp)`

**Rules:**
1.  **Cost must be deterministic.** Same candidates, same cost, same decision, on all actors. If cost uses randomness or local state, actors will disagree — split-brain.
2.  **Cost must be comparable, or incomparable must be explicit.** If two candidates are incomparable, you must not pick one arbitrarily. You must go to Merge / Fork (see Consistency template).
3.  **Cost must not use wall-clock as primary.** Clocks skew. Use version / sequence / causality as primary. Use wall-clock only as tie-breaker, with actor ID as final tie-breaker.
4.  **Cost must be auditable.** You must be able to log: "Candidate A cost = X, Candidate B cost = Y, A won because first element differed." If you can't, you can't debug.

**Check:** Take two candidates and compute cost for both. Can you explain why one won? If not, your cost is not auditable.

---

### Part 3: Policy Filter — *What is allowed, even if it's cheapest?*

Policy runs *before* cost. It can veto a candidate even if it has the best cost.

Policy is not cost. Cost says "this is good." Policy says "this is allowed."

| # | Question | Your Answer |
| --- | --- | --- |
| 3.1 | **What are the Policy Types?** List all policy types in your system. | See taxonomy below. |
| 3.2 | **What is the Policy Order?** In what order do you apply policies? | Example: `Deny first, then Allow, then Preference` — Order matters. If you apply Allow before Deny, you will allow something that should be denied. |
| 3.3 | **Who defines Policy?** Who can set policy? | Example: `User sets #private policy`, `Admin sets routing policy`, `Tenant sets quota` |
| 3.4 | **Where is Policy stored?** | Example: `On device`, `On central`, `On router`, `In Git` — Policy must be stored somewhere, and must be versioned. |
| 3.5 | **How does Policy change?** What happens when policy changes? | Example: `Re-run decision for all affected candidates immediately`, `Re-run on next sync` — Policy change must trigger re-decision. If it doesn't, old decisions will persist under new policy. |
| 3.6 | **What is the Policy for No Policy?** What happens if no policy matches? | Choose: **Deny by default** (secure) / **Allow by default** (open) — Must pick one. Deny by default is safer. |

**Policy Taxonomy — Pick Yours:**

| Policy Type | Definition | Example in Knowledgebase | Example in Network | Example in Database |
| --- | --- | --- | --- | --- |
| **Allowlist** | Only these are allowed | `Only sync notes in Work/* to phone` | `Only accept routes from Peer A` | `Only allow tenant to read its own rows` |
| **Denylist** | These are denied, even if they match allowlist | `Never sync #private to central` | `Never route via AS 12345` | `Never allow delete of audit log` |
| **Preference** | Prefer these, but allow others if no preference matches | `Prefer laptop version over phone if tied` | `Prefer Peer A over Peer B if cost tied` | `Prefer primary replica over secondary` |
| **Constraint** | Hard requirement, must be satisfied | `Attachment < 50MB for phone`, `Must be encrypted` | `Must avoid country X`, `Bandwidth < 1Gbps` | `Quota < 1000 rows`, `Must be encrypted` |
| **Quota / Rate Limit** | Limit on count / rate | `Only keep 30 versions`, `Only sync 100 notes per hour` | `Max 100 routes from peer`, `Max 1000 pps` | `Max 100 writes per second per tenant` |
| **Affinity** | Must go via / stay with X | `Work notes must sync to Work Central, not Personal Central` | `Traffic for Customer A must go via Link A` | `Data for Tenant A must stay in Region A` |
| **Exclusion** | Must avoid X | `Never store #private on central` | `Never use path via Competitor` | `Never store PII in US region` |
| **Inclusion** | Must include X | `Must have backup on central before deleting from phone` | `Must go via Firewall` | `Must be replicated to 3 replicas before ack` |

**Fill in Policy Table:**

| Policy Name | Type | Logic | Example | What Happens If Violated? |
| --- | --- | --- | --- | --- |
| Example: `#private` | Denylist / Exclusion | If note has `#private`, deny from Central | Note with `#private` on Phone, Central has older version without tag — Policy denies Central version, even if newer | Do not sync, log denial, keep on Phone only |
| Example: `Selective Sync` | Allowlist | Phone only syncs `Work/*` | Laptop has `Personal/*` note — Phone denies it | Phone does not fetch, shows "Not synced to this device" |
| Example: `Attachment Size` | Constraint | If attachment > 50MB, deny for Phone | Laptop adds 200MB video — Phone denies attachment, but allows text | Phone shows text, attachment shows "Tap to download" |
|  |  |  |  |  |
|  |  |  |  |  |

**Rules:**
1.  **Policy beats Cost.** A candidate with best cost but denied by policy must not be selected. If you apply cost before policy, you will select a denied candidate and then have to undo it.
2.  **Deny must be explicit.** If a candidate is denied, you must log: `Deny: candidate X denied by policy Y, reason Z`. If you silently deny, you can't debug.
3.  **Policy must be per-actor, per-object.** Phone's policy is different from Laptop's policy. Central's policy is different again. You cannot have a single global policy.
4.  **Policy change must trigger re-decision.** If user adds `#private` to a note, you must immediately re-run decision and withdraw that note from Central. Don't wait for next sync.
5.  **Deny by default for security.** If no policy matches, deny. It's safer to deny and log than to allow and leak.

**Check:** List your denied candidates. If you can't, you don't have policy — you have an allow-all system that will leak.

---

### Part 4: Constraints — *Hard Requirements*

Constraints are a special kind of policy: they are not preferences, they are requirements. If a candidate violates a constraint, it is infeasible, no matter how good its cost is.

| Constraint Type | Definition | Example |
| --- | --- | --- |
| **Additive** | Sum of costs must be < limit | `Total sync time < 5s`, `Total latency < 100ms`, `Total cost < budget` |
| **Bottleneck** | Min of resources must be > limit | `Phone free space > 500MB`, `Link bandwidth > 100Mbps`, `Replica lag < 1s` |
| **Exclusion** | Must avoid X | `Must not go via country X`, `Must not store on central` |
| **Inclusion** | Must include X | `Must go via firewall`, `Must be encrypted`, `Must have 3 replicas` |
| **Affinity** | Must stay with X | `Work notes must stay in Work vault`, `Tenant data must stay in Region A` |

**Fill in:**

| Constraint | Type | Limit | What Happens If No Candidate Satisfies It? |
| --- | --- | --- | --- |
| Example: `Phone storage` | Bottleneck | `Free space > 500MB` | `INFEASIBLE — do not sync large attachments, show "Tap to download"` |
| Example: `Sync time` | Additive | `Sync < 2s on Wi-Fi` | `INFEASIBLE — split into chunks, sync incrementally` |
| Example: `Encryption` | Inclusion | `Must be encrypted if #private` | `INFEASIBLE — do not sync unencrypted` |
|  |  |  |  |

**Rule:** If no candidate satisfies constraints, return `INFEASIBLE`. Do not pick the least-bad candidate and pretend it's feasible. Show `INFEASIBLE` to user / operator, with reason. This is better than silently violating constraint.

---

### Part 5: Selection — *Which candidate do we pick?*

Selection is the actual decision: given filtered candidates (policy + constraints passed) and cost, which one do we pick?

| # | Question | Your Answer |
| --- | --- | --- |
| 5.1 | **What is the Selection Algorithm?** | Choose: **Min Cost** / **Lexicographic Min** / **First Match** / **Most Specific** / **Hashed** / **Merge (if diverged)** / **Fork (if incomparable)** |
| 5.2 | **What is the Tie-Breaker?** When two candidates have same cost, who wins? | Must be: **Deterministic.** Example: `Higher timestamp, then higher actor ID`, `Lower actor ID`, `Hash of candidate` — Must be same on all actors. |
| 5.3 | **What happens on Tie?** | Example: `Pick one deterministically, save loser to history`, `Keep both (MV-Map)`, `Fork` |
| 5.4 | **What happens on Divergence?** When candidates are incomparable (neither dominates)? | Example: `CRDT Merge if mergeable, else Fork, else Ask User` — See Consistency template. |
| 5.5 | **What happens on No Candidate?** | Example: `INFEASIBLE — show offline banner, queue, retry` |
| 5.6 | **Is Selection Stable?** Does selection change every time a new candidate arrives, or only if new candidate is significantly better? | See Part 7 — Stability. |

**Selection Taxonomy:**

| Selection | How It Works | When to Use |
| --- | --- | --- |
| **Min Cost** | Pick candidate with lowest cost | Scalar cost, total order |
| **Lexicographic Min** | Compare tuple element by element, first difference wins | Tuple cost, priority order |
| **First Match** | Pick first candidate that passes policy, in order | Policy order matters, e.g., firewall rules |
| **Most Specific** | Pick candidate with most specific match | LPM: Longest prefix wins, Most specific title wins |
| **Hashed** | Hash candidate ID, pick based on hash | Load balancing, sharding, need stickiness |
| **Merge** | Merge all candidates into one (CRDT) | Candidates are diverged but mergeable |
| **Fork** | Keep all candidates as separate objects | Candidates are incomparable and both valuable |

**Your Selection:** [Min Cost / Lexicographic / First Match / Most Specific / Merge / Fork / Hybrid] because [reason]

**Example — Knowledgebase:**
- If one version dominates → **Min Cost** (pick dominant)
- If versions diverged and mergeable → **Merge** (CRDT)
- If versions diverged and not mergeable → **Fork** (Duplicate)
- If versions tied → **Tie-breaker**: Timestamp + Actor ID

**Example — Network:**
- If multiple paths → **Lexicographic Min** on `(LocalPref, AS-Path, MED, ...)`
- If tie → **Tie-breaker**: Lowest Router ID
- If no path → **INFEASIBLE** — Drop packet, no route

**Rules:**
1.  **Selection must be deterministic.** Same candidates, same policy, same cost → same selection, on all actors. If not, actors will disagree and diverge.
2.  **Selection must be re-runnable.** When new candidate arrives, you must be able to re-run selection and get new result. Don't cache selection forever.
3.  **Selection must be explainable.** You must be able to answer: "Why did you pick this?" Log: `Candidates, Policy, Cost, Tie-Breaker, Result`.

---

### Part 6: Multi-Path — *Do we pick 1 or N?*

Single-path vs. multi-path is not just for networks. It's for any system where you might want redundancy.

| # | Question | Your Answer |
| --- | --- | --- |
| 6.1 | **Do we pick 1 or N?** | Choose: **Single** (pick 1) / **Primary + Backup** (pick 1 active, 1 standby) / **Multi (pick N)** / **All (pick all)** |
| 6.2 | **Why?** | Example: `Single for display (show one version), Multi for storage (keep 3 replicas)` |
| 6.3 | **What is N?** If multi, how many? | Example: `Replication factor = 3 (Phone + Laptop + Central)`, `ECMP = up to 4 paths` |
| 6.4 | **How do we distribute among N?** | Example: `Round-robin`, `Hashed`, `Weighted`, `Least-loaded`, `All (replicate to all)` |
| 6.5 | **Do we need stickiness?** If we pick N, does same object always go to same N? | Example: `Yes — same note always to same shard, via hash(note_id)`, `Yes — same flow always to same path, via hash(5-tuple)` |
| 6.6 | **What happens if one of N fails?** | Example: `Failover to backup`, `Re-replicate to new replica`, `Re-hash to new path` |

**Multi-Path Taxonomy:**

| Multi-Path Type | How It Works | When to Use |
| --- | --- | --- |
| **Single** | Pick 1, discard others | Display, forwarding (one next-hop) |
| **Primary + Backup** | Pick 1 active, 1 standby, failover on failure | Need fast failover, can't afford multi |
| **ECMP / Multi** | Pick N, distribute load among N | Load balancing, need throughput |
| **Replication** | Pick N, copy to all N, all are active | Durability, need resilience |
| **Disjoint** | Pick N that are disjoint (different links, different regions) | Need resilience to single failure, must not share fate |

**Your Multi-Path:** [Single / Primary+Backup / ECMP / Replication / Disjoint] because [reason]

**Example — Knowledgebase:** 
- **Display:** Single — show one merged version.
- **Storage:** Replication — keep 3 copies (Phone + Laptop + Central) for durability.

**Example — Network:**
- **Forwarding:** ECMP — use up to 4 paths, hash by 5-tuple for stickiness.
- **Storage:** Replication — RIB has 1 best path, but FIB has backup path for fast failover.

**Rule:** Multi-path for storage (replication) and multi-path for forwarding (ECMP) are different. Don't confuse them. Replication is about durability. ECMP is about load balancing.

---

### Part 7: Stability — *Don't Flap*

Stability is the UX part of Decision that engineers forget. If you switch selection every time a new candidate arrives, the user will see flickering, and the system will thrash.

| # | Question | Your Answer |
| --- | --- | --- |
| 7.1 | **What is Hysteresis?** How much better must new candidate be to switch? | Example: `New version must dominate by >1 edit, not just 1`, `New path must be >10% better in cost` |
| 7.2 | **What is Debounce?** How long do you wait before re-running selection after a new candidate arrives? | Example: `Debounce 500ms, coalesce 5 sync packets into 1 selection`, `BGP dampening: wait 5s after flap` |
| 7.3 | **What is the Switch Condition?** When do you switch displayed / active candidate? | Example: `Only if user is not editing`, `Only if new candidate is stable for 2s`, `Only if new candidate dominates current` |
| 7.4 | **What is the Flap Detection?** How do you detect that selection is flapping? | Example: `If selection changes >5 times in 1 minute, mark as flapping, dampen` |
| 7.5 | **What is the Dampening?** What do you do when flapping? | Example: `Suppress selection changes for 30s, show "Syncing..."`, `BGP route dampening: suppress route for 15 minutes` |

**Stability States:**

| State | Definition | What Do You Do? |
| --- | --- | --- |
| **STABLE** | Selection has not changed in a while, no new candidates | Keep selection, no action |
| **AGING** | New candidate arrived, but not yet better enough to switch | Keep old selection, wait |
| **SWITCHING** | New candidate is significantly better, switch | Switch, log reason |
| **FLAPPING** | Selection is changing too fast | Dampen, suppress changes, show warning |

**Rules:**
1.  **Don't switch while user is editing.** If user is editing a note, don't swap it underneath them. Show banner: "New version available — Refresh." This is hysteresis for display.
2.  **Don't switch on small improvements.** If new candidate is only slightly better, don't switch. The cost of switching (user confusion, packet reordering, cache invalidation) is higher than benefit.
3.  **Debounce churn.** If 5 candidates arrive in 1 second, don't run selection 5 times. Debounce for 500ms, then run once. This is critical for sync storms.
4.  **Dampen flapping.** If a candidate flaps (goes up/down repeatedly), suppress it. In BGP, this is route dampening. In knowledgebase, this is "Phone is flapping between Wi-Fi and cellular, don't sync on every flap."

**Example — Knowledgebase:** User is editing note on Laptop. Phone syncs new version. Laptop does *not* switch display. It shows banner: "New version available." Only if user clicks Refresh, or stops editing for 5s, does it switch.

**Example — Network:** Router receives new BGP path that is slightly better (AS-Path 1 shorter). It does *not* switch immediately if it just switched 1s ago. It waits for hysteresis.

---

### Part 8: The Full Decision Pipeline — *In Order*

This is the exact pipeline that runs every time a new candidate arrives. If you skip a step, you have a bug.

```
NEW CANDIDATE ARRIVES
  ↓
[1] POLICY FILTER
    - Does candidate pass Allowlist / Denylist?
    - Does candidate pass Constraints? (Storage, size, encryption, etc.)
    - If DENIED → Stop. Log: "Denied by policy X, reason Y." Do not select.
  ↓
[2] CONSTRAINT FILTER
    - Does candidate satisfy hard constraints? (Additive, Bottleneck, Exclusion, Inclusion)
    - If INFEASIBLE → Stop. Return INFEASIBLE. Do not pick least-bad.
  ↓
[3] COST CALCULATION
    - Compute cost for candidate and current selection.
    - Are they comparable? If diverged / incomparable → Go to Merge / Fork (Consistency template).
    - If comparable, compare costs.
  ↓
[4] SELECTION
    - If new cost < current cost (significantly, per hysteresis) → Select new.
    - If new cost == current cost → Tie-breaker: timestamp + actor ID, or keep current (stability).
    - If new cost > current cost → Keep current, discard new (or keep as backup).
    - If diverged → Merge if mergeable, else Fork, else Ask User.
  ↓
[5] STABILITY CHECK
    - Is user / system currently using current selection? If yes, do not switch immediately. Mark as STALE, show banner.
    - Is selection flapping? If yes, dampen.
    - Debounce: Wait 500ms, coalesce.
  ↓
[6] MULTI-PATH
    - If multi-path, distribute / replicate to N.
    - If single-path, install selected candidate.
  ↓
SELECTED CANDIDATE INSTALLED
  ↓
[7] FEEDBACK
    - Tell Topology: "We selected X, update knowledge."
    - Tell Execution: "Forward / Store / Display X."
    - Tell Consistency: "We selected X, version is now Y."
```

**Check:** Can you walk through this pipeline for one candidate in your system and show where it goes? If you can't, your pipeline is implicit.

---

### Part 9: Audit & Explainability — *Why did you pick this?*

Decision without audit is un-debuggable. You must be able to answer "Why did you pick this?" for any decision, at any time.

| # | Question | Your Answer |
| --- | --- | --- |
| 9.1 | **What do you log for each decision?** | Must log: `Candidates, Policy version, Cost for each candidate, Tie-breaker, Selected candidate, Reason` |
| 9.2 | **Can you replay a decision?** Given same candidates and same policy version, can you get same result? | Must be: **Yes.** Decision must be deterministic and replayable. If not, you can't debug. |
| 9.3 | **Can you explain a decision to user / operator?** | Example: `Note: "Showing Laptop version because it dominates Phone version (v7 > v5) and policy allowed it"`, `Route: "Chose Peer A because LocalPref 200 > 100"` |
| 9.4 | **What is the Policy Version?** Do you version policy? | Must be: **Yes.** Policy changes must be versioned. If you change policy, old decisions must be re-evaluated with new policy version. |
| 9.5 | **What is the Decision ID?** Does each decision have an ID? | Example: `Decision ID = hash(candidates + policy version + timestamp)` — Allows tracing. |

**Rule:** If you can't answer "Why did you pick this?" in 5 minutes, your Decision is not auditable. You will spend hours debugging "Why is my note showing old version?"

---

### Part 10: The One-Page Summary

Fill this in last. It should be the README for Decision in your system.

**My Decision & Policy:**

- **Decision:** [What are we deciding?]
- **Candidates:** [What are the options?]
- **Cost:** [Formula, e.g., `(Is_Tombstoned, Dominance, Timestamp, Actor)` — Total or Partial?]
- **Policy:** [List policies: Allowlist, Denylist, Constraints, etc. — Deny by default or Allow by default?]
- **Constraints:** [List hard constraints, what happens if INFEASIBLE?]
- **Selection:** [Min Cost / Merge / Fork / etc. — What is tie-breaker?]
- **Multi-Path:** [Single / Replication / ECMP / etc. — What is N?]
- **Stability:** [Hysteresis, Debounce, Dampening — When do we switch?]
- **Guarantee:** [What do we never do? Example: "We never select a denied candidate. We never switch while user is editing. We never return a candidate that violates constraints."]

**Example — Knowledgebase:**
- Decision: Which version of a note to show.
- Candidates: Versions from Phone, Laptop, Central.
- Cost: `(Is_Tombstoned, Is_Diverged, Dominance, Timestamp, Device_Priority)` — Partial order, diverged = incomparable.
- Policy: Denylist `#private` from Central, Allowlist `Work/*` for Phone, Constraint attachment < 50MB for Phone, Deny by default for security.
- Constraints: Phone storage > 500MB, Sync time < 2s, Must be encrypted if `#private`.
- Selection: If dominates → pick dominant. If diverged and mergeable → CRDT Merge. If diverged and not mergeable → Fork. Tie-breaker: Timestamp + Actor ID.
- Multi-Path: Display = Single, Storage = Replication factor 3.
- Stability: Don't switch while editing, debounce 500ms, hysteresis: new version must dominate by >1 edit.
- Guarantee: We never select a denied candidate. We never switch while user is editing. We never silently discard an edit.

**Example — Network:**
- Decision: Which next-hop to use for prefix.
- Candidates: Paths from BGP peers.
- Cost: `(LocalPref, AS-Path Length, Origin, MED, eBGP over iBGP, Router ID)` — Total order, lexicographic.
- Policy: Denylist `Never via AS 12345`, Constraint `Must avoid country X`, Allowlist `Only from Peer A for Customer A`, Deny by default for unknown prefixes.
- Constraints: Bandwidth > 100Mbps, Latency < 50ms.
- Selection: Lexicographic Min, Tie-breaker: Lowest Router ID.
- Multi-Path: ECMP up to 4 paths, hash by 5-tuple for stickiness.
- Stability: Hysteresis 10%, Dampening: suppress flapping route for 15 min.
- Guarantee: We never select a denied path. We never forward via withdrawn route.

---

## How To Use This With Lifecycle, Consistency, Topology

They are four views of the same system:

- **Lifecycle** = What states can an object be in?
- **Topology** = What does each actor know about those states?
- **Consistency** = What happens when two actors try to move the object at the same time?
- **Decision & Policy** = Given what we know, which version do we pick, and who gets to say no?

**Workflow:**
1. Lifecycle — Draw the state machine.
2. Topology — What does each actor know about the state machine?
3. Consistency — What happens on concurrent transitions?
4. Decision — Given candidates (from Topology) and merge results (from Consistency), which do we pick, and what policy vetoes it?

**Audit:** Take an existing system and ask: "What is your Cost function? What is your Policy?" If different people give different answers, you don't have a Decision — you have an implicit decision that will diverge.

---

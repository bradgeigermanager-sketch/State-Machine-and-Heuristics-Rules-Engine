This is a taxonomy of **any system that moves something from A to B under constraints**.

## The 4 Primitive Layers

Every routing / resolution / forwarding system, in any domain, has exactly 4 layers. If you miss one, you have a bug.

### Layer 1: Identity & Addressing — *What are we talking about?*

This is about **names for things**, before any movement happens.

| Feature | Logic / Decision | States | Rules |
| --- | --- | --- | --- |
| **Naming** | How do we label a thing so humans and machines can refer to it? | `Unnamed` → `Named` → `Renamed` → `Deleted` | Names must be unique within a scope. Names can be hierarchical or flat. |
| **Identification** | How do we prove this is *that* thing, not a copy? | `Unknown` → `Identified` → `Verified` → `Revoked` | Identifier must be stable over time, even if location changes. |
| **Location** | Where is it *right now* in the topology? | `Unlocated` → `Located` → `Moved` → `Unreachable` | Locator must be aggregatable if you want to summarize. Locator changes when thing moves. |
| **Binding** | What is the current mapping between Name ↔ Locator ↔ Identifier? | `Unbound` → `Bound` → `Stale` → `Rebound` | Binding has a lifetime (TTL). Stale bindings must expire or be invalidated. |

**Key decision:** Do you conflate Name / Locator / Identifier into one field? If yes, you get simplicity but you break on move. If no, you need a binding system.

**Generalized rule:** *Every system needs at least 2 of the 3. The third is the mapping.*

### Layer 2: Topology & Knowledge — *What does the world look like?*

This is about **what any actor knows**.

| Feature | Logic / Decision | States | Rules |
| --- | --- | --- | --- |
| **Discovery** | How do I learn that a neighbor / node / resource exists? | `Undiscovered` → `Discovered` → `Lost` | Discovery can be active (hello, ping) or passive (listen, flood). |
| **Knowledge Scope** | How much of the graph do I store? | `Local Only` → `Partial View` → `Global View` → `Stale View` | More knowledge = better decisions, higher update cost. |
| **Knowledge Freshness** | How do I know my view is still true? | `Fresh` → `Aging` → `Stale` → `Invalid` | Freshness requires versioning (sequence numbers, timestamps) and invalidation. |
| **Trust** | Do I believe what I'm told? | `Untrusted` → `Trusted` → `Distrusted` | In cooperative systems, trust = 1. In federated systems, trust must be verified (signatures, path, reputation). |

**Key decision:** *What is the minimum knowledge needed to avoid catastrophe?* Not to be optimal — to avoid loops, blackholes, and oscillation.

**Taxonomy of knowledge models:**

- **Zero Knowledge:** No map. Flood and hope. (ARP, broadcast)
- **Local Knowledge:** Know neighbors only. Gossip to learn more. (RIP)
- **Path Knowledge:** Know the path, not the map. Enough to detect loops. (BGP)
- **Global Knowledge:** Know full map. Can compute optimal. (OSPF, SDN controller)

### Layer 3: Decision & Policy — *Which path / option do we pick?*

This is the brain. It takes knowledge + policy and outputs a choice.

| Feature | Logic / Decision | States | Rules |
| --- | --- | --- | --- |
| **Cost Function** | How do we score an option? | `Unscored` → `Scored` → `Rescored` | Cost can be scalar (number), vector (tuple), or predicate (allowed / denied). |
| **Policy Filter** | Is this option *allowed* at all, regardless of cost? | `Unfiltered` → `Allowed` → `Denied` → `Preferred` | Policy always runs *before* optimization. Denied = never chosen, even if cheapest. |
| **Selection** | Given allowed options, which is best? | `No Candidate` → `Candidate Set` → `Best Selected` → `Tie` | Selection must be deterministic. Ties must be broken deterministically or explicitly load-balanced. |
| **Multi-Path** | Do we pick 1 or N? | `Single Path` → `Multi-Path` → `Primary + Backup` | If N > 1, need a distribution rule (hash, round-robin, weighted). |
| **Constraint** | Are there hard constraints? | `Unconstrained` → `Constrained` → `Infeasible` | Constraints: latency < 50ms, avoid node X, bandwidth > 1G, must go via scrubbing center. |

**Key decision:** *Is your cost function total or partial?*

- **Total order:** Every option can be compared (Dijkstra: 5 < 10). You get a unique best.
- **Partial order:** Some options are incomparable (BGP: Customer route vs. Peer route — you can't compare dollars to latency). You need policy to impose a total order.

**Taxonomy of decision logics:**

1.  **Shortest Path:** Minimize scalar cost. `min(cost)`
2.  **Lexicographic:** Compare tuple element by element. `(LOCAL_PREF, PATH_LEN, MED)` — first difference wins.
3.  **Constrained Shortest Path:** Minimize cost *subject to* constraints. `min(cost) WHERE latency < X AND avoids Y`
4.  **Policy-First:** Filter by policy, *then* optimize. `BEST = optimize( filter(ALL) )`
5.  **Stochastic / Hashed:** Don't pick best, pick `hash(key) % N`. Used when you want distribution, not optimality.

### Layer 4: Execution & Forwarding — *How do we actually move it?*

This is the muscle. It must be fast, simple, and stateless if possible.

| Feature | Logic / Decision | States | Rules |
| --- | --- | --- | --- |
| **Lookup** | Given a key, which rule applies? | `Miss` → `Hit` → `Default Hit` | Lookup must be most-specific-match if rules overlap. Must have a default. |
| **Action** | What do we do with it? | `Forward` → `Drop` → `Rewrite` → `Encapsulate` → `Queue` | Action is a function: `f(key, state) -> next_action`. |
| **State Placement** | Where is the decision stored? | `In Network` → `In Packet` → `In Controller` → `In Sender` | This determines update cost. |
| **Distribution** | If multiple actions, how to split? | `Single` → `Hashed` → `Weighted` → `Round-Robin` | Hashed = sticky, no state. Round-robin = even, needs state. |
| **Failure Handling** | What if next step is dead? | `Healthy` → `Degraded` → `Failed` → `Rerouted` | Need fast failure detection (hello, BFD) + backup pre-computed or fast recompute. |

**Key decision:** *Where does state live?* This is the most consequential architectural choice.

- **State in Network:** Fast forwarding, slow updates. Update cost = O(Nodes * Paths)
- **State in Packet:** Slow forwarding (bigger packet), fast updates. Update cost = O(1) at ingress
- **State in Controller:** Global optimization, slow reaction. Update cost = O(1) at controller, but propagation delay.

## The Cross-Cutting Taxonomy: States, Rules, and Transitions

Now let's build the *universal* state machine that any of these systems must implement. This is format-agnostic.

### A. Lifecycle of a Binding / Route / Decision

Every decision in every system goes through this lifecycle:

```
[1] DISCOVERED
   ↓ (learned from neighbor / config / controller)
[2] CANDIDATE
   ↓ (passed policy filter)
[3] SELECTED (Best)
   ↓ (installed in forwarding table)
[4] ACTIVE
   ↓ (failure, better path, policy change, TTL expiry)
[5] WITHDRAWN / STALE
   ↓ (re-learn or expire)
[1] DISCOVERED ...
```

**States:**
- `CANDIDATE`: I know about it, but haven't chosen it.
- `SELECTED`: I chose it as best.
- `ACTIVE`: I'm actually using it to forward.
- `STALE`: I think it's still valid, but I haven't heard confirmation recently.
- `WITHDRAWN`: I know it's gone.

**Rules:**
- A route can only become `ACTIVE` if it is `SELECTED`.
- A route can only become `SELECTED` if it is `CANDIDATE` and passes policy.
- `STALE` must have a max age. After that, it must become `WITHDRAWN`, not stay `ACTIVE` forever.
- Withdrawal must propagate *faster* than advertisement, or you get loops (this is why BGP withdrawal is immediate, but advertisement is dampened).

### B. Lifecycle of Knowledge

```
[1] UNKNOWN
   ↓ (hello / flood / query)
[2] LEARNED
   ↓ (version check: is this newer than what I have?)
[3] CURRENT
   ↓ (no update for T seconds)
[4] AGING
   ↓ (TTL expires)
[5] STALE / INVALID
```

**Rules:**
- Every piece of knowledge must have a **version** (sequence number, timestamp, generation). Without versioning, you can't tell new from old.
- Every piece of knowledge must have a **TTL**. Without TTL, stale knowledge lives forever.
- `AGING` is not `INVALID`. Aging means "use but verify." Invalid means "do not use."

### C. Lifecycle of a Flow / Packet / Request

```
[1] ARRIVED
   ↓ (lookup)
[2] MATCHED / UNMATCHED
   ↓ (if UNMATCHED → DEFAULT or DROP)
[3] ACTION SELECTED (Forward / Drop / Rewrite)
   ↓ (if Forward and multiple next-hops → DISTRIBUTE via hash)
[4] FORWARDED
   ↓ (success / failure feedback)
[5] COMPLETED / FAILED
```

**Rules:**
- `UNMATCHED` must never be silent. It must hit a default rule: `Drop` (secure) or `Forward to Default` (available). You must choose.
- Distribution must be **deterministic** for a given key if you need ordering. `hash(key)` must be stable.
- Failure feedback must go *backwards* to the decision layer. If forwarding fails, the decision layer must invalidate that candidate.

## The Complete Taxonomy Matrix

Here's the whole thing in one view. You can use this to design *any* system, or to audit an existing one.

| Dimension | Question | Options (Agnostic) | Example in Networking | Example in Non-Networking |
| --- | --- | --- | --- | --- |
| **1. Identity** | What is it? | Name / Locator / Identifier | DNS name / IP / MAC | Title / Dewey Decimal / ISBN |
| **2. Binding** | How are they linked? | Central registry / Hierarchical delegation / Flood / Hash | DNS tree / ARP broadcast | Library catalog / Phone book |
| **3. Knowledge** | What do I know? | None / Local / Path / Global | ARP / RIP / BGP / OSPF | Gossip / Word of mouth / Itinerary / Map |
| **4. Trust** | Do I believe it? | Implicit / Verified / Policy | OSPF (trust) / BGP (verify path) | Friend (trust) / Signed contract (verify) |
| **5. Cost** | How to score? | Scalar / Tuple / Predicate | Bandwidth / (LOCAL_PREF, PATH) | Price / (Brand, Price) |
| **6. Policy** | Is it allowed? | Allowlist / Denylist / Preference | BGP import policy | IAM policy / Visa rules |
| **7. Selection** | Which to pick? | Min cost / Lexicographic / Hashed / First | Dijkstra / BGP best-path / ECMP | Cheapest flight / Best hotel / Load balancer |
| **8. State Placement** | Where is decision stored? | In Network / In Packet / In Controller | FIB / Segment List / SDN | Server session / JWT / Central DB |
| **9. Lookup** | How to find rule? | Exact / Longest Prefix / Most Specific / Hash | LPM / TCAM | B-Tree / Trie / Hash table |
| **10. Distribution** | How to split? | Single / Hash / Weighted / RR | ECMP | Sharding / Round-robin DNS |
| **11. Failure** | What if it breaks? | Pre-computed backup / Fast recompute / Drop | OSPF fast reroute / BGP withdrawal | Spare tire / Re-book flight |
| **12. Freshness** | How stale is too stale? | TTL / Version / Heartbeat | DNS TTL / OSPF LSA age | Cache expiry / Passport expiry |

## How To Use This Taxonomy To Design Something New

If you want to invent a new system, fill in this template — don't start with protocols:

**1. Identity:** What are my Name, Locator, Identifier? Do I conflate any?
**2. Binding:** How does Name → Locator work? Hierarchical? Hash? Central?
**3. Knowledge:** What does each actor know? Local? Global? Path?
**4. Trust:** Do actors cooperate or compete? If compete, what verification do I need?
**5. Cost:** Is my cost scalar or tuple? If tuple, what's the lexicographic order?
**6. Policy:** What is denied even if it's cheapest?
**7. Selection:** Do I pick 1 or N? If N, how do I distribute?
**8. State Placement:** Where do I store the decision? In network, in packet, or in controller?
**9. Lookup:** How do I find the rule fast? Exact, trie, or hash?
**10. Failure:** How do I detect failure, and how fast must I reroute?
**11. Freshness:** What's my TTL? What happens when it expires?

If you can answer those 11, you have a complete system. The format (JSON, protobuf, MPLS labels, IPv6 headers) is just the last 5% — the serialization.

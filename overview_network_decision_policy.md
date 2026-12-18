## #3: Decision & Policy — *Which option do we pick, and who gets to say no?*

Layer 1 gave us labels. Layer 2 gave us a (stale, partial, possibly untrusted) view of the world.

Layer 3 is the brain: **Given what I know, and given my constraints, what do I choose?**

This is where most people think routing is just "shortest path." It's not. Shortest path is the *simplest* decision logic. Real systems have policy, constraints, ties, and multi-path — and policy always beats math.

## 1. The Problem

You have a set of candidates. You need to pick one (or N). Candidates have:
- A cost (how good is it?)
- A policy status (is it allowed?)
- Constraints (does it satisfy hard requirements?)
- A history (was it good before? Is it flapping?)

Your decision must be:
- **Deterministic:** Same inputs → same output, on every actor, every time. Otherwise actors disagree and you get loops.
- **Stable:** Small changes in input should not cause large changes in output. Otherwise you get oscillation.
- **Explainable:** You must be able to answer "Why did you pick this?" Otherwise you can't debug or audit.

## 2. The Five Primitives

### A. COST FUNCTION — *How do we score an option?*

**Definition:** A function that maps a candidate to a comparable score.

This is the most abused concept in systems design. People assume cost is a number. It rarely is.

**Taxonomy of Cost Functions:**

| Cost Type | Logic | Example (Generic) | Properties |
| --- | --- | --- | --- |
| **Scalar** | One number. Lower is better. `cost = 5` | Latency, hop count, price | Total order. Easy to compare. Easy to optimize (Dijkstra works). |
| **Vector / Tuple** | Ordered list. Compare element by element. `(a, b, c)` | `(priority, latency, cost)` | Lexicographic order. First element dominates. Only compare second if first ties. |
| **Predicate** | Boolean. `Allowed / Denied`. No gradation. | "Is this path via a trusted region?" | No optimization, just filtering. |
| **Multi-objective** | Multiple scalars, no single winner. Pareto frontier. | Fast but expensive vs. Slow but cheap | No total order. Need policy to pick tradeoff. |
| **Stochastic** | Cost is a distribution, not a point. `mean=10ms, p99=50ms` | Latency with jitter | Need to decide: optimize for mean, p99, or worst-case? |

**States:**
- `UNSCORED` → Candidate known, but not yet evaluated
- `SCORED` → Has a current score
- `RESCORED` → Score changed due to new knowledge
- `INCOMPARABLE` → Cannot be compared to another candidate (different units, different policy domains)
- `INFINITE` → Unreachable / denied / failed. Score = ∞, never chosen unless all are ∞

**Rules:**
1.  **Cost must be comparable within a scope.** You cannot compare "5ms latency" to "Customer route" — they are different units. If your cost is a tuple, you must define the order of the tuple elements. That order *is* your policy.
2.  **Cost must be monotonic for Dijkstra-like algorithms.** If you want to use shortest-path math, cost must satisfy: `cost(A→C) ≤ cost(A→B) + cost(B→C)`. If your cost is not monotonic (e.g., "prefer customer" is not additive), Dijkstra will give wrong answers. You need a different algorithm.
3.  **Cost must be stable.** If cost flaps every second (e.g., based on instantaneous load), your decision will flap. Use smoothed / dampened cost: EWMA, hysteresis, or threshold.
4.  **Infinite must be explicit.** Don't use a large number like 999999 to mean "unreachable." Use a distinct `INFINITE` state. Otherwise your algorithm will pick the "least bad" unreachable path and blackhole traffic.

**Decision:** What is your cost?
- Ask: "If I have two candidates, how do I know which is better, *without* asking a human?"
- If you can't answer that in one sentence, you don't have a cost function. You have a policy problem disguised as a cost problem.

### B. POLICY FILTER — *Is this option allowed at all?*

**Definition:** A hard filter that runs *before* optimization. Policy says "never," even if cost says "best."

This is the most important primitive in Layer 3, and the one most engineers forget.

**Taxonomy of Policy:**

| Policy Type | Logic | Example (Generic) |
| --- | --- | --- |
| **Allowlist** | Only these are allowed. Everything else denied. | "Only allow routes from these partners" |
| **Denylist** | These are denied. Everything else allowed. | "Never route via competitor X" |
| **Preference** | Not deny, but rank. "Prefer A over B" | "Prefer customer over peer over provider" |
| **Constraint** | Hard requirement. Must satisfy, or denied. | "Must have latency < 50ms, must avoid region Y" |
| **Quota / Rate** | Allowed, but only up to N. | "Only send 10% of traffic via this expensive link" |

**States:**
- `UNFILTERED` → Not yet checked against policy
- `ALLOWED` → Passes policy, eligible for selection
- `DENIED` → Fails policy, never selected, even if cheapest
- `PREFERRED` → Passes policy + has higher preference than others
- `QUARANTINED` → Temporarily denied due to misbehavior / flapping

**Rules:**
1.  **Policy runs before cost.** Always. `SELECTED = OPTIMIZE( FILTER( CANDIDATES ) )`. Never `FILTER( OPTIMIZE( ... ) )`. If you optimize first, you'll pick a cheap but forbidden option, then have to backtrack.
2.  **Policy must be explicit and auditable.** "We prefer customer routes" must be written as a rule, not implied in code. If you can't list your policy rules, you don't have policy, you have bugs.
3.  **Deny must be absolute.** If a candidate is denied, it must not be selected even if it's the *only* candidate. Better to have no route (and fail fast) than to violate policy (and leak traffic via forbidden path).
4.  **Policy changes must be versioned.** If policy changes, all decisions made under old policy must be re-evaluated. You need a policy version number, and a way to trigger re-selection on policy change.

**Decision:** What is denied even if it's cheapest?
- This is the question that reveals your real policy. If you can't name a denied option, you don't have policy, you just have cost.

### C. SELECTION — *Given allowed options, which is best?*

**Definition:** The algorithm that picks one (or N) from the filtered candidate set.

**Taxonomy of Selection Logics:**

| Selection Logic | How It Works | When to Use | Failure Mode |
| --- | --- | --- | --- |
| **Min Cost** | Pick lowest scalar cost. | When cost is total order. | Ties are arbitrary unless you define tie-breaker. |
| **Lexicographic** | Compare tuple element by element. First difference wins. | When cost is tuple / policy + cost. | First element dominates completely. Can hide important second element. |
| **First Match** | Pick first candidate that matches in ordered list. | When you have explicit priority list (firewall, ACL). | Order matters. If order is wrong, you pick wrong. |
| **Most Specific** | Pick candidate with longest / most specific key. | When rules overlap (LPM, firewall, URL routing). | Need a definition of "specific." |
| **Random** | Pick uniformly at random. | When you want distribution and don't care about stickiness. | No stickiness, causes reordering / cache misses. |
| **Hashed** | `hash(key) % N = choice`. | When you want distribution + stickiness without state. | When N changes, many keys remap. Need consistent hashing. |
| **Weighted** | Pick with probability proportional to weight. | When options have different capacities. | Needs accurate weights. Weights must be updated. |

**States:**
- `NO CANDIDATE` → Filtered set is empty
- `CANDIDATE SET` → Multiple allowed options
- `TIE` → Multiple options have identical best score
- `BEST SELECTED` → One winner chosen
- `SELECTION STABLE` → Winner hasn't changed for T
- `SELECTION FLAPPING` → Winner is changing rapidly

**Rules:**
1.  **Selection must be deterministic.** If two actors have the same candidate set and same policy, they must pick the same winner. Otherwise they disagree and you get loops. If you use random, you must seed it deterministically (e.g., hash of key).
2.  **Ties must be broken deterministically.** "Pick any" is not a rule. You need a tie-breaker: lowest ID, lowest IP, first in list, hash. If you don't define it, different implementations will pick differently.
3.  **No candidate must be a valid state.** If filtered set is empty, selection must return `NO CANDIDATE`, not a default. The default must be handled explicitly in Layer 4 (e.g., drop, forward to default, queue). Don't hide "no candidate" as "pick default" in selection.
4.  **Selection must be stable.** If best changes every second, you have oscillation. Use dampening: only switch if new best is *significantly* better (e.g., 10% better) or old best is dead. This is hysteresis.

**Decision:** What is your tie-breaker?
- This is the most overlooked question. Most systems have a tie-breaker bug because they assume ties never happen. Ties happen constantly in real systems.

### D. MULTI-PATH — *Do we pick 1 or N?*

**Definition:** The decision to use multiple candidates simultaneously instead of one.

**Options:**

| Mode | Logic | When to Use |
| --- | --- | --- |
| **Single Path** | Pick 1 best, use only that. | When ordering matters, or state is per-path. |
| **Primary + Backup** | Pick best, pre-compute second-best as backup. Use backup only if primary fails. | When you need fast failover, but don't need load balancing. |
| **Equal-Cost Multi-Path** | Pick all with *equal* best cost, distribute via hash. | When you have parallel equal options and want capacity. |
| **Weighted Multi-Path** | Pick all, distribute proportional to weight / capacity. | When options have different capacities. |
| **Disjoint Multi-Path** | Pick N paths that share no nodes / links. | When you need resilience to single failure. |

**States:**
- `SINGLE` → Only one active
- `MULTI-ACTIVE` → Multiple active, distributing
- `DEGRADED` → One of N failed, still have N-1
- `FAILED` → All N failed

**Rules:**
1.  **Multi-path requires a distribution rule.** You cannot say "use all paths" without saying *how* to split. Hash, round-robin, weighted — pick one and make it deterministic for a given key if ordering matters.
2.  **Multi-path requires failure isolation.** If one path fails, it must not affect the others. If your paths share a link, they are not independent. Disjointness must be verified, not assumed.
3.  **Backup must be pre-computed.** If you compute backup *after* primary fails, you have a convergence gap. Pre-compute backup at selection time, even if you don't use it.
4.  **Multi-path changes cost.** If you use 2 paths, your effective capacity is sum, but your effective latency is max (if you need both) or min (if you need any). Define what "cost" means for a set, not just a single path.

**Decision:** Do you need capacity, resilience, or both?
- Capacity → ECMP / Weighted
- Resilience → Primary + Backup / Disjoint
- Both → Weighted Disjoint

### E. CONSTRAINT — *Are there hard requirements that override everything?*

**Definition:** A condition that must be satisfied for a candidate to be eligible, regardless of cost or policy preference.

Constraints are different from policy. Policy is about *preference* ("prefer customer"). Constraint is about *feasibility* ("must have bandwidth > 1G, or it's unusable").

**Taxonomy of Constraints:**

| Constraint Type | Logic |
| --- | --- |
| **Additive** | Sum along path must be < limit. `sum(latency) < 50ms` |
| **Bottleneck** | Minimum along path must be > limit. `min(bandwidth) > 1G` |
| **Exclusion** | Path must not contain X. `avoid(node X, region Y, link Z)` |
| **Inclusion** | Path must contain X. `must go via scrubbing center` |
| **Affinity** | Path must have property P. `must be encrypted, must be low-jitter` |

**States:**
- `UNCONSTRAINED` → No constraints applied
- `FEASIBLE` → Satisfies all constraints
- `INFEASIBLE` → Violates at least one constraint
- `CONSTRAINT RELAXED` → No feasible option, so we relaxed a constraint (must be logged)

**Rules:**
1.  **Constraints run before cost, with policy.** `FEASIBLE = FILTER_POLICY( FILTER_CONSTRAINT( CANDIDATES ) )`. Infeasible candidates are removed, not just penalized.
2.  **Infeasible must be explicit.** If no candidate is feasible, you must return `INFEASIBLE`, not a best-effort. Best-effort that violates a hard constraint is a bug, not a feature.
3.  **Constraint relaxation must be explicit and logged.** If you relax a constraint to get *any* path (e.g., "no path < 50ms, so use 80ms"), that must be a deliberate decision with an audit trail, not a silent fallback.
4.  **Additive constraints require global knowledge.** You cannot verify `sum(latency) < 50ms` with only local knowledge. You need path knowledge. This is why constrained shortest path is harder than shortest path.

## 3. The Interaction: How Cost + Policy + Selection + Constraints Combine

The order matters. This is the canonical pipeline:

```
CANDIDATES (from Layer 2)
  ↓
[1] CONSTRAINT FILTER → Remove infeasible
  ↓
[2] POLICY FILTER → Remove denied, rank preferred
  ↓
[3] COST SCORING → Score remaining
  ↓
[4] SELECTION → Pick best (or N best)
  ↓
[5] STABILITY CHECK → Is new best significantly better than current? If not, keep current.
  ↓
SELECTED
```

**Why this order?**
- If you score before filtering, you waste compute on infeasible options.
- If you select before stability check, you flap.
- If you filter policy after cost, you might pick a cheap forbidden option.

**Interaction 1: Policy vs. Cost**
Policy dominates cost. This is not a tradeoff, it's a hierarchy. Cost is only used *within* the allowed set. If you treat policy as just another cost element (e.g., "customer = -100"), you will eventually have a case where a very cheap forbidden option beats an expensive allowed option because the math outweighs the policy. Don't encode policy as cost. Keep it as a filter.

**Interaction 2: Selection vs. Stability**
Selection wants to pick the best *right now*. Stability wants to keep the current pick *unless* it's much worse. These conflict.
- **Solution:** Hysteresis. Only switch if `new_cost < old_cost * 0.9` (10% better) OR `old is dead`. This prevents oscillation from small noise.

**Interaction 3: Multi-Path vs. Selection**
Multi-path is not "selection = N." It's "selection = set." You need to define set cost. For ECMP, set cost = cost of any member (they're equal). For disjoint, set cost = cost of worst member (since failure of one shouldn't degrade too much).

## 4. Failure Modes — If You Get Decision Wrong

**Failure 1: Policy as Cost**
*Symptom:* Forbidden option is chosen because it's very cheap.
*Root cause:* You encoded "deny" as `cost = +1000` instead of filter.
*Fix:* Separate filter from scoring. Deny = remove, not penalize.

**Failure 2: Non-Deterministic Selection**
*Symptom:* Two actors with same inputs pick different winners, causing loop.
*Root cause:* Tie-breaker undefined, or random without seed.
*Fix:* Define deterministic tie-breaker: lowest ID, hash, etc.

**Failure 3: Oscillation / Flapping**
*Symptom:* Best changes every second, system never stabilizes, load spikes.
*Root cause:* Cost is noisy (instantaneous load) and no hysteresis.
*Fix:* Smooth cost (EWMA), add hysteresis (only switch if 10% better).

**Failure 4: Silent Constraint Violation**
*Symptom:* Path violates latency SLA, but system thinks it's fine.
*Root cause:* No feasible path, system silently fell back to best-effort.
*Fix:* Return INFEASIBLE explicitly, log relaxation as an event.

**Failure 5: No Backup**
*Symptom:* Primary fails, system takes 30 seconds to compute new path, traffic drops.
*Root cause:* Only computed best, not second-best.
*Fix:* Pre-compute backup at selection time.

## 5. Design Template for #3

Answer these before you design Layer 4 (Execution):

1.  **Cost:** What is your cost function? Scalar, tuple, or predicate? What is the order of tuple elements? Is it monotonic?
2.  **Policy:** What is denied even if cheapest? List your allowlist / denylist / preferences explicitly.
3.  **Constraints:** What are hard constraints? Additive, bottleneck, exclusion, inclusion? What happens if no candidate is feasible?
4.  **Selection:** How do you pick? Min cost, lexicographic, first match, most specific, hashed? What is your tie-breaker?
5.  **Multi-Path:** Single, primary+backup, ECMP, weighted, disjoint? How do you distribute? How do you handle failure of one?
6.  **Stability:** What is your hysteresis? How much better must new best be to switch? How do you smooth noisy cost?
7.  **Audit:** Can you answer "Why did you pick this?" for any decision? What inputs, what policy version, what cost?

If you can answer those, you have Layer 3 done.

---

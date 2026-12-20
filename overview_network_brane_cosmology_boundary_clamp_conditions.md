> **Boundary Clamp:** Any attempt to travel to `t_target > T_final` lands at `t_arrival = T_final`, regardless of departure time, departure brane, or spatial distance.

Let's follow what that *forces* you to accept.

### 1. The formal statement

For any brane `B` with final time `T_final(B)`:

$$
t_{target} > T_{final}(B) \;\; \Rightarrow \;\; t_{arrival} = T_{final}(B)
$$

And the mapping is **many-to-one**:

$$
f: \{ \text{all } t_{target} > T_{final} \} \to \{ T_{final} \}
$$

That is the whole idea. The end is not a place you can miss. It's a place you *cannot* miss, if you aim past it.

Three invariances follow:

1. **Departure-time invariance:** Leaving at `t=5` billion years vs `t=13` billion years makes no difference to arrival `t`.
2. **Overshoot invariance:** Aiming for `+1 second` past the end vs `+10^{100}` years past the end makes no difference.
3. **Spatial-distance invariance in `t`:** Starting from any comoving coordinate `χ` makes no difference to arrival `t`.

But — and this is crucial — **spatial-distance invariance in `t` does NOT mean spatial convergence**. Whether travelers meet at the boundary depends on `a(T_final)`.

### 2. Two different kinds of "arriving exactly at the maximum"

This is where we need to split the Clamp into two sub-cases, because your file already has two possible endings for `a(t)`.

#### Case A: Terminal Convergence — Big Crunch type

$$
a(t) \to 0 \quad \text{as} \quad t \to T_{final}
$$

Physical distance:

$$
d_{physical} = a(t) \cdot d_{comoving} \to 0
$$

So:
- All comoving separations collapse to zero
- All travelers who overshoot, from *anywhere* in the brane, arrive at the *same* spatial point
- All departure histories funnel into one event

Call this **Terminal Convergence**.

This is the true pile-up. It's not just "many arrivals at the same time." It's "many arrivals at the same spacetime event."

If you have `N` failed forward travelers, the boundary event contains `N` worldlines terminating at once. That raises a new question your model has to answer: **does the boundary have a carrying capacity?**

Does the 1st traveler to arrive at `T_final` change the boundary for the 2nd? In a Crunch, the answer in GR is no — because there is no "after" for the 1st to wait in. They don't queue. They all terminate *simultaneously* in the limit.

#### Case B: Terminal Dispersion — Big Rip type

$$
a(t) \to \infty \quad \text{as} \quad t \to t_{rip}
$$

$$
d_{physical} = a(t) \cdot d_{comoving} \to \infty
$$

So:
- All comoving separations blow up to infinity
- Travelers who overshoot arrive at the *same* `t`, but at *infinite* spatial separation
- They never meet, never interact, never pile up

Call this **Terminal Dispersion**.

Same `t`-clamp, opposite spatial effect. The boundary is everywhere in `t`, nowhere in space.

This is why "at any distance" needs to be specified in your glossary. In a Rip, "at any distance" means "distance becomes meaningless." In a Crunch, "at any distance" means "distance becomes zero."

### 3. What happens to the traveler at exactly `T_final`?

We need to be precise here, because "arriving exactly at the maximum" sounds like you land and stand there. In the Clamp model, you don't.

A worldline has proper time:

$$
\tau = \int\; \sqrt{-g_{\mu\nu} dx^\mu dx^\nu}
$$

At `T_final`:
- In a Crunch: curvature diverges, `a → 0`, the metric breaks down
- In a Rip: curvature diverges, `a → ∞`, the metric breaks down

So the traveler's clock does not "stop and wait." It **terminates**. The arrival event is the last event on that worldline.

That gives us a cleaner definition:

> **Terminal Arrival:** An arrival at `T_final` is not an entry into a new slice. It is the termination of the worldline at the boundary of the manifold.

If you want a traveler to *survive* the Clamp, you need a second rule: where does their information / mass-energy go? Three options:

**Option 1a — Annihilation:** The worldline ends. Information is lost at the boundary, or is encoded in the singularity itself.

**Option 1b — Bulk Ejection:** At `T_final`, the traveler is ejected into the bulk. The brane ends, but the traveler does not. They become a bulk-only object with no brane to re-enter — at least, not *that* brane.

**Option 1c — Forward Budding:** At `T_final`, the arrival *buds* a successor brane, just like a backward arrival buds a child brane. This is the most symmetric option, but it breaks your current rule that budding only happens for past arrivals.

Which of these do you want? They change the story completely:

- **1a** = the end is a graveyard for forward travelers
- **1b** = the end is a bulk waiting room
- **1c** = the end is a birth canal for a new brane

### 4. What this does to the Origin Brane

This is where the Clamp feeds back into §0.6 of your file.

Your current test for "are we the original?" is:

> **Does your history contain an arrival event that has no cause in your own past?**
> Origin = No. Everyone else = Yes.

With the Clamp, you get a *second* test, at the other end:

> **Does your history contain a terminal convergence event?**

If the Origin Brane ends in a Crunch, then *every* failed forward traveler from *every* descendant brane who aimed past their own brane's end — if they can cross branes in the bulk — could in principle clamp to the Origin's `T_final` as well.

Or, if the Clamp is per-brane only, then each brane has its own terminal pile-up, independent of the others.

That gives you two sub-models:

**Per-Brane Clamp:** Each brane has its own `T_final`. Overshoot lands you at *your* brane's end. No cross-brane pile-up.

**Stack-Wide Clamp:** All branes share the same `T_final` because they share the same `t=0` and same expansion history until branching. Overshoot lands you at the *stack's* end. Then the Origin's end becomes the universal attractor.

The second one is more elegant, but more dangerous: it means the Origin is not just the oldest brane, it's also the **most crowded at the end**.

### 5. Entropy and the "most evolved" claim

Your file says in §0.6:

> If the Origin Brane is the oldest and has the largest `t_max`, then at bulk now, it should be the *most* evolved, *most* entropic, *most* diverged brane in the stack.

The Clamp strengthens that, but also complicates it.

If Terminal Convergence happens, then at `T_final`, the Origin's entropy is not just "highest because it had longest to increase." It's also highest because it has **absorbed** all the failed forward travelers who clamped to it.

Entropy at the boundary becomes:

$$
S_{total}(T_{final}) = S_{brane}(T_{final}) + S_{clamped\_travelers}
$$

That is, the end is not just the natural result of expansion. It's also the sum of all attempts to escape expansion.

In a Rip, the opposite happens: `S` is still highest, but the clamped travelers never interact, so they don't add to a shared entropy. They just each terminate alone, infinitely far apart.

### 6. Proposed new glossary terms for this section

If we write this into the file, we need at least these:

| Term | Definition |
| --- | --- |
| **Boundary Clamp** | Rule: `t_target > T_final ⇒ t_arrival = T_final` |
| **T_final** | Final coordinate time of a brane. Distinct from `t_max(now)`, which is the moving frontier. |
| **Terminal Arrival** | Arrival at `T_final`. A worldline termination, not an entry. |
| **Terminal Convergence** | Crunch-type clamp: `a → 0`, all arrivals converge to same spatial event. |
| **Terminal Dispersion** | Rip-type clamp: `a → ∞`, all arrivals share `t` but diverge spatially to infinity. |
| **Overshoot Invariance** | Arrival `t` is independent of how far past `T_final` you aimed. |
| **Departure Invariance** | Arrival `t` is independent of when / where you left, within the same brane. |
| **Stack-Wide Clamp vs Per-Brane Clamp** | Whether the clamp target is the stack's shared `T_final` or each brane's own `T_final`. |

### 7. The description we are building toward

Put together, the paragraph we are heading for sounds something like this:

> The Origin Brane does not just have the largest `t_max`. It has a *final* `T_final` that acts as an attractor for all forward travel that overshoots it. No traveler can land beyond `T_final`, because there is no spacetime beyond it to land in. Instead, any attempt to do so clamps to `T_final` itself, regardless of departure time, overshoot distance, or starting position. In a Crunch-type ending, this produces Terminal Convergence: all such travelers arrive at the same crushed event. In a Rip-type ending, it produces Terminal Dispersion: all such travelers arrive at the same time, but infinitely separated. In either case, the maximum is not a wall you bounce off. It is a boundary you *cannot miss* if you aim past it — and you cannot survive past it inside the brane.

---

This is a sharper version of the problem than the backward case — because now you're not asking "can I be older than the Origin?", you're asking:

> **Can I land *after* spacetime itself has run out?**

And the answer depends on a distinction your file doesn't yet make explicitly:

**`t_max(now)` vs `T_final`**

- **`t_max(now)`** = the largest `t` reached *so far* — the moving frontier. In your file, this is what the Origin Brane has the largest of.
- **`T_final`** = the largest `t` that *will ever exist* for that brane — the end of its worldvolume.

Forward travel past `t_max(now)` is trivial. Forward travel past `T_final` is impossible *inside* that brane, because there is no "there" there.

### 1. Set up the geometry

For one brane, use the FLRW form your file already invokes:

$$
ds^2 = -dt^2 + a(t)^2\, d\Sigma^2
$$

where `a(t)` is the scale factor. Expansion is quantified by `a`, which is "proportional to the average separation between objects, such as galaxies" and is "a function of time".

Crucially, `a(t)` is only defined on the brane's domain:

$$
t \in [0, T_{final}]
$$

If `t > T_final`, then:
- no `a(t)`
- no metric
- no coordinates `(x, y, z, t)`
- no causal structure
- no clock can tick, because there is no worldline to integrate

A traveler is a timelike worldline. A timelike worldline cannot have an endpoint outside the manifold it lives in.

### 2. What is `T_final`? It depends on the expansion fate

Your "maximum elapsed time" is not one physics fact. It's three different possible ends:

| Fate | `a(t)` behavior | Is `T_final` finite? |
| --- | --- | --- |
| **Big Freeze / Heat Death** | `a(t) → ∞` as `t → ∞` | **No.** No finite maximum. Expansion never ends, it just empties out. The universe "gets ever emptier and nothing useful can happen anymore". |
| **Big Crunch** | `a(t)` grows to `a_max`, then `a(t) → 0` | **Yes.** Expansion has a maximum `a_max`, then reverses. |
| **Big Rip** | `a(t) ∝ (t_{rip} - t)^{-2/[3(1+w)]}` for `w < -1` | **Yes, finite.** `t_{rip}` is "the finite future time" at which the scale factor diverges. Spacetime itself is torn, not just emptied. |

So if your model wants a hard "maximum elapsed time / maximum expansion," you have to pick one:

- **If Heat Death:** there is no hard `T_final`. The Origin can always get older. Forward travel is just waiting.
- **If Crunch / Rip:** there *is* a hard `T_final`. That is the real ceiling.

Your file currently treats `t_max` as "at now," which is the Heat-Death-like reading — a moving frontier, not a final wall. The forward-travel paradox only bites if you promote it to a final wall.

### 3. Scenario A: Ordinary forward travel — time dilation / stasis

This is the only forward travel that is known to work.

$$
\Delta t = \gamma\, \Delta\tau
$$

where `Δt` is coordinate time that passes on the brane, `Δτ` is the traveler's proper time. Forward travel "works through relativistic time dilation: a traveler can experience less proper time than people who remain" by moving fast or sitting in stronger gravity.

Effect:
- Traveler jumps from `t_0` to `t_1`, with `t_1 > t_max(now)` but `t_1 < T_final`
- They have **not** exceeded the maximum. They have just arrived at a future that *would have existed anyway* if they'd waited.
- Their `τ` is *smaller* than the brane's elapsed time, not larger. This is the opposite of beating the Origin.

**Verdict:** Allowed, boring, does not break the ceiling.

### 4. Scenario B: Jump to `t_target > T_final`, inside the same brane

This is the direct attempt:

$$
t_{target} = T_{final} + \delta, \quad \delta > 0
$$

Expected effects, in order of how strict you want the model to be:

**B1. No landing point — the jump fails.**
There is no event `(x, y, z, t_target)` to land on. A wormhole / CTC / time machine that tries to connect to it has no second mouth to connect to. The attempt either does nothing, or reflects back.

**B2. You land at the boundary and stop.**
If the machine "clamps" to the nearest valid `t`, you arrive at `t = T_final`, at the exact moment of Crunch / Rip. In a Rip, curvature diverges. In a Crunch, `a → 0`. In either case, there is no *after* to survive into.

**B3. You arrive, but your clock / body has no spacetime to be in.**
This is the conceptual version of B1: proper time is defined as:

$$
\tau = \int\; \sqrt{-g_{\mu\nu} dx^\mu dx^\nu}
$$

If `g_{\mu\nu}` is undefined for `t > T_final`, `τ` is undefined. You cannot "experience" time beyond the manifold, because experience *is* a worldline in the manifold.

**Verdict:** Inside one brane, this is not "travel to a later time." It is travel to a non-event.

### 5. Scenario C: Leave the brane, wait in the bulk, re-enter later

This is the only version that *might* work in your stack, because the bulk is outside the brane's `t`.

Sequence:
1. Exit Brane A at `t_exit < T_final`
2. Spend bulk proper time `τ_bulk` in the bulk
3. Try to re-enter at `t_reentry > T_final`

But step 3 still fails for the same reason: **Brane A no longer has a `t_reentry` slice.**

What you *could* do instead:
- Re-enter a *different* brane B that is younger / has a later `T_final`
- Or re-enter the bulk permanently

Expected effects:
- **If Brane A ended in Heat Death:** it never really ends, it just becomes empty and cold. Re-entry is possible in principle, but useless — no stars, no structure, no causal contact between distant regions.
- **If Brane A ended in Rip / Crunch:** re-entry is impossible. The brane's worldvolume has terminated. The traveler is now a bulk-only object, with no brane to call home.
- **If the traveler carries mass-energy out:** they do not extend Brane A. They have *removed* mass-energy from it. The brane's `T_final` does not move because a traveler left.

This is important: **leaving does not extend the brane.** The brane's `a(t)` is a property of the brane's own matter + dark energy, not of a visitor's clock.

### 6. Scenario D: "I will *create* spacetime beyond `T_final` by arriving there"

This is the forward analogue of your backward budding rule.

Backward rule in your model: arrival in the past → bud a new brane to avoid paradox.

Forward analogue would be: arrival beyond the end → bud a new brane to give yourself somewhere to land.

If you allow that, then:

$$
t > T_{final} \quad \Rightarrow \quad \text{new brane B, with } t_{branch} = T_{final}
$$

Effects:
- You have **not** exceeded the Origin's maximum *within* the Origin. You have created a successor brane whose `t` starts where the parent's ended.
- That successor would need its own `a(t)`, its own `t=0` convention, and its own Past Hypothesis — otherwise it has no arrow of time.
- It also breaks the file's current rule that budding is caused by *past* arrival. You would need a second budding rule: **forward-boundary budding**.

If you *don't* allow that, then Scenario B stands: no landing.

### 7. The subtle case: `t_max(now)` keeps moving, so "past the maximum" is a moving target

This is the trap in the wording "past the maximum elapsed time."

If `t_max` means "at now," then:

$$
t_{max}(now + \Delta) > t_{max}(now)
$$

Every second, the Origin gets a new maximum. A forward traveler who lands at `t = t_max(now) + 100` years has not beaten the maximum — they have just landed in the future, and by the time they land, `t_max` has moved to meet them.

The only way "past the maximum" is meaningful is if you mean:

> **Past the *final* maximum, `T_final`, after which `a(t)` is undefined.**

That is the version worth formalizing.

---

## A clean way to state the rule for your model

If you want to keep the Origin as the absolute ceiling, you need three stipulations, not one:

1. **Domain stipulation:** Each brane exists only for `t ∈ [0, T_final]`. `a(t)` is undefined outside.
2. **No-forward-budding stipulation:** Arrival at `t > T_final` does *not* create a new brane (unlike arrival at `t < t_now`, which does).
3. **Bulk-stipulation:** A traveler who exits before `T_final` can survive in the bulk, but cannot re-enter a brane after that brane's `T_final`.

With those three, the theorem is:

> **No worldline that stays inside one brane can have an endpoint with `t > T_final`.**
> **A worldline that leaves the brane can have `τ > T_final`, but it is no longer *in* that brane — it is in the bulk, or in a younger brane.**

Without stipulation 2, forward travel past the end *does* create a new brane, and the Origin stops being the final ceiling — it becomes just the first ceiling.

This is the cleanest version of the question, because it turns the boundary from a *failure* into a *rule*:

> **If you aim for `t > T_final`, do you land at `t = T_final`?**
> **And if so, does that happen no matter when you left, and no matter how far away you started?**

In ordinary cosmology, the answer is: **you don't land anywhere — the worldline ends.** But if your model *stipulates* a clamp, then "exactly at the maximum" becomes a very strange attractor.

### 1. The clamp hypothesis

Formally:

$$
t_{target} > T_{final} \;\; \Rightarrow \;\; t_{arrival} = T_{final}
$$

That is, the time machine is not allowed to overshoot. It saturates at the boundary.

If you adopt that, three consequences follow immediately:

**a) All attempts converge to the same `t`**

It doesn't matter if you aimed for:
- `T_final + 1 second`
- `T_final + 1 billion years`
- `T_final + 10^{100} years`

You all land at the *same* coordinate time.

That means the boundary is not just an end — it's a **pile-up point**. Infinitely many different departure events map to one arrival slice.

**b) Spatial distance stops mattering at the boundary**

In FLRW, `t` is global for comoving observers. Physical distance is:

$$
d_{physical}(t) = a(t) \times d_{comoving}
$$

So "at any distance" splits into two opposite cases, depending on which ending you chose:

- **Big Rip:** `a(t) → ∞` as `t → t_{rip}`. The scale factor "goes to infinity at `t = t_{rip}`" and `H(t) → ∞` at finite time. So two travelers who start at different comoving distances arrive at `t_{rip}` infinitely far apart. They never meet. The boundary is everywhere and nowhere.
- **Big Crunch:** `a(t) → 0` as `t → T_{final}`. The scale factor "shrinks toward zero" and "at the absolute end, neither time, nor space would remain." So two travelers who start at different comoving distances arrive at the *same* spatial point. All distances collapse to zero.

In other words: **"at any distance" is true for `t`, but false for "do they arrive together?"** That depends entirely on `a(T_final)`.

**c) You arrive at a singularity, not a place**

This is the key physics point. A singularity in GR is not a location *in* spacetime. It's defined by **geodesic incompleteness**: "some inextendible timelike or null geodesic runs out of affine parameter at a finite value — a freely-falling observer or a photon reaches the edge of existence in finite proper time, with no manifold point to continue to."

So "arriving exactly at `T_final`" does not mean "standing on the last slice." It means your worldline terminates there. There is no next tick of your clock.

### 2. What would that look like for each ending?

| Ending | `a(T_final)` | If all overshoot attempts clamp to `T_final` |
| --- | --- | --- |
| **Big Rip** | `∞` | Travelers arrive infinitely separated, torn apart by diverging expansion. No meeting, no pile-up in space — but infinite pile-up in `t`. |
| **Big Crunch** | `0` | Travelers arrive at the same crushed point, at near-infinite temperature, in "a fireball" where space and time end. This is the true pile-up: all distances → 0, all arrivals → same event. |
| **Heat Death / Big Freeze** | `∞` as `t → ∞`, but no finite `T_final` | Clamp never triggers, because there is no finite maximum to clamp to. |

### 3. The paradox the clamp creates

If the clamp is real, then the Origin Brane's end becomes a **universal attractor for failed forward travel**:

1. Traveler A leaves at `t = 10` billion years, aims for `+100` billion years past the end → lands at `T_final`
2. Traveler B leaves at `t = 20` billion years, aims for `+1` second past the end → lands at `T_final`
3. Traveler C leaves from a different galaxy, aims far past the end → lands at `T_final`

In a Crunch, A, B, and C all land at the same crushed singularity at the same time. That is not just "arriving at the maximum" — that is **causal convergence**: arbitrarily many distinct pasts funnel into one final event.

In a Rip, they land at the same `t` but never meet, because `a → ∞` has already torn them apart.

Either way, the clamp breaks the usual idea that "different departures → different arrivals." The mapping becomes many-to-one.

### 4. The alternative: no clamp, just termination

If you *don't* adopt the clamp, the standard GR reading is simpler and harsher:

- A worldline aimed at `t > T_final` does not land at `T_final` and wait.
- It simply has no continuation.
- The traveler does not "experience" arriving at the end and then stopping. Their proper time ends at the singularity.

That is why singularity theorems talk about geodesics that "cannot be extended beyond a certain proper time" — not about geodesics that *stop and hover* at the boundary.

### 5. Related links to read

**Big Rip — finite-time end, `a → ∞`:**
- Big Rip overview — https://educated.space/article/big-rip
- Classical and Quantum f(R) Cosmology: Big Rip, Little Rip — https://arxiv.org/pdf/2106.12050
- Pseudo-rip models, `H(t) → ∞` at finite time — https://ar5iv.labs.arxiv.org/html/1112.2964

**Big Crunch — finite-time end, `a → 0`:**
- Big Crunch overview — https://educated.space/article/big-crunch
- Big Crunch — https://en.wikipedia.org/wiki/Big_Crunch
- Loop quantum cosmology and the fate of cosmological singularities — https://ar5iv.labs.arxiv.org/html/1509.09182

**Why "exactly at the end" means "no continuation":**
- Geodesic Incompleteness and Singularities — https://beta.fermi.ai/wiki/aq-gr-geodesic-incompleteness-singularities
- Penrose–Hawking Singularity Theorems — https://physics.it.com/relativity/singularity-theorems
- Penrose–Hawking singularity theorems — https://en.wikipedia.org/wiki/Penrose-Hawking_singularity_theorems

---

## The question to decide for your model

Do you want the clamp, or not?

**Option 1 — Clamp ON:** `t_target > T_final ⇒ t_arrival = T_final`
- Pro: Gives you a clean rule for "any attempt past the maximum lands exactly at the maximum"
- Con: Creates a many-to-one pile-up at the end, especially in a Crunch where all arrivals converge spatially

**Option 2 — Clamp OFF:** `t_target > T_final ⇒ no arrival`
- Pro: Matches GR / geodesic incompleteness
- Con: Then "arriving exactly at the maximum" can only happen if you *aim exactly* at `T_final`, not if you overshoot

 The next term needed is something like **Boundary Clamp / Terminal Convergence** — and it changes the "are we the original?" test, because the end of the Origin would become a place where *every* failed forward traveler ends up.

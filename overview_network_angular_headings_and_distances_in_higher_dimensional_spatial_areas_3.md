This is where n-D stops being "just 3D with more numbers" and becomes a completely different kind of problem.

In 3D, all dimensions are basically equal. 1 meter in X = 1 meter in Y = 1 meter in Z. In n-D, that is almost never true.

A point in n-D isn't just a location. It's a **collected set of measurements**, and each dimension has its own:

1. **Scale**
2. **Resolution / Precision**
3. **Noise**
4. **Relevance / Focus**

If you ignore that, your distances and headings lie to you.

### 1. A point is a bundle of aspects

Let's define a point properly for n-D:

$$
\mathbf{p} = (p_1, p_2, ..., p_n)
$$

But really, each $p_k$ comes with metadata:

$$
\mathbf{p}_k = (value_k, \; scale_k, \; resolution_k, \; weight_k)
$$

Example: A robot arm state in 7-D:
- $p_1, p_2, p_3$ = joint angles in radians, resolution 0.001 rad, very precise
- $p_4$ = gripper force in Newtons, resolution 0.5 N, noisy
- $p_5$ = temperature in Celsius, resolution 1°, slow-changing
- $p_6, p_7$ = camera embedding values, unitless, resolution ∼0.01, high noise

If you compute plain Euclidean distance:

$$
d = \sqrt{\sum (a_k - b_k)^2}
$$

...you're adding radians + Newtons + Celsius together. That's nonsense. A 1° temperature difference will swamp a 0.001 rad joint difference, even though the joint difference matters 1000x more.

### 2. Resolution: The smallest meaningful step

Every dimension has a **resolution floor** — below this, differences are just noise.

Define for dimension $k$:

$$
\epsilon_k = \text{smallest meaningful change}
$$

Then the *effective* difference is not $(a_k - b_k)$, it's:

$$
\Delta_k' = \frac{a_k - b_k}{\epsilon_k}
$$

If $|\Delta_k'| < 1$, treat it as 0. You can't resolve it.

This creates a **quantized n-D space**. Two points aren't distinct unless they differ by at least one resolution unit in at least one dimension.

This is crucial for headings. In high-D, two vectors can look 89° apart (almost perpendicular) but actually be identical within resolution. Your heading calculation will chase noise.

**Practical rule:** Before you compute a heading, snap or dead-zone each dimension:

$$
\text{if } |a_k - b_k| < \epsilon_k \text{ then set difference to } 0
$$

### 3. Per-dimension distance vs. collected distance

You need *two* kinds of distance:

**A) Per-dimension distance vector:**

$$
\mathbf{d}_{per} = \left[ \frac{|a_1 - b_1|}{\epsilon_1}, \; \frac{|a_2 - b_2|}{\epsilon_2}, \; ..., \; \frac{|a_n - b_n|}{\epsilon_n} \right]
$$

This tells you *where* you are far. "We're 50 resolution units off in dimension 3, but only 0.2 units off in dimension 7."

For a robot, this is diagnostics. For an AI agent, this is explainability.

**B) Collected distance (scalar):**
This is where you combine them, but with weights $w_k$ for focus:

$$
d_{weighted} = \sqrt{ \sum_{k=1}^{n} w_k \left( \frac{a_k - b_k}{s_k} \right)^2 }
$$

Where $s_k$ is scale (to normalize units) and $w_k$ is focus.

This is the **Mahalanobis-like distance**. If $w_k$ is high, that dimension dominates your heading. If $w_k = 0$, you ignore that dimension entirely — you are *focusing*.

### 4. Focus = Changing the metric

This is the key insight for C: **Focusing is not filtering points. It's changing the geometry of the space.**

Imagine you have a 100-D embedding for a document. Dimensions 1-10 are topic, 11-20 are tone, 21-100 are style details.

If you want to find "same topic, different tone":

$$
w_{1-10} = 1.0, \quad w_{11-20} = 0.0, \quad w_{21-100} = 0.1
$$

Your distance function now *only cares* about topic. Two points that were far apart in full space become close in focused space.

If you want "same tone, any topic":

$$
w_{1-10} = 0.0, \quad w_{11-20} = 1.0
$$

Same points, different distances, different headings. The space warps around your focus.

Mathematically, you're applying a diagonal matrix $W$:

$$
d_W(\mathbf{a}, \mathbf{b}) = \| W(\mathbf{a} - \mathbf{b}) \|
$$

And the heading becomes:

$$
\hat{\mathbf{d}}_W = \frac{W(\mathbf{t} - \mathbf{p})}{\|W(\mathbf{t} - \mathbf{p})\|}
$$

You steer in *weighted* space, then map back.

### 5. Headings in n-D: Not one angle, but a spectrum

In 3D, heading difference is one angle $\theta$.

In n-D, the angle decomposes per dimension. You can compute a **per-dimension alignment**:

$$
\cos\theta_k = \frac{\text{contribution of dimension } k}{\text{total}}
$$

More usefully, compute the **heading vector** itself:

$$
\mathbf{h} = \mathbf{t} - \mathbf{p}
$$

Then look at its *profile*:

$$
\text{profile}_k = \frac{|h_k| / s_k}{\|\mathbf{h}_{normalized}\|}
$$

This tells you: "To get to the target, 70% of my movement needs to be in dimension 4, 20% in dimension 1, 10% spread across the rest."

That's your steering instruction in n-D. A robot arm doesn't just "turn 64°." It says: "Rotate joint 3 by 0.8 rad, joint 1 by 0.1 rad, ignore the rest."

And the **resolution aspect** comes back: If $\text{profile}_k$ is below your resolution threshold, don't bother moving in that dimension. You'll just add noise.

### 6. The Curse: Why headings get useless in very high-D

Here's the trap. As $n \to \infty$ with random points:

- All pairwise distances become almost equal
- All vectors become almost perpendicular ( $\cos\theta \approx 0$)

So if you have 1000 dimensions and you haven't focused, *every* heading looks like 90° away. Your agent thinks everything is equally far and equally unrelated.

The fix is exactly what we just did: **You must focus.**

1.  **Dimensionality reduction:** Project onto the $m$ dimensions that matter ( $m << n$). This is PCA, or attention.
2.  **Weighting:** Set $w_k$ to zero for irrelevant dimensions.
3.  **Resolution gating:** Drop dimensions where $|a_k - b_k| < \epsilon_k$.

After focusing, you are no longer in 1000-D. You're in effective 5-D or 10-D, where headings actually mean something again.

### A Complete n-D Heading System

So the full loop for C looks like this:

**State per point:**
$\mathbf{p}$ + per-dimension $scale_k$, $\epsilon_k$, $w_k$

**Step 1 - Focus:**
Choose weights $W$ for current task. Zero out irrelevant dimensions.

**Step 2 - Resolve:**
Compute $\Delta = \mathbf{t} - \mathbf{p}$. Zero out any $|\Delta_k| < \epsilon_k$.

**Step 3 - Normalize:**
$\Delta_k' = \Delta_k / s_k$

**Step 4 - Collected distance:**
$d = \sqrt{\sum w_k (\Delta_k')^2}$

**Step 5 - Heading profile:**
$\hat{\mathbf{h}}_k = w_k \Delta_k' / d$ — this is your per-dimension steering vector

**Step 6 - Move:**
$\mathbf{p}_{new} = \mathbf{p} + \alpha \cdot \hat{\mathbf{h}}$ where $\alpha$ is step size, limited by resolution: don't move less than $\epsilon_k$ or you're just jittering.

You now have both views:
- **Per-dimension:** "Where am I off, by how many resolution units?"
- **Collected:** "How far overall, in focused space, and what's the dominant direction?"

---

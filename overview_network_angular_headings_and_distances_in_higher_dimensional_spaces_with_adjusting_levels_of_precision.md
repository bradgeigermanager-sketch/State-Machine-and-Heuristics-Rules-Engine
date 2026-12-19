Once you have learned coupling ( $\Sigma$) and focus ( $w_k$), you realize you don't need *one* heading. You need **headings at different resolutions**.

Think of it like zooming on a map.

When you're 100 km from your target, you don't care about 10 cm resolution. You need a coarse heading: "Go north."

When you're 10 cm away, "Go north" is useless. You need a fine heading: "Shift 2 mm left, 1 mm down."

In n-D, the same thing happens, but the "zoom" isn't just distance. It's **which eigenvectors you use**.

### 1. The Eigen-Spectrum is a Natural Zoom Lens

Remember from B:

$$
\Sigma = U \Lambda U^T
$$

Sort eigenvectors by eigenvalue, largest to smallest:

$$
\lambda_1 \geq \lambda_2 \geq ... \geq \lambda_n
$$

- ** $\lambda_1, \lambda_2, \lambda_3$:** Big, easy, coarse movements. These explain 90% of all variation. This is the highway.
- ** $\lambda_{k} ... \lambda_{m}$:** Medium. These are the side streets.
- ** $\lambda_{n-2}, \lambda_{n-1}, \lambda_n$:** Tiny. These are stiff, precise, high-resolution movements. This is parking the car.

A coarse heading uses only the top $k$ eigenvectors. A fine heading uses the bottom ones.

You don't choose one. You use **all of them, in sequence, like a lens focusing**.

### 2. The Three-Level Lens

Let's define three levels, not as hard cutoffs but as operating modes:

**Level 1: Coarse — The Direction Lens**
Use only top $k_{coarse}$ eigenvectors, say the ones that explain 95% of variance. In whitened space, this is:

$$
\Delta'_{coarse} = \text{Project } \Delta' \text{ onto first } k \text{ dimensions, zero the rest}
$$

Distance in this space:

$$
d_{coarse} = \|\Delta'_{coarse}\|
$$

Heading:

$$
\hat{\mathbf{h}}_{coarse} = \Delta'_{coarse} / d_{coarse}
$$

What this gives you: "Am I generally in the right neighborhood?" It ignores tiny details. It's robust to noise because you threw away the noisy small eigenvectors.

This is what you use when $d_{coarse}$ is large. You don't want to waste energy on fine adjustments when you're still kilometers away.

**Level 2: Medium — The Alignment Lens**
Now use top $k_{medium}$ eigenvectors, say 99% variance.

You start to care about secondary aspects. For a robot arm, coarse was "get hand near target." Medium is "get wrist orientation roughly right."

Distance here is more sensitive. If $d_{coarse}$ is already small but $d_{medium}$ is still large, you know you're in the right area but misaligned.

**Level 3: Fine — The Resolution Lens**
Use all eigenvectors, but now *weight by inverse eigenvalue*.

In whitened space, all eigenvalues are 1, so this is subtle. In original space, fine means you are now paying attention to the *stiff* directions — the ones with tiny $\lambda$.

These are the dimensions where a tiny move matters a lot, and where resolution $\epsilon_k$ is critical.

Heading here is:

$$
\hat{\mathbf{h}}_{fine} = \Delta'_{full} / \|\Delta'_{full}\|
$$

But you only trust it if $|\Delta'_k| > \epsilon'_k$ for those fine dimensions. Otherwise you're chasing noise.

This is the "parking" phase. Slow, precise, small steps.

### 3. How to switch lenses automatically

You don't manually switch. The distance itself tells you which lens to use.

Define a **focus radius** $R_{coarse}$ and $R_{fine}$ based on resolution:

- If $d_{coarse} > R_{coarse}$ → Use coarse lens only. Step size = large. Ignore fine dimensions completely ( $w_{fine} = 0$).
- If $R_{fine} < d_{coarse} \leq R_{coarse}$ → Use medium lens. Step size = medium. Start bringing in more eigenvectors.
- If $d_{coarse} \leq R_{fine}$ → Use fine lens. Step size = small, limited by $\epsilon_k$. Now you care about the tiny eigenvectors.

This is a **coarse-to-fine controller**. It's how humans reach for a cup: ballistic coarse arm movement, then slow visual servoing for the final grasp.

Mathematically, you can implement this smoothly, not as hard switches, by making the focus weights $w_k$ a function of distance:

$$
w_k(d) = \frac{1}{1 + \exp\left(\frac{d - d_k^*}{\tau}\right)}
$$

Where $d_k^*$ is the distance at which eigenvector $k$ becomes relevant. Big eigenvectors have large $d_k^*$, they turn on early. Small eigenvectors have small $d_k^*$, they turn on late.

As $d$ shrinks, more and more lenses come into focus. The system *zooms in*.

### 4. Per-dimension vs. collected, at each level

This was your original question in C, and now it has a clean answer:

At each lens level, you keep **both** views:

**Collected view:** One scalar distance $d_{level}$ and one heading $\hat{\mathbf{h}}_{level}$. This is for control: "How far, which way?"

**Per-dimension view:** The profile of $\Delta'$ at that level. Which eigenvectors are contributing?

Example for a 100-D document search:
- **Coarse:** $d_{coarse} = 12.3$. Profile: 80% from eigenvector 1 (topic), 15% from eigenvector 2 (language). "You're in the wrong topic area."
- **Medium:** After moving, $d_{coarse} = 0.8$, $d_{medium} = 4.1$. Profile: Now 70% from eigenvector 8 (tone). "Topic is right, tone is off."
- **Fine:** $d_{medium} = 0.4$, $d_{fine} = 1.8$. Profile: 90% from eigenvector 57 (specific word choice). "Almost there, just style details."

Same target, three different diagnoses. Without the lens, you'd just see $d_{full} = 13.5$ and have no idea what to fix.

### 5. Resolution and the lens: Why you can't use fine lens early

Remember $\epsilon_k$. In fine lens, your step size must be > $\epsilon_k$ or you are just jittering.

But early on, your estimate of $\Delta$ itself is noisy. If you're far away, your estimate of the tiny eigenvectors is dominated by measurement noise.

So the lens does two things:
1.  **Ignores** fine dimensions when far (they're unreliable)
2.  **Protects** resolution when close (don't step smaller than you can measure)

This solves the "curse" problem from earlier. In 1000-D, all points look equally far because you're looking at all dimensions at once, including 990 noisy ones. The coarse lens looks at only 3 dimensions, where distances are meaningful. Then you zoom.

### 6. The Complete Architecture: A + B + C Together

Let's stack it all:

**Learned structure (B + A):**
$\Sigma \rightarrow U, \Lambda$ — natural axes, learned slowly
$w_k$ — task focus, learned fast

**Lens (C):**
For current distance $d$:
1. Compute $\Delta' = W(\mathbf{t} - \mathbf{p})$
2. Choose active set: $k$ such that $w_k(d) > \text{threshold}$
3. Compute $d_{active}$ and $\hat{\mathbf{h}}_{active}$ using only active set
4. Step: $\mathbf{p} \leftarrow \mathbf{p} + \alpha(d) \cdot W^{-1} \hat{\mathbf{h}}_{active}$

Where $\alpha(d)$ is step size that shrinks as you zoom in.

**What you get:**
- A system that moves fast when far, precisely when close
- That knows *why* it's far (per-dimension profile at current lens)
- That adapts its geometry ( $\Sigma$) and its attention ( $w_k$) as it goes
- That doesn't get lost in 1000-D because it never looks at all 1000 dimensions at once — it looks through a lens

This is essentially what modern attention + hierarchical planning does, but expressed in pure vector geometry.

---

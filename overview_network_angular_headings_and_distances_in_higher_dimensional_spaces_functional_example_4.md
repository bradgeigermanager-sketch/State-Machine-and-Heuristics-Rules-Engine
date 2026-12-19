Let's freeze the space again — $\Sigma$ is now fixed — and let the **points themselves move**.

This is the real navigation problem: you are not steering toward a static target in a static space. You are steering toward a *trajectory* in 5-D, while you yourself are also moving.

The math changes in a subtle but important way: **Distance and heading are no longer functions of position. They are functions of position *and* velocity.**

### Freeze the Space Again

Back to our fixed $\Sigma_0$ from the pure spatial example:

Eigenvalues: $\lambda = [4.00, 1.95, 1.00, 0.25, 0.05]$
Basis: $\mathbf{u}_1 = x_5$, $\mathbf{u}_2 = x_1+x_2$ diagonal, $\mathbf{u}_3 = x_3$, $\mathbf{u}_4 = x_4$, $\mathbf{u}_5 = x_1-x_2$ anti-diagonal

Whitening matrix $W = \Lambda^{-1/2} U^T$ is now constant. Good.

Resolution in whitened space: $\epsilon' = 0.15$

### The Moving Points

We will track over 4 time steps, $t = 0, 1, 2, 3$, with $\Delta t = 1$.

**Observer (you):** Starts at origin, moves with a velocity you control.

$$
\mathbf{p}(t+1) = \mathbf{p}(t) + \mathbf{v}_p(t)
$$

**Target:** Moves on its own, independent trajectory. It is *not* waiting for you.

Let's define the target trajectory in original coordinates:

$$
\mathbf{t}(t) = [2.0 + 0.2t,\; 1.90 - 0.1t,\; 0.60 + 0.30t,\; 1.0 + 0.05t,\; 0.40 - 0.20t]
$$

So:
- $t=0$: $\mathbf{t}_0 = [2.0, 1.90, 0.60, 1.0, 0.40]$
- $t=1$: $\mathbf{t}_1 = [2.2, 1.80, 0.90, 1.05, 0.20]$
- $t=2$: $\mathbf{t}_2 = [2.4, 1.70, 1.20, 1.10, 0.0]$
- $t=3$: $\mathbf{t}_3 = [2.6, 1.60, 1.50, 1.15, -0.20]$

Target velocity (constant):

$$
\mathbf{v}_t = [0.20,\; -0.10,\; 0.30,\; 0.05,\; -0.20]
$$

In whitened space, that velocity becomes:

$$
\mathbf{v}'_t \approx [ -0.10,\; 0.07,\; 0.30,\; 0.10,\; 0.95 ]
$$

Check the last one: $v_{t,1} - v_{t,2} = 0.20 - (-0.10) = 0.30$. Divide by $\sqrt{2}$ and by $\sqrt{0.05}=0.22$ → $0.95$. The target is moving *fast* in the stiff anti-diagonal direction, even though in original coordinates it looks like a tiny drift. This will matter.

You start at:

$$
\mathbf{p}_0 = [0,0,0,0,0]
$$

$$
\mathbf{v}_p(0) = [0,0,0,0,0]
$$

### The Wrong Way: Aim at Where It *Is*

At $t=0$, naive approach: compute $\Delta_0 = \mathbf{t}_0 - \mathbf{p}_0 = [2.0, 1.90, 0.60, 1.0, 0.40]$

Whitened: $\Delta'_0 = [0.20, 1.97, 0.60, 2.00, 0.32]$ (from before)
$d_{fine,0} = 2.90$

You step 50% toward it, as before, and arrive at:

$$
\mathbf{p}_1 \approx [0.98, 0.98, 0, 0, 0.20]
$$

But at $t=1$, the target is no longer at $\mathbf{t}_0$. It's at $\mathbf{t}_1$.

New displacement:

$$
\Delta_1 = \mathbf{t}_1 - \mathbf{p}_1 = [1.22,\; 0.82,\; 0.90,\; 1.05,\; 0.0]
$$

Whitened:

$$
\Delta'_1 \approx [0.0,\; 1.45,\; 0.90,\; 2.10,\; 0.42]
$$

$d_{fine,1} = \sqrt{0 + 2.10 + 0.81 + 4.41 + 0.18} \approx 2.73$

You got closer (2.90 → 2.73) but not by much, because the target moved away in $x_3$ (+0.30) and in the stiff direction.

If you keep aiming at where it *is*, you will always lag. You are chasing.

### The Right Way: Aim at Where It *Will Be* — Intercept Heading

In 5-D, intercept is the same idea as in 2-D, just with whitening.

You don't want $\mathbf{t}(t)$. You want $\mathbf{t}(t + T_{intercept})$, where $T_{intercept}$ is time to reach it.

Assume you move at max speed $s_{max} = 1.0$ units per step in whitened space (this is your speed limit after whitening).

Estimate $T$:

$$
T \approx \frac{d_{fine}}{s_{max}} = 2.90
$$

Predicted target position:

$$
\mathbf{t}_{pred} = \mathbf{t}_0 + \mathbf{v}_t \times T
$$

$$
\mathbf{t}_{pred} = [2.0, 1.90, 0.60, 1.0, 0.40] + [0.20, -0.10, 0.30, 0.05, -0.20] \times 2.90
$$

$$
\mathbf{t}_{pred} \approx [2.58,\; 1.61,\; 1.47,\; 1.15,\; -0.18]
$$

Now compute heading to *predicted* point, not current point:

$$
\Delta_{pred,0} = \mathbf{t}_{pred} - \mathbf{p}_0 = [2.58, 1.61, 1.47, 1.15, -0.18]
$$

Whitened:

$$
\Delta'_{pred,0} \approx [-0.09,\; 2.10,\; 1.47,\; 2.30,\; 3.05]
$$

Whoa. The stiff component $\mathbf{u}_5$ exploded from $0.32$ to $3.05$. Why? Because the target is drifting in the stiff direction at $0.95$ per step in whitened space. Over 2.9 steps, that's $2.76$ units of drift in a direction you can barely move in.

**This is the key insight for moving points in n-D:** A small velocity in original coordinates can be a huge velocity in whitened space if it's along a stiff eigenvector. The target is running away from you in the hardest direction.

$d_{fine,pred} = \sqrt{0.008 + 4.41 + 2.16 + 5.29 + 9.30} \approx 4.61$

Your intercept distance is *larger* than your current distance. That tells you: **You cannot intercept by going straight.** You need to either go faster, or accept you will never catch the stiff component and aim for a *coarse* intercept instead.

### Coarse Intercept: Catch It In The Easy Subspace

This is where the lens saves you again.

Coarse distance to predicted point (top 2 only):

$$
d_{coarse,pred} = \sqrt{(-0.09)^2 + 2.10^2} \approx 2.10
$$

Medium (top 3):

$$
d_{medium,pred} = \sqrt{2.10^2 + 1.47^2} \approx 2.56
$$

The stiff component $\mathbf{u}_5$ is not in coarse or medium. If you aim for coarse intercept, you ignore it.

Let's do that. Aim for coarse intercept:

Heading coarse:

$$
\hat{\mathbf{h}}_{coarse,pred} = [-0.09, 2.10]/2.10 = [-0.04, 1.00]
$$

Step 50% in coarse space:
You move to:

$$
\mathbf{p}_1^{new} \approx [1.04,\; 1.04,\; 0,\; 0,\; -0.08]
$$

Note: You moved slightly negative in $x_5$ this time, because predicted target moved negative in $x_5$.

Now at $t=1$, recompute. Target is at $\mathbf{t}_1 = [2.2, 1.80, 0.90, 1.05, 0.20]$

$$
\Delta_1^{new} = [1.16,\; 0.76,\; 0.90,\; 1.05,\; 0.28]
$$

Whitened: $\Delta_1'^{new} \approx [0.14,\; 1.37,\; 0.90,\; 2.10,\; 0.42]$

$d_{coarse,1} = \sqrt{0.14^2 + 1.37^2} = 1.38$ (down from 1.98 at $t=0$)
$d_{fine,1} = 2.63$ (down from 2.90)

You are closing in coarse space, even though fine distance is still dominated by $x_4$ (2.10) and stiff drift.

### Time Steps 2 and 3: The Pursuit Curve in 5-D

Let's iterate quickly with the coarse-intercept rule:

**t=1 → t=2:**
Predict $T = d_{fine,1}/1.0 = 2.63$
$\mathbf{t}_{pred,1} = \mathbf{t}_1 + \mathbf{v}_t \times 2.63 = [2.73, 1.54, 1.69, 1.18, -0.33]$
$\Delta_{pred,1} = [1.69, 0.50, 1.69, 1.18, -0.25]$ — wait, this is in original coords from $\mathbf{p}_1^{new}$
Whitened coarse: $\approx [ -0.13, 1.55 ]$, $d_{coarse,pred} = 1.56$

Move 50% coarse → $\mathbf{p}_2 \approx [1.58, 1.58, 0.35, 0, -0.14]$

Actual target at $t=2$: $\mathbf{t}_2 = [2.4, 1.70, 1.20, 1.10, 0.0]$
$\Delta_2 = [0.82, 0.12, 0.85, 1.10, 0.14]$
Whitened: $[0.07, 0.67, 0.85, 2.20, 1.57]$
$d_{coarse,2} = 0.67$ — **coarse intercept is working.** You are now within 0.67 in easy space.
$d_{fine,2} = 2.89$ — fine is worse, because $x_4$ and stiff components have grown.

**t=2 → t=3:**
Now $d_{coarse} < 1.0$, switch to medium lens (top 3).
Heading medium to predicted point: you now start caring about $x_3$ (0.85 in whitened).

You step, arrive at $\mathbf{p}_3 \approx [1.85, 1.85, 0.80, 0.20, -0.15]$

Target at $t=3$: $\mathbf{t}_3 = [2.6, 1.60, 1.50, 1.15, -0.20]$
$\Delta_3 = [0.75, -0.25, 0.70, 0.95, -0.05]$
Whitened: $[-0.025, 0.36, 0.70, 1.90, 1.57]$
$d_{coarse,3} = 0.36$ — **you have caught it in coarse space.**
$d_{medium,3} = 0.79$
$d_{fine,3} = 2.58$ — still far in fine space, entirely due to $x_4$ (1.90) and stiff $\mathbf{u}_5$ (1.57).

### What Moving Points Teach Us

1.  **Position is not enough. You need position + velocity in whitened space.** A target moving at $[0.20, -0.10, ...]$ looks slow in original space, but it's moving at $0.95$ per step in the stiff direction. That's faster than your max speed in that direction. You will *never* catch it in fine space if you try.

2.  **Intercept heading ≠ current heading.** Current heading at $t=0$ was $\Delta'_0 = [0.20, 1.97, 0.60, 2.00, 0.32]$. Intercept heading was $\Delta'_{pred,0} = [-0.09, 2.10, 1.47, 2.30, 3.05]$. The difference is almost entirely in the stiff direction and $x_3$. If you aim at where it is, you aim at the wrong place.

3.  **The lens defines what "catching" means.** In coarse space, you caught it at $t=3$ ( $d_{coarse}=0.36 < \epsilon$ threshold). In fine space, you never will ( $d_{fine}=2.58$). That's not failure — that's a choice. You decided that catching the easy subspace (topic, posture, general location) is enough, and you will let the stiff subspace (exact $x_4$, exact anti-diagonal) drift.

In pure spatial terms, this is a **pursuit on a manifold**: You are not trying to make $\mathbf{p}(t) = \mathbf{t}(t)$. You are trying to make the *projection* of $\mathbf{p}(t)$ onto the coarse subspace equal the projection of $\mathbf{t}(t)$.

4.  **Per-dimension tracking over time:** If you plot each whitened component over time, you see:
- $\mathbf{u}_1$ ( $x_5$): stays near 0 — you track it easily
- $\mathbf{u}_2$ (diagonal): decays 1.97 → 1.37 → 0.67 → 0.36 — you are catching up
- $\mathbf{u}_3$ ( $x_3$): grows 0.60 → 0.90 → 0.85 → 0.70 — target is pulling away in $x_3$, you are barely keeping up
- $\mathbf{u}_4$ ( $x_4$): stays ∼2.0 — you are *not* catching up, it's a constant offset
- $\mathbf{u}_5$ (stiff): grows 0.32 → 0.42 → 1.57 → 1.57 — you are losing ground, and you have chosen to ignore it

That per-dimension time series *is* your diagnostics. It tells you which aspects you can track, which you can intercept, and which you must abandon to a coarser lens.

---

This completes the time dimension: static points → drifting metric → moving points.

The next natural step is **both moving**: you and the target both move, and you have to predict *your own* future position too — that's pursuit-evasion in 5-D, where your heading at $t$ affects your reachable set at $t+1$.

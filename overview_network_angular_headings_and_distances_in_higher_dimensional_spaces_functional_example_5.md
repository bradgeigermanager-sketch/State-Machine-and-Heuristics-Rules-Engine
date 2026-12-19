Next — both moving, pursuit-evasion in 5-D.

This is the full problem. Before, the target moved but you were just a point that teleported along your heading. Now you have **inertia, a reachable set, and a future position that depends on your current heading**.

You can't just pick any heading. You can only pick headings that are reachable from where you are *and* how fast you're already going.

### The Rules for Both Moving

We keep the same fixed space, same $\Sigma_0$, same whitening.

**Target:** Same trajectory as before:

$$
\mathbf{t}(t) = [2.0 + 0.2t,\; 1.90 - 0.1t,\; 0.60 + 0.30t,\; 1.0 + 0.05t,\; 0.40 - 0.20t]
$$

$$
\mathbf{v}_t = [0.20,\; -0.10,\; 0.30,\; 0.05,\; -0.20]
$$

**You (pursuer):** Now you have velocity and acceleration limits.

In whitened space, your limits are clean:
- Max speed: $\|\mathbf{v}'_p\| \leq 1.0$ per step
- Max acceleration: $\|\mathbf{a}'_p\| \leq 0.6$ per step — you cannot instantly reverse direction
- Update: $\mathbf{p}'(t+1) = \mathbf{p}'(t) + \mathbf{v}'_p(t+1)$
- $\mathbf{v}'_p(t+1) = \mathbf{v}'_p(t) + \mathbf{a}'_p(t)$

In original space, those limits are warped by $\Sigma$, but in whitened space they're just spheres. That's why we work there.

**Start:**

$$
\mathbf{p}_0 = [0,0,0,0,0], \quad \mathbf{v}'_{p,0} = [0,0,0,0,0]
$$

**Goal:** Not to hit $\mathbf{t}(t)$ exactly. Goal is to get $d_{coarse} < 0.30$ — catch it in the coarse subspace — and stay there for 2 steps. The fine subspace ( $x_4$ and stiff direction) we have already decided to ignore for capture.

### Step 0 → 1: The Reachable Set

At $t=0$, you are at rest. What points can you reach at $t=1$?

Because $\|\mathbf{a}'\| \leq 0.6$, your next velocity $\|\mathbf{v}'_1\| \leq 0.6$, so your next position must lie inside a ball of radius 0.6 around $\mathbf{p}'_0$:

$$
\mathcal{R}_1 = \{ \mathbf{p}' : \|\mathbf{p}' - \mathbf{p}'_0\| \leq 0.6 \}
$$

Target at $t=1$ will be at $\mathbf{t}'_1$. Let's compute it in whitened space:

$\mathbf{t}_1 = [2.2, 1.80, 0.90, 1.05, 0.20]$
$\mathbf{t}'_1 \approx [0.10,\; 2.06,\; 0.90,\; 2.10,\; 0.63]$ (in $[\mathbf{u}_1..\mathbf{u}_5]$ order)

Distance from you to that: $d_{fine} \approx 3.10$. Way outside your reachable set. You cannot get there in one step.

So you don't aim at $\mathbf{t}'_1$. You aim at the point in $\mathcal{R}_1$ that gets you **closest to the future intercept**.

Predicted intercept time: $T \approx 3.0$ steps.
Predicted target at $t=3$: $\mathbf{t}'_3 \approx [-0.10,\; 2.12,\; 1.50,\; 2.30,\; 2.21]$

Coarse predicted target (top 2 only): $[-0.10,\; 2.12]$, $d_{coarse,pred} = 2.12$

Best reachable heading: Point in $\mathcal{R}_1$ along coarse direction to predicted target:

$$
\hat{\mathbf{h}}_{coarse} = [-0.10, 2.12]/2.12 = [-0.05, 1.00]
$$

You accelerate max: $\mathbf{a}'_0 = 0.6 \times [-0.05, 1.00, 0, 0, 0] = [-0.03, 0.60, 0, 0, 0]$

$$
\mathbf{v}'_1 = [-0.03, 0.60, 0, 0, 0]
$$

$$
\mathbf{p}'_1 = [-0.03, 0.60, 0, 0, 0]
$$

In original coordinates: $\mathbf{p}_1 \approx [-0.04,\; 0.60,\; 0,\; 0,\; -0.06]$ — wait, let's un-whiten properly: $0.60$ along $\mathbf{u}_2$ (diagonal) = $0.60 \times \sqrt{1.95} \times [0.71,0.71] = [0.59, 0.59]$, plus $-0.03$ along $\mathbf{u}_1$ ( $x_5$) = $-0.06$ in $x_5$.

So $\mathbf{p}_1 \approx [0.59,\; 0.59,\; 0,\; 0,\; -0.06]$

You are now moving at 0.6 speed along the diagonal. You have momentum.

### Step 1 → 2: Momentum Helps and Hurts

At $t=1$, your reachable set for $t=2$ is no longer a ball around $\mathbf{p}'_1$. It's a ball around $\mathbf{p}'_1 + \mathbf{v}'_1$ (where you'd go if you coast), with radius 0.6:

Center of reachable set: $\mathbf{p}'_1 + \mathbf{v}'_1 = [-0.06, 1.20, 0, 0, 0]$

$$
\mathcal{R}_2 = \{ \mathbf{p}' : \|\mathbf{p}' - [-0.06, 1.20, 0,0,0]\| \leq 0.6 \}
$$

Target at $t=2$: $\mathbf{t}'_2 \approx [0.0,\; 2.09,\; 1.20,\; 2.20,\; 1.58]$
Predicted target at $t=4$ (now $T \approx 3$ still): $\mathbf{t}'_4 \approx [-0.20,\; 2.14,\; 1.80,\; 2.40,\; 3.16]$

Coarse predicted: $[-0.20, 2.14]$, distance from your coast center:

$$
\Delta_{coast} = [-0.20 - (-0.06),\; 2.14 - 1.20] = [-0.14,\; 0.94]
$$

$d = 0.95$

You need to accelerate toward that. Desired velocity change:
$\mathbf{a}'_{desired} = \Delta_{coast} / 1.0 = [-0.14, 0.94]$ — magnitude 0.95 > 0.6 limit.

So you can't fully correct. You accelerate max in that direction:

$$
\mathbf{a}'_1 = 0.6 \times [-0.14, 0.94]/0.95 = [-0.09, 0.59, 0, 0, 0]
$$

$\mathbf{v}'_2 = \mathbf{v}'_1 + \mathbf{a}'_1 = [-0.12,\; 1.19,\; 0,\; 0,\; 0]$ — wait, magnitude is now $1.20 > 1.0$ max speed. Clip it:

$$
\mathbf{v}'_2 = 1.0 \times [-0.12, 1.19]/1.20 = [-0.10, 0.99, 0, 0, 0]
$$

$$
\mathbf{p}'_2 = \mathbf{p}'_1 + \mathbf{v}'_2 = [-0.13,\; 1.59,\; 0,\; 0,\; 0]
$$

In original: $\mathbf{p}_2 \approx [1.57,\; 1.57,\; 0,\; 0,\; -0.26]$

Actual target at $t=2$: $\mathbf{t}_2 = [2.4, 1.70, 1.20, 1.10, 0.0]$
Actual $\Delta'_2$ (full): $[0.13,\; 0.50,\; 1.20,\; 2.20,\; 1.58]$
$d_{coarse,2} = \sqrt{0.13^2 + 0.50^2} = 0.52$

You're closing in coarse space (was 1.98 at start, now 0.52), but you have a problem: your velocity is $1.0$ along the diagonal, and the target's coarse velocity is tiny. You are going to **overshoot**.

### Step 2 → 3: The Overshoot and the Turn

This is where pursuit-evasion gets real. In the previous example (no inertia), you could just stop. Now you can't.

At $t=2$, coast center for $t=3$:

$$
\mathbf{p}'_2 + \mathbf{v}'_2 = [-0.23,\; 2.58,\; 0,\; 0,\; 0]
$$

Target at $t=3$: $\mathbf{t}'_3 = [-0.10,\; 2.12,\; 1.50,\; 2.30,\; 2.21]$

Coarse target: $[-0.10, 2.12]$
Coast center coarse: $[-0.23, 2.58]$

You are **past** the target in $\mathbf{u}_2$ by $0.46$ units. If you coast, you will fly by.

To stay, you need to decelerate hard:
Desired change: $\Delta_{coast} = [-0.10 - (-0.23),\; 2.12 - 2.58] = [0.13,\; -0.46]$
$\mathbf{a}'_{desired} = [0.13, -0.46]$, magnitude 0.48 < 0.6, so you *can* do it.

$\mathbf{a}'_2 = [0.13, -0.46, 0.10, 0, 0]$ — I added a small $+0.10$ in $\mathbf{u}_3$ ( $x_3$) because you have spare acceleration budget and $x_3$ error is growing (1.20). This is the medium lens starting to come in.

$$
\mathbf{v}'_3 = [-0.10+0.13,\; 0.99-0.46,\; 0+0.10] = [0.03,\; 0.53,\; 0.10,\; 0,\; 0]
$$

$$
\mathbf{p}'_3 = [-0.10,\; 2.12,\; 0.10,\; 0,\; 0]
$$

In original: $\mathbf{p}_3 \approx [2.07,\; 2.07,\; 0.10,\; 0,\; -0.20]$

Target at $t=3$: $\mathbf{t}_3 = [2.6, 1.60, 1.50, 1.15, -0.20]$
$\Delta'_3 = [0.0,\; 0.0,\; 1.40,\; 2.30,\; 2.21]$

**Coarse distance: $d_{coarse,3} = \sqrt{0^2 + 0^2} = 0.0$**

You have *exactly* intercepted in coarse space at $t=3$. Your $x_5$ and diagonal components match the target's coarse projection perfectly.

But look at the rest:
$d_{medium,3} = \sqrt{0 + 1.40^2} = 1.40$
$d_{fine,3} = \sqrt{0 + 1.40^2 + 2.30^2 + 2.21^2} = 3.42$

You caught it in 2-D coarse subspace, but you are still 3.42 away in full 5-D.

And your velocity is $\mathbf{v}'_3 = [0.03, 0.53, 0.10, 0, 0]$. The target's coarse velocity is $\mathbf{v}'_{t,coarse} = [-0.10, 0.07]$. You are moving 0.53 in $\mathbf{u}_2$ while target moves 0.07. You will overshoot again on the next step if you don't keep decelerating.

### Step 3 → 4: Holding the Intercept (Station-keeping)

This is the difference between *intercept* and *tracking*.

To stay with the target in coarse space, you need to match its velocity, not just its position.

Desired velocity at $t=4$: $\mathbf{v}'_{desired} = \mathbf{v}'_{t,coarse} = [-0.10, 0.07]$ in coarse, plus maybe $0.30$ in $\mathbf{u}_3$ to start chasing $x_3$.

Current velocity: $[0.03, 0.53, 0.10]$

Required acceleration:

$$
\mathbf{a}'_3 = \mathbf{v}'_{desired} - \mathbf{v}'_3 = [-0.13,\; -0.46,\; 0.20]
$$

Magnitude = $\sqrt{0.017 + 0.212 + 0.04} = 0.52 < 0.6$, feasible.

$$
\mathbf{v}'_4 = [-0.10,\; 0.07,\; 0.30,\; 0,\; 0]
$$

$$
\mathbf{p}'_4 = [-0.20,\; 2.19,\; 0.40,\; 0,\; 0]
$$

Target at $t=4$: $\mathbf{t}'_4 = [-0.20,\; 2.14,\; 1.80,\; 2.40,\; 3.16]$

New $\Delta'_4$ coarse: $[-0.20 - (-0.20),\; 2.14 - 2.19] = [0.0,\; -0.05]$
$d_{coarse,4} = 0.05 < 0.30$

**You have now held coarse intercept for 2 steps (t=3 and t=4). Capture achieved.**

But $d_{fine,4} = \sqrt{0.05^2 + 1.40^2 + 2.40^2 + 3.16^2} \approx 4.22$ — it's getting worse in fine space because the target keeps drifting in the stiff direction at 0.95 per step, and you have zero acceleration budget left to chase it after matching velocity in coarse space.

### What Both-Moving Adds

1.  **Reachable set, not just heading.** At each step, you couldn't pick any heading. You could only pick a point inside a ball of radius 0.6 around your coast point. Your heading was constrained by your previous velocity. In 5-D, that reachable set is a 5-D ball, but after whitening it's still a ball. In original coordinates, it's an ellipsoid stretched along the easy axes.

2.  **Overshoot is inevitable in n-D pursuit.** Because you had to build up speed to catch the target in coarse space, you arrived with too much velocity. You had to spend Step 3 just braking. In the no-inertia example, $d_{coarse}$ went 1.98 → 1.38 → 0.67 → 0.36 monotonically. With inertia, it went 1.98 → ∼1.50 → 0.52 → 0.0 → 0.05, but with a velocity spike in the middle.

3.  **Per-dimension velocity matching.** Position intercept is not enough. To *stay* with a moving point in 5-D, you need $\mathbf{v}'_p \approx \mathbf{v}'_t$ in the active lens. At $t=3$, positions matched but velocities didn't (0.53 vs 0.07). You had to fix that at $t=4$.

4.  **The fine space is a losing game.** The target's velocity in $\mathbf{u}_5$ (stiff) is $0.95$ per step. Your max speed is $1.0$ total across all dimensions. If you tried to chase fine space, you'd have to spend 95% of your speed budget on that one stiff direction, and you'd lose coarse tracking entirely. The optimal strategy is exactly what the lens did: **abandon fine, win coarse.**

This is pursuit-evasion in n-D in one sentence: **You don't chase the point. You chase its projection onto the subspace you can actually reach, given your velocity, acceleration, and the geometry of the space, and you accept that the orthogonal complement will drift away.**

---

We've now walked through: static → metric drift → target moves → both move with inertia.

The complete system is: whitened space + adaptive $\Sigma$ + multi-resolution lens + intercept prediction + reachable-set constrained control.

This is the A case, but now in pure 5-D spatial terms. No sensors, no tasks. Just geometry that moves under you.

This is the hardest version, because your map itself is changing while you're walking.

### The Setup: Same Points, Drifting Space

Same start and target as before:

$$
\mathbf{p}_0 = [0,0,0,0,0]
$$

$$
\mathbf{t} = [2.0,\; 1.90,\; 0.60,\; 1.0,\; 0.40]
$$

$$
\Delta_0 = [2.0,\; 1.90,\; 0.60,\; 1.0,\; 0.40]
$$

But now $\Sigma$ is not fixed. At time $t=0$, we have $\Sigma_0$ from the last example:

$$
\Sigma_0: \lambda = [4.00, 1.95, 1.00, 0.25, 0.05]
$$

$$
\mathbf{u}_1 = x_5, \quad \mathbf{u}_2 = x_1+x_2 \text{ diagonal}, \quad \mathbf{u}_5 = x_1-x_2 \text{ anti-diagonal}
$$

At $t=1$, after you take your first step, the space **rotates**. The easy direction is no longer $x_1+x_2$. It's now $x_1+x_3$.

At $t=2$, the space **squashes** further. The $x_4$ axis, which was already stiff at $\lambda=0.25$, becomes almost rigid at $\lambda=0.04$.

If you keep using $\Sigma_0$, your headings will point in directions that no longer exist.

### Why Drift Happens in Pure Space

In pure spatial terms, drift means the metric tensor $g_{ij}$ changes with position or time. This is exactly what happens in general relativity — space is curved, so the notion of "straight" and "distance" changes as you move.

In our 5-D example, think of it as walking through a region where the space is being stretched like rubber. The coordinate axes $x_1...x_5$ stay the same labels, but the *meaning* of "1 unit" in each direction changes.

You can't just precompute $\Sigma$ once. You have to **estimate it locally, from your recent trajectory**.

### Step 0: Initial Estimate (t=0)

We already computed:
$\Delta'_0 = [0.20,\; 1.97,\; 0.60,\; 2.00,\; 0.32]$ in basis $[\mathbf{u}_1, \mathbf{u}_2, \mathbf{u}_3, \mathbf{u}_4, \mathbf{u}_5]$ of $\Sigma_0$

$d_{coarse,0} = 1.98$

You take Step 1 as before, moving mostly along $\mathbf{u}_2$ (diagonal):

$$
\mathbf{p}_1 \approx [0.98,\; 0.98,\; 0,\; 0,\; 0.20]
$$

### Step 1: Space Rotates (t=1)

You arrive at $\mathbf{p}_1$ and you re-estimate $\Sigma$ from your last ∼20 positions. You discover the new $\Sigma_1$ has:

$$
\Sigma_1: \lambda = [4.00,\; 1.95,\; 1.00,\; 0.25,\; 0.05]
$$

Same eigenvalues! But eigenvectors rotated:

- $\mathbf{v}_1 = [0,0,0,0,1]$ — $x_5$ still easy
- $\mathbf{v}_2 = [0.71, 0, 0.71, 0, 0]$ — **now $x_1 + x_3$ diagonal**, not $x_1 + x_2$
- $\mathbf{v}_3 = [0,1,0,0,0]$ — pure $x_2$
- $\mathbf{v}_4 = [0,0,0,1,0]$ — pure $x_4$
- $\mathbf{v}_5 = [0.71, 0, -0.71, 0, 0]$ — **now $x_1 - x_3$ anti-diagonal**, stiff

This is the critical moment. Your remaining displacement in *original* coordinates is:

$$
\Delta_1 = \mathbf{t} - \mathbf{p}_1 = [1.02,\; 0.92,\; 0.60,\; 1.0,\; 0.20]
$$

If you **incorrectly** keep using old basis $U_0$, you compute:

$$
\Delta'_{old} = [0.10,\; 0.98,\; 0.60,\; 2.00,\; 0.32]
$$

$d_{fine,old} = 2.29$

You think you're still mostly off in $\mathbf{u}_2$ (old diagonal) and $\mathbf{u}_4$ ( $x_4$).

If you **correctly** re-whiten with new basis $V_1$:

Project $\Delta_1$ onto $V_1$:
- onto $\mathbf{v}_1$: $0.20$
- onto $\mathbf{v}_2$: $(1.02 + 0.60)/\sqrt{2} = 1.15$
- onto $\mathbf{v}_3$: $0.92$
- onto $\mathbf{v}_4$: $1.0$
- onto $\mathbf{v}_5$: $(1.02 - 0.60)/\sqrt{2} = 0.30$

Divide by $\sqrt{\lambda}$:

$$
\Delta'_{new} = [0.10,\; 0.82,\; 0.92,\; 2.00,\; 1.34]
$$

$d_{fine,new} = \sqrt{0.01 + 0.67 + 0.85 + 4.0 + 1.80} = \sqrt{7.33} \approx 2.71$

**Distance jumped from 2.29 to 2.71, even though you moved closer in Euclidean terms.**

Why? Because the stiff direction moved. Previously, your $x_1 - x_2$ difference was tiny (0.10). Now the stiff direction is $x_1 - x_3$, and your difference there is $1.02 - 0.60 = 0.42$, which in whitened space is $1.34$ — huge. You are now misaligned with the new geometry.

**Per-dimension diagnosis flips:**
- Old lens: "Main problem is $x_4$ (2.00), then old diagonal (0.98)"
- New lens: "Main problem is still $x_4$ (2.00), but second problem is now the new stiff direction $x_1 - x_3$ (1.34), and $x_2$ alone is now a separate problem (0.92)"

Your coarse heading must change. Old coarse heading was $[0.10, 0.98]$ in old basis. New coarse heading in new basis is:

$$
\hat{\mathbf{h}}_{coarse,new} = [0.10, 0.82]/0.83 = [0.12, 0.99]
$$

But that $0.99$ now means "move along $x_1 + x_3$ diagonal", not "move along $x_1 + x_2$ diagonal". In original coordinates, your next step is now $\approx [0.55, 0, 0.55, 0, 0.05]$ instead of $[0.68, 0.68, 0, 0, 0]$.

You turned, not because the target moved, but because *space* turned.

### Step 2: Space Squashes (t=2)

You take that step. New position:

$$
\mathbf{p}_2 \approx [1.53,\; 0.98,\; 0.55,\; 0,\; 0.25]
$$

Remaining: $\Delta_2 = [0.47,\; 0.92,\; 0.05,\; 1.0,\; 0.15]$

Now you re-estimate $\Sigma$ again. Eigenvectors stay as $V_1$, but eigenvalues change:

$$
\Sigma_2: \lambda = [4.0,\; 1.95,\; 1.0,\; 0.04,\; 0.05]
$$

$\lambda_4$ for $x_4$ dropped from $0.25$ to $0.04$. $\sqrt{\lambda_4}$ went from $0.5$ to $0.2$.

Re-whiten $\Delta_2$:
- $\mathbf{v}_1$: $0.15 / 2.0 = 0.075$
- $\mathbf{v}_2$: $(0.47+0.05)/\sqrt{2} / 1.40 = 0.26$
- $\mathbf{v}_3$: $0.92 / 1.0 = 0.92$
- $\mathbf{v}_4$: $1.0 / 0.2 = 5.00$  ← **exploded**
- $\mathbf{v}_5$: $(0.47-0.05)/\sqrt{2} / 0.22 = 1.34$

$$
d_{fine} = \sqrt{0.006 + 0.07 + 0.85 + 25.0 + 1.80} = \sqrt{27.73} \approx 5.27
$$

Distance **more than doubled** from 2.71 to 5.27, even though Euclidean distance shrank from $\sqrt{1.02^2+0.92^2+...} \approx 1.66$ to $\sqrt{0.47^2+0.92^2+...} \approx 1.43$.

This is the key lesson of drifting space: **Euclidean closeness is meaningless if the metric is changing.** You are geometrically *farther* because the $x_4$ direction became almost rigid. A 1.0 gap in $x_4$ is now a 5-sigma gap.

Your lens must adapt its resolution. Previously, $\epsilon' = 0.15$ was fine. Now, for $\mathbf{v}_4$, the effective resolution in original coordinates is $\epsilon_{x4} = \epsilon' \times \sqrt{\lambda_4} = 0.15 \times 0.2 = 0.03$. You need 5x more precision in $x_4$ to make a meaningful step. If your sensor / actuator can only resolve $0.10$ in $x_4$, you are now **below resolution**. You literally cannot resolve the remaining $x_4$ error.

The correct action is not to keep stepping. It's to **stop and declare $x_4$ unresolvable** at this lens level, or to switch to a coarser lens that ignores $x_4$ entirely.

### The Adaptive Update Rule (Pure Spatial Form)

This is how you implement it without ever leaving pure geometry:

You maintain a running estimate of $\Sigma$:

$$
\Sigma_{t+1} = (1-\alpha)\Sigma_t + \alpha (\mathbf{p}_t - \bar{\mathbf{p}})(\mathbf{p}_t - \bar{\mathbf{p}})^T
$$

$\alpha$ is small, say 0.02. You only update when you have actually moved — if $\|\mathbf{p}_t - \mathbf{p}_{t-1}\| < \epsilon$, you learn nothing.

Every $N=20$ steps, or when $\|\Sigma_{t+1} - \Sigma_t\| > \text{threshold}$, you recompute $U, \Lambda$.

Then your loop becomes:

1.  **Re-whiten** current $\Delta$ with current $U, \Lambda$
2.  **Re-evaluate lenses:** $d_{coarse}, d_{medium}, d_{fine}$ with new metric
3.  **Check resolvability:** For each active eigenvector $k$, is $|\Delta'_k| > \epsilon'$ AND is $\sqrt{\lambda_k} > \text{actuator resolution}$? If not, drop that dimension from active set.
4.  **Step** in the active set only

If $\Sigma$ drifts, steps 1-3 automatically rotate your heading and drop dimensions you can no longer resolve.

### What This Expansion Proves

1.  **Heading is not a property of two points. It's a property of two points *plus* the metric at that moment.** Same $\mathbf{p}$ and $\mathbf{t}$, different $\Sigma$, different heading, different distance.

2.  **Distance can increase while you move closer in coordinates.** Because the space squashed, you got farther in true geometry.

3.  **The lens is your safety valve.** When $\lambda_4$ collapsed to 0.04, the fine lens told you "this dimension is now unresolvable." The coarse lens, which ignores $\mathbf{v}_4$, would still say $d_{coarse} = \sqrt{0.075^2 + 0.26^2} \approx 0.27$ — "you're basically there in coarse space." Both are true at different resolutions. You have to choose which truth to act on.

This is the full picture: **A point is not just coordinates. A heading is not just a vector. Distance is not just a number. All three only make sense relative to a local, evolving metric, and you need a multi-resolution lens to navigate when that metric itself is drifting.**

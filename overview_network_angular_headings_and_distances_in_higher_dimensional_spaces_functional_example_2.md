Let's strip out all the sensor / robot semantics and do it **purely as geometry**.

No force, no temperature, no joints. Just two points in a 5-D spatial space, with axes $x_1, x_2, x_3, x_4, x_5$.

The correlation now isn't "physics" — it's just the shape of the region we're allowed to move in. Think of it as a 5-D space that is stretched in some directions and squashed in others.

### Setup: Two points in 5-D

**Current point:**

$$
\mathbf{p} = [0.0,\; 0.0,\; 0.0,\; 0.0,\; 0.0]
$$

**Target point:**

$$
\mathbf{t} = [2.0,\; 1.90,\; 0.60,\; 1.0,\; 0.40]
$$

**Raw displacement:**

$$
\Delta = \mathbf{t} - \mathbf{p} = [2.0,\; 1.90,\; 0.60,\; 1.0,\; 0.40]
$$

**Naive Euclidean distance:**

$$
d_{naive} = \sqrt{2^2 + 1.9^2 + 0.6^2 + 1^2 + 0.4^2} = \sqrt{9.13} \approx 3.02
$$

**Naive heading (unit vector):**

$$
\hat{\mathbf{h}}_{naive} = \Delta / 3.02 = [0.66,\; 0.63,\; 0.20,\; 0.33,\; 0.13]
$$

If space were isotropic, you'd just walk straight along that heading. But it's not.

### Step 0: The geometry of this 5-D space

We define the metric by a covariance $\Sigma$ that describes how stretched the space is. This is just the shape of the allowable region — like an ellipsoid in 5-D.

$$
\Sigma = \begin{bmatrix} 1.0 & 0.95 & 0 & 0 & 0 \\ 0.95 & 1.0 & 0 & 0 & 0 \\ 0 & 0 & 1.0 & 0 & 0 \\ 0 & 0 & 0 & 0.25 & 0 \\ 0 & 0 & 0 & 0 & 4.0 \end{bmatrix}
$$

Interpretation purely geometrically:
- $x_1$ and $x_2$ are strongly coupled — the space is stretched along the diagonal $x_1 = x_2$ and squashed along $x_1 = -x_2$
- $x_3$ is normal, variance 1.0
- $x_4$ is squashed, variance 0.25 — small moves in $x_4$ are "expensive"
- $x_5$ is stretched, variance 4.0 — large moves in $x_5$ are "cheap"

Eigendecomposition (sorted largest to smallest):

- $\lambda_1 = 4.00$, $\mathbf{u}_1 = [0,0,0,0,1]$ — pure $x_5$ axis, easy direction
- $\lambda_2 = 1.95$, $\mathbf{u}_2 = [0.71, 0.71, 0, 0, 0]$ — diagonal $x_1 + x_2$, easy direction
- $\lambda_3 = 1.00$, $\mathbf{u}_3 = [0,0,1,0,0]$ — pure $x_3$ axis
- $\lambda_4 = 0.25$, $\mathbf{u}_4 = [0,0,0,1,0]$ — pure $x_4$ axis, stiff
- $\lambda_5 = 0.05$, $\mathbf{u}_5 = [0.71, -0.71, 0, 0, 0]$ — anti-diagonal $x_1 - x_2$, very stiff

Total variance = 7.25. Top 2 explain $(4.0+1.95)/7.25 = 82\%$.

**Whitening:** Transform $\Delta$ into the $\mathbf{u}$ basis and divide by $\sqrt{\lambda}$:

Project $\Delta$ onto $U$:
- onto $\mathbf{u}_1$: $0.40$
- onto $\mathbf{u}_2$: $(2.0+1.90)/\sqrt{2} = 2.76$
- onto $\mathbf{u}_3$: $0.60$
- onto $\mathbf{u}_4$: $1.0$
- onto $\mathbf{u}_5$: $(2.0-1.90)/\sqrt{2} = 0.07$

Divide by $\sqrt{\lambda}$:

$$
\Delta' = \left[ \frac{0.40}{2.0},\; \frac{2.76}{1.40},\; \frac{0.60}{1.0},\; \frac{1.0}{0.5},\; \frac{0.07}{0.22} \right]
$$

$$
\Delta' \approx [0.20,\; 1.97,\; 0.60,\; 2.00,\; 0.32]
$$

In order $[\mathbf{u}_1, \mathbf{u}_2, \mathbf{u}_3, \mathbf{u}_4, \mathbf{u}_5]$.

Notice what changed: Original $\Delta$ looked biggest in $x_1, x_2$. In whitened space, the biggest components are now $\mathbf{u}_4$ (the $x_4$ direction, $2.00$) and $\mathbf{u}_2$ (diagonal, $1.97$). $x_5$ shrank from $0.40$ to $0.20$ because that axis is stretched — it's cheap, so it counts less.

### Step 1: Lenses — Coarse, Medium, Fine

**Coarse lens — top 2 ( $\mathbf{u}_1, \mathbf{u}_2$):**

$$
\Delta'_{coarse} = [0.20,\; 1.97,\; 0,\; 0,\; 0]
$$

$$
d_{coarse} = \sqrt{0.20^2 + 1.97^2} = \sqrt{3.92} \approx 1.98
$$

Profile: 99% from $\mathbf{u}_2$ (diagonal). 
**Diagnosis:** "In coarse space, you're almost entirely off along the $x_1 + x_2$ diagonal. $x_5$ is almost irrelevant."

**Medium lens — top 3 (+ $\mathbf{u}_3$):**

$$
d_{medium} = \sqrt{3.92 + 0.60^2} = \sqrt{4.28} \approx 2.07
$$

**Fine lens — all 5:**

$$
d_{fine} = \sqrt{4.28 + 2.00^2 + 0.32^2} = \sqrt{8.38} \approx 2.90
$$

Mahalanobis distance = 2.90, close to naive 3.02, but the *heading* is totally different.

Naive heading said: $[0.66, 0.63, 0.20, 0.33, 0.13]$
Fine heading in whitened space: $\Delta' / 2.90 = [0.07, 0.68, 0.21, 0.69, 0.11]$

That $0.69$ for $\mathbf{u}_4$ vs $0.07$ for $\mathbf{u}_1$ tells you: moving 1.0 in $x_4$ is a much bigger deal geometrically than moving 0.40 in $x_5$, even though naive math treated $x_5$ as smaller.

### Step 2: Three steps with zooming

Set resolution in whitened space: $\epsilon' = 0.15$. Anything smaller, ignore.

**Step 1 — Coarse, far away**
$d_{coarse} = 1.98 > 1.0$, use coarse only.

$$
\hat{\mathbf{h}}_{coarse} = [0.20, 1.97]/1.98 = [0.10, 0.995]
$$

Move 50%:

$$
\text{step}' = [0.10, 0.99, 0, 0, 0]
$$

Remaining:

$$
\Delta'_{after1} = [0.10,\; 0.98,\; 0.60,\; 2.00,\; 0.32]
$$

Convert that step back to original coordinates: $0.99$ along $\mathbf{u}_2$ means $\Delta_{real} = 0.99 \times \sqrt{1.95} \times [0.71, 0.71, 0, 0, 0] \approx [0.98, 0.98, 0, 0, 0]$, plus a tiny $x_5$ move of $0.10 \times 2.0 = 0.20$.

New position: $\mathbf{p}_1 \approx [0.98, 0.98, 0, 0, 0.20]$ — you moved diagonally, not axis-aligned.

**Step 2 — Medium**
Now $d_{coarse} = \sqrt{0.10^2 + 0.98^2} = 0.99$. Switch to medium (top 3).

$$
\hat{\mathbf{h}}_{medium} = [0.10, 0.98, 0.60] / 1.15 = [0.09, 0.85, 0.52]
$$

Move 30%:

$$
\text{step}' = [0.03, 0.29, 0.18]
$$

Remaining:

$$
\Delta'_{after2} = [0.07,\; 0.69,\; 0.42,\; 2.00,\; 0.32]
$$

Now the largest remaining component is $\mathbf{u}_4$ at $2.00$ — the stiff $x_4$ direction. We have ignored it until now, on purpose. It was not the coarse problem.

**Step 3 — Fine**
Now $d_{coarse} = 0.69 < 1.0$. Switch to fine.

Full heading:

$$
\hat{\mathbf{h}}_{fine} = [0.07, 0.69, 0.42, 2.00, 0.32] / 2.19 = [0.03, 0.32, 0.19, 0.91, 0.15]
$$

Profile: **83% from $\mathbf{u}_4$** — the $x_4$ axis.

Diagnosis flips completely: "You are now in the right neighborhood in $x_1, x_2, x_3, x_5$. Your remaining error is almost entirely in $x_4$."

Check resolution: $\mathbf{u}_5$ component is $0.32 > 0.15$, so it's still resolvable. If it were $0.08$, we'd zero it — that would mean trying to adjust $x_1$ without $x_2$ by less than the space can resolve.

Move 15% (small step, fine lens):

$$
\text{step}' = [0.01, 0.10, 0.06, 0.30, 0.05]
$$

Remaining $d_{fine} \approx 1.86$. You're now creeping in $x_4$ because that direction is stiff — each unit of $x_4$ move costs a lot in whitened distance.

### What the pure spatial example shows

1.  **Straight line in naive space is not straight in true space.** Naive heading pointed $[0.66, 0.63, 0.20, 0.33, 0.13]$. The first real move was almost pure diagonal $[0.98, 0.98, 0, 0, 0.20]$. You didn't move in $x_4$ at all initially, even though $x_4$ needed a 1.0 move, because $x_4$ is a fine-lens problem.

2.  **Per-dimension vs. collected:** At Step 1, collected $d_{coarse}=1.98$ said "far". Per-dimension said "99% diagonal". At Step 3, collected $d_{fine}=2.19$ said "still far", but per-dimension said "83% is just $x_4$". Same distance scale, totally different action.

3.  **Resolution matters even in pure space:** The $\mathbf{u}_5$ direction has $\lambda=0.05$. A difference of $0.07$ in original $x_1 - x_2$ becomes $0.32$ in whitened space — amplified because the space is squashed there. Tiny original differences become large geometric differences if they're in a stiff direction.

This is the core of C for pure spatial coordinates: **Distance is not just $\sqrt{\sum \Delta_i^2}$. It's $\sqrt{\sum \Delta_i'^2}$ after you account for the shape of the space, and heading is not one vector but a sequence of vectors that zoom from the large, easy axes to the small, stiff axes.**

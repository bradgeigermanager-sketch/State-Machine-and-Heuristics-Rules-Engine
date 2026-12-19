Higher dimensional manifolds as related to branes are where the naive n-D model breaks, because it assumes something that is almost never true:

**It assumes dimensions are independent.**

They aren't. In real systems, moving in dimension 1 *always* drags dimension 2, 3, and 7 along with it.

If you ignore that, your headings point in directions you literally cannot move in, and your distances are double-counting the same underlying change.

### 1. What correlation really means geometrically

Take a 2-D example first, because you can picture it.

You have a robot arm. Dimension 1 = shoulder angle, Dimension 2 = elbow angle. You command "move shoulder +1°".

In your coordinate system, you *think* you moved:

$$
\Delta = (1, 0)
$$

But in reality, because of the linkage, the end effector moved and the elbow encoder also shifted:

$$
\Delta_{actual} = (1, 0.7)
$$

The dimensions are coupled.

If you have 100 data points of this system moving around, and you plot them, they won't fill a square. They'll fill a **long, skinny ellipse** tilted at an angle.

That ellipse is the geometry of correlation.

- The long axis = the direction where the system *actually* likes to move (shoulder + elbow together)
- The short axis = the direction that's hard / rare (shoulder without elbow)

Plain Euclidean distance treats that ellipse as a circle. It thinks moving along the short axis is just as easy as moving along the long axis. It's wrong.

### 2. The covariance matrix: the map of coupling

To capture this, you need more than per-dimension scales $s_k$. You need the full coupling map:

$$
\Sigma = \text{Covariance Matrix, } n \times n
$$

$$
\Sigma_{ij} = \text{How much dimension } i \text{ moves when dimension } j \text{ moves}
$$

- Diagonal $\Sigma_{ii}$ = variance of dimension $i$ alone (its scale squared)
- Off-diagonal $\Sigma_{ij}$ = correlation. If it's 0, they're independent. If it's high positive, they move together. If high negative, they move opposite.

Now your distance is no longer:

$$
d^2 = \Delta^T \Delta
$$

It's the **Mahalanobis distance**:

$$
d^2 = \Delta^T \Sigma^{-1} \Delta
$$

What does $\Sigma^{-1}$ do? It *un-warps* the space.

It says: "If two dimensions always move together, don't count that movement twice. Count it once."

And it says: "If a direction is very rare (short axis of the ellipse), penalize movement in that direction heavily, because it's expensive / unusual."

### 3. Headings under correlation: You can't steer directly

This is the killer for C.

In independent space, if your target is at $\Delta = (0, 1)$ (only dimension 2 needs to change), you just steer in dimension 2.

In correlated space, you *can't*. There is no physical move that is pure $(0, 1)$. Any attempt to move dimension 2 will drag dimension 1.

So your heading vector $\hat{\mathbf{h}} = \Delta / \|\Delta\|$ is a **fantasy heading**. It points to a place you can't reach by moving in that direction.

What you actually need is a **feasible heading** — a direction that lies inside the ellipse of possible movements.

Mathematically, you need to solve: What *actual* move $\mathbf{m}$ gets me closest to $\Delta$, given the correlation?

That's:

$$
\mathbf{m}^* = \text{argmin}_{\mathbf{m}} \|\mathbf{m} - \Delta\|_{\Sigma^{-1}}
$$

In practice, you do this by **whitening / decorrelating** the space.

### 4. Whitening: Rotate to a space where dimensions ARE independent

This is the core technique. We find a transformation $W$ such that in the new coordinates, $\Sigma$ becomes the identity matrix.

Steps:

**1. Eigendecomposition of $\Sigma$:**

$$
\Sigma = U \Lambda U^T
$$

- $U$ = eigenvectors. These are the *true* independent axes of your system. The "natural" dimensions.
- $\Lambda$ = eigenvalues. These are the variances along those natural axes. Big eigenvalue = easy direction, small eigenvalue = stiff direction.

**2. Transform your point:**

$$
\mathbf{p}' = \Lambda^{-1/2} U^T \mathbf{p}
$$

Now in $\mathbf{p}'$ space:
- Dimensions are uncorrelated
- Each dimension has variance = 1
- Euclidean distance *works again*

This is PCA whitening.

**3. Compute heading in whitened space:**

$$
\Delta' = \mathbf{t}' - \mathbf{p}'
$$

$$
\hat{\mathbf{h}}' = \Delta' / \|\Delta'\|
$$

This heading is real. You can move along it.

**4. Transform back to real space to act:**

$$
\mathbf{m} = U \Lambda^{1/2} \hat{\mathbf{h}}'
$$

That $\mathbf{m}$ will look weird in original coordinates — it will be a *combination* of dimensions — but that's the point. To move "purely" in whitened dimension 1, you might need to move +0.8 in original dimension 1 AND +0.6 in original dimension 2.

That's how a robot actually moves.

### 5. Resolution under correlation: It's also coupled

Remember resolution $\epsilon_k$ from before? Under correlation, resolution is no longer per-axis.

You might have excellent resolution in dimension 1 alone ( $\epsilon_1 = 0.001$), but if dimension 1 and 2 are 99% correlated, you *cannot* resolve a difference of $(0.001, 0)$ from $(0, 0.001)$. The system can't tell them apart.

The *effective* resolution becomes an ellipsoid, not a box.

In whitened space, resolution becomes clean again: $\epsilon'_k = 1$ in all directions (by definition, after whitening). But when you map back, a tiny step in a stiff direction (small eigenvalue) corresponds to a huge, noisy step in original coordinates.

**Practical rule:** If an eigenvalue $\lambda_k$ is tiny, that natural direction is essentially unresolvable / uncontrollable. You should drop it. That's why PCA truncation works — you're discarding the directions you can't reliably measure or move in.

### 6. A concrete example: 3 correlated sensors

Say you have 3 temperature sensors on the same metal plate.
- Sensor 1, 2, 3 all read ∼20°C
- They are 95% correlated because they're measuring the same plate

Target: Sensor 1 = 25°C, Sensor 2 = 20°C, Sensor 3 = 20°C.

Naive heading: $\Delta = (5, 0, 0)$ — "just heat sensor 1."

Real system: You can't heat sensor 1 without heating the whole plate. The feasible heading is closer to $(5, 4.7, 4.8)$.

If you try to follow the naive heading, your controller will fight itself forever, heating and cooling, chasing an impossible point.

If you use $\Sigma$, the Mahalanobis distance will tell you that $(5, 0, 0)$ is actually *incredibly far* — because it's an extremely unlikely / impossible state — while $(5, 4.7, 4.8)$ is close.

Distance now measures **plausibility**, not just geometry.

### 7. The Full C + B Loop

Update our earlier loop:

**Offline (learn the coupling):**
Collect many points from your system. Compute $\Sigma$. Compute $U, \Lambda$. Decide which eigenvectors to keep (usually where $\lambda_k$ > noise floor).

**Online (steer):**
1.  **Focus:** Choose weights, but now apply them *after* whitening, or incorporate into $\Sigma$.
2.  **Whiten:** $\mathbf{p}' = W \mathbf{p}$, $\mathbf{t}' = W \mathbf{t}$
3.  **Resolve:** In whitened space, check $|\Delta'_k| < \epsilon'_k$
4.  **Heading:** $\hat{\mathbf{h}}' = \Delta' / \|\Delta'\|$ — this is now a true, feasible heading
5.  **Move:** Step in whitened space, then un-whiten to get real motor commands: $\Delta_{real} = W^{-1} \hat{\mathbf{h}}' * \text{step}$

You now have:
- **Per-dimension aspects:** Original coordinates, for human interpretation
- **Natural aspects:** Eigenvectors $U$, for actual control
- **Collected distance:** Mahalanobis distance, which respects coupling

---

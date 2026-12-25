Here is the formal spec — one structure, three implementations.

You can copy this logic directly into Python for a spatial graph, into a Photoshop / GIMP script for masks, or into manifold code for charts. Only the $F_d$ and the distance function change.

### 1. The Spec

**Name:** Opacity of Incorporation, or OI

**Inputs**
- $M$: set of points $p$ — pixels, nodes, edges, or manifold points
- $D$: list of dimensions / aspects / layers / charts, $D = [d_1, ..., d_k]$
- For each $d$: a local function $F_d(p)$ — what $d$ says at $p$
- For each $d$: a raw weight $w_d(p) \ge 0$ — how strongly $d$ wants to be incorporated at $p$
- A focus $p_0$ — optional, the optical focal point

**Outputs**
- $\rho_d(p)$: normalized opacity for each $d$ at each $p$, with $\sum_d \rho_d(p) = 1$
- $F(p)$: final incorporated value at $p$
- $Alpha(p)$: total focus strength, $0$ to $1$, for visualization

**Core rule — normalization is the partition of unity**

$$
\rho_d(p) = \frac{w_d(p)}{\sum_{j \in D} w_j(p)}
$$

If the denominator is $0$, set $\rho_d(p) = 1/k$ for all $d$. No holes, no double-counting.

**Final blend**

$$
F(p) = \sum_{d \in D} \rho_d(p) \cdot F_d(p)
$$

This is the same as Photoshop's `over` operator, the same as manifold gluing, the same as focus + context.

### 2. The Weight Functions $w_d(p)$

Pick one. These are your "lenses."

**A. Optical focus / Gaussian bump**
For one focal distance $z_0$:

$$
w_{focus}(p) = \exp\left(-\frac{(dist(p, p_0) - z_0)^2}{2\sigma^2}\right)
$$

$\sigma$ = depth of field. Small $\sigma$ = sharp focus. Large $\sigma$ = deep focus.

**B. Distance-decay / spatial network**

$$
w_{decay}(p) = \frac{1}{(1 + dist(p, p_0))^{\beta}}
$$

$\beta = 1$ = slow fade, $\beta = 2$ = fast fade. Use Euclidean distance for geometry, shortest-path hops for topology, travel time for accessibility.

**C. Mask / selection**

$$
w_{mask}(p) = \begin{cases} 1 & \text{if } p \in \text{selection} \\ \epsilon & \text{otherwise} \end{cases}
$$

$\epsilon = 0.05$ to $0.15$ keeps context faintly visible, like `contextOpacity` in graph tools. $\epsilon = 0$ deletes context completely.

**D. Feature-driven / centrality, density**

$$
w_{feature}(p) = \text{normalize}(feature_d(p))
$$

Example: $w_{centrality}(p) = \text{betweenness}(p)$, $w_{density}(p) = \text{kernel\_density}(p)$.

**E. Manifold bump / partition of unity**
For chart $i$ with center $c_i$ and radius $r_i$:

$$
w_i(p) = \max(0, 1 - dist(p, c_i)/r_i)^2
$$

Then normalize across all charts that overlap $p$. This is exactly how you glue charts on a manifold.

### 3. Reference Implementation in Pseudocode

This is language-agnostic. It works for all three domains.

```text
# INPUTS
points = [...]                 # pixels | nodes | manifold points
dimensions = [...]             # layers | features | charts
focus = p0                     # optional focal point
weight_fn = ...                # choose A, B, C, D, or E above

# STEP 1: Compute raw weights w_d(p)
W = {}
for p in points:
    W[p] = {}
    for d in dimensions:
        W[p][d] = weight_fn(d, p, focus)

# STEP 2: Normalize to partition of unity -> rho_d(p)
RHO = {}
for p in points:
    total = sum(W[p].values())
    if total == 0:
        total = 1
        for d in dimensions:
            W[p][d] = 1.0 / len(dimensions)
    RHO[p] = {}
    for d in dimensions:
        RHO[p][d] = W[p][d] / total

# STEP 3: Blend -> F(p)
F = {}
for p in points:
    F[p] = 0
    for d in dimensions:
        F[p] += RHO[p][d] * F_d(d, p)

# STEP 4: Visualization alpha
ALPHA = {}
for p in points:
    # how much is the focus dimension incorporated?
    ALPHA[p] = RHO[p][focus_dimension]
```

`ALPHA[p]` is what you set as layer opacity, node opacity, or mask whiteness.

### 4. Implementation 1: Spatial Network Graph in Python

```python
import math

# Nodes: id -> (x, y, centrality, density)
nodes = {
    'A': (0, 0, 0.9, 0.8),
    'B': (1, 0, 0.6, 0.5),
    'C': (2, 1, 0.3, 0.4),
    'D': (5, 5, 0.1, 0.1),
}

focus = 'A'
beta = 1.5

def euclidean(a, b):
    return math.hypot(a[0]-b[0], b[0]-b[1]) if False else math.hypot(a[0]-b[0], a[1]-b[1])

# Dimensions: topology, geometry, context
def weights_for(p_id):
    p = nodes[p_id]
    f = nodes[focus]
    dist = euclidean(p, f)
    # w_topology decays fast, w_geometry decays slow, w_context is constant
    w_topo = 1.0 / (1.0 + dist) ** beta
    w_geom = 1.0 / (1.0 + dist * 0.5)
    w_ctx = 0.15  # contextOpacity, like Kineviz
    return {'topo': w_topo, 'geom': w_geom, 'ctx': w_ctx}

for pid in nodes:
    w = weights_for(pid)
    total = sum(w.values())
    rho = {k: v/total for k, v in w.items()}
    # Final incorporated value: blend centrality + density
    x, y, cent, dens = nodes[pid]
    F = rho['topo'] * cent + rho['geom'] * dens + rho['ctx'] * 0.1
    print(pid, "rho=", {k: round(v, 3) for k, v in rho.items()}, "F=", round(F, 3), "alpha=", round(rho['topo'], 3))
```

**What you get:** Node A is opaque in topology, Node D is almost all context. Set node opacity in your graph viewer to `alpha = rho['topo']`.

### 5. Implementation 2: Image Editing — Photoshop / GIMP Mask

Same spec, different $F_d$.

- $M$ = pixels
- $D$ = [focus_layer, background_layer, context_layer]
- $p_0$ = point you clicked to focus

```text
# For each pixel p:
dist = distance(p, p0)
w_focus = exp(-(dist^2) / (2 * sigma^2))   # Gaussian focus, sigma = feather
w_bg = 0.4                                  # background always a little present
w_ctx = 0.15                                 # faint context

total = w_focus + w_bg + w_ctx
rho_focus = w_focus / total
rho_bg = w_bg / total
rho_ctx = w_ctx / total

# Mask whiteness = rho_focus * 255
mask_value = int(rho_focus * 255)   # 255 = white = opaque, 0 = black = transparent

# Final pixel:
pixel = rho_focus * focus_pixel + rho_bg * bg_pixel + rho_ctx * ctx_pixel
```

In Photoshop: paint that mask in white to black. In GIMP: that mask is your layer mask. In code: that mask is your alpha channel.

**Blend mode extension:** After you compute $F(p)$, apply a blend mode between dimensions:
- **Normal:** $F = F_{topo}$
- **Multiply:** $F = F_{topo} \times F_{geom}$ — only places strong in both stay strong
- **Difference:** $F = |F_{topo} - F_{geom}|$ — highlights where topology and geography disagree

### 6. Implementation 3: Manifold / Charts

- $M$ = manifold, e.g. sphere $S^2$, torus, or a learned latent manifold
- $D$ = charts $(U_i, \phi_i)$
- $p_0$ = point where you want local coordinates to dominate

```text
# Charts: each has center c_i, radius r_i, local function F_i
charts = [
    {'center': c1, 'radius': r1, 'F': F1},
    {'center': c2, 'radius': r2, 'F': F2},
    # ...
]

for p in manifold_points:
    # Bump function, zero outside chart
    w = []
    for chart in charts:
        d = geodesic_distance(p, chart['center'])
        if d < chart['radius']:
            w_i = (1 - d / chart['radius']) ** 2
        else:
            w_i = 0
        w.append(w_i)

    total = sum(w)
    rho = [wi / total for wi in w] if total > 0 else [1/len(w)] * len(w)

    # Glued global function
    F_p = sum(rho[i] * charts[i]['F'](p) for i in range(len(charts)))
```

This is the textbook partition of unity. Your "opacity" is the $\rho_i$.

**Hyperspace version:** If $M$ is a space of subsets, then $p$ is a subgraph, $F_i(p)$ is a property of that subgraph, and $\rho_i(p)$ is how much that chart of hyperspace is incorporated. Same code.

### 7. How to Test It

Use one small dataset and run all three implementations on it. They should agree.

**Test case:** 3 points, 2 dimensions.

| $p$ | $w_1$ | $w_2$ | $\rho_1$ | $\rho_2$ | $F_1$ | $F_2$ | $F(p)$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Focus | 1.0 | 0.15 | 0.87 | 0.13 | 10 | 0 | 8.7 |
| Mid | 0.4 | 0.15 | 0.73 | 0.27 | 6 | 2 | 4.92 |
| Far | 0.05 | 0.15 | 0.25 | 0.75 | 1 | 1 | 1.0 |

Check: $\rho_1 + \rho_2 = 1$ at every row. That is your invariant.

If you break the invariant, you are no longer doing opacity of incorporation — you are doing deletion or double-counting.

---

Want me to run the 8-node city example with real numbers next, so you can see the three views side-by-side — optical focus view, Multiply blend view, and Difference / anomaly view?

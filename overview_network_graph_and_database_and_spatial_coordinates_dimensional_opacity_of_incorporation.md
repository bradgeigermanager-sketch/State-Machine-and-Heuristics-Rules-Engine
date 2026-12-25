Great. Here is the final synthesis — one definition that works in all four languages at once.

### The unified definition

**Opacity of incorporation** is a **partition of unity over dimensions**.

Given a space $M$ — it can be an image, a lens field, a spatial network, or a manifold — and a set of dimensions / aspects / charts $D = \{d_1, d_2, ..., d_k\}$:

For each point $p$ in $M$, assign a weight:

$$
0 \le \rho_d(p) \le 1
$$

such that at every point:

$$
\sum_{d \in D} \rho_d(p) = 1
$$

Then the incorporated view at $p$ is:

$$
F(p) = \sum_{d \in D} \rho_d(p) \cdot F_d(p)
$$

Where:
- $F_d(p)$ = what dimension $d$ says about point $p$
- $\rho_d(p)$ = how much dimension $d$ is incorporated at $p$
- $F(p)$ = the final, blended view

That is it. Everything else is just renaming $\rho$, $F_d$, and $M$.

### The same idea in four languages

| Component | 1. Optics: optical focus | 2. Image editing | 3. Spatial network | 4. Manifold / hyperspace |
| --- | --- | --- | --- | --- |
| **Space $M$** | 3D scene in front of lens | Canvas | Spatial graph: nodes + edges + coordinates | $n$-dimensional manifold |
| **Point $p$** | A point at depth $z$ | A pixel $(x, y)$ | A node / edge / location | A point $p \in M$ |
| **Dimension $d$** | A focal plane | A layer | A spatial feature: distance, centrality, density, community, travel time | A chart $(U_i, \phi_i)$ in an atlas |
| $F_d(p)$ | Sharpness at that depth | Color of that layer at that pixel | Value of that feature at that node | Local coordinate representation in chart $i$ |
| $\rho_d(p)$ | Focus bump: 1 at focal distance, 0 elsewhere | Alpha / layer opacity / mask value | Opacity from distance-decay, hops, or importance | Partition of unity function subordinate to chart $i$ |
| $F(p)$ | Final photograph | Composited image | Final focus + context map | Global smooth function glued from local charts |
| $\sum \rho_d = 1$ | Total light is conserved | Layers blend to 100% | Focus + context = 100% | Partition of unity condition |

### Why the sum-to-1 rule matters

Without it, you get two failures:

1. ** $\sum \rho_d < 1$:** holes. Part of the space is not incorporated. In Photoshop, that is a transparent hole. In a manifold, that is a patch not covered by the atlas. In a network, that is a node that disappears.

2. ** $\sum \rho_d > 1$:** double-counting. In Photoshop, that is overexposure / blown-out stacking. In a manifold, that is inconsistent gluing. In a network, that is a hub that looks twice as important as it is.

Opacity is not just "fade." It is **conservation of incorporation**.

### A worked example: 8-node city

Let $M$ be a tiny city network. Pick a focal node $p_0$, a downtown station.

We want to incorporate three dimensions:
- $d_1$ = **topology:** closeness in hops
- $d_2$ = **geometry:** closeness in meters
- $d_3$ = **context:** everything else

Define $\rho$ by distance from focus:

- Node at 0 hops, 0m: $\rho = (0.70, 0.20, 0.10)$
- Node at 1 hop, 400m: $\rho = (0.40, 0.30, 0.30)$
- Node at 2 hops, 1200m: $\rho = (0.15, 0.15, 0.70)$
- Node at 4 hops, 5000m: $\rho = (0.02, 0.03, 0.95)$

Interpretation:
- Near the focus, topology dominates. The view is sharp, like optical focus.
- Far away, context dominates. The view is faint, like out-of-focus background.
- At every node, the three weights still sum to 1, so nothing is lost, only re-weighted.

Now change the $\rho$ function and you change the *kind* of focus:

**A. Optical focus**
$\rho_{focus}(p) = \exp(-(distance - focal\_distance)^2)$
Only one depth plane is opaque.

**B. Photoshop mask**
$\rho_{mask}(p) = 1$ inside selection, $0$ outside, feathered at edge.
Only the masked region is incorporated.

**C. Spatial network distance-decay**
$\rho_{decay}(p) = 1 / (1 + distance)$
Influence fades smoothly with space.

**D. Manifold partition of unity**
$\rho_i(p) = \text{bump}_i(p) / \sum_j \text{bump}_j(p)$
Each chart contributes in proportion to its bump, normalized to sum to 1.

All four are the same function with different names.

### Hyperspace: the final step

Remember hyperspace has two meanings, and now both fit:

**1. Hyperspace as high-dimensional feature space**
Your network does not live in just $(x, y)$. It lives in:

$$
(x, y, centrality, density, travel\_time, population, elevation, ...)
$$

Each coordinate is a dimension $d$. Opacity $\rho_d$ picks which coordinates are incorporated at each point. Optical focus is the 1D version: pick only $z$.

**2. Hyperspace as space of subsets**
Each possible focus set — each ego-network, each community, each radius — is a point in hyperspace $2^M$.

Moving the focus is moving through hyperspace. Changing $\rho$ is changing which subset is opaque.

In other words:
- A **chart** is a local view
- An **atlas** is a collection of views
- A **partition of unity** is the opacity that glues them
- A **hyperspace** is the space of all possible views

### The one-sentence version you can reuse

> **Opacity of incorporation is a partition of unity that lets you make one dimension, chart, layer, or focal plane opaque at a point, while keeping the others as faint context, with the total incorporation always summing to 1.**

If you want, I can turn this into a small formal spec next — inputs, $\rho$ functions, and outputs — so you could implement it in code for a spatial graph, in Photoshop with masks, or on a manifold with charts, using the exact same code structure.

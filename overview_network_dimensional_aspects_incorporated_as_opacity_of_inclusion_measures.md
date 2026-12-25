Here is the master toolkit — the complete version. You can apply it to any high-dimensional space: image, spatial network, manifold, latent space, feature space.

### How to read the table

Each row is one **aspect** of one **dimension**.

- **Aspect:** what property of the dimension you are incorporating
- **Paradigm $T_d$:** optical mode — how it is incorporated
- ** $\rho_d(p)$:** opacity function — how much it is incorporated at point $p$
- ** $T_d[F_d]$:** what you actually compute
- **Visual result:** what the viewer sees

The invariant still holds:

$$
F(p) = \sum_d \rho_d(p) \cdot T_d[F_d(p)], \quad \sum_d \rho_d(p) = 1
$$

### Master Table 1: Position / Geometry Dimensions

| Dimension | Aspect | Paradigm | $\rho_d(p)$ | $T_d[F_d]$ | Visual result |  |  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Position $x, y, z$ | Value | Opaque | $1$ if in chart, $0$ if not | $F = (x, y)$ | Base map, nodes placed correctly |  |  |
| Position | Local neighborhood | Translucent / Scatter | $\exp(-dist^2 / 2\sigma^2)$ | Kernel average of neighbors | Heatmap, blurred cluster |  |  |
| Position | Boundary / Edge | Reflective | $1$ at boundary, $0$ inside | $1 - \text{inside}(p)$ | Outline only, interior transparent |  |  |
| Position | Elevation / $z$ | Refractive | \$1 / (1 + | z | )\$ | $\log(1 + z)$ or hillshade | Height compressed, terrain readable |
| Position | Coverage / Reach | Occlusion / Mask | $1$ if reachable, $\epsilon$ if not | Mask $= [p \in \text{region}]$ | Isochrone, service area, X-ray hole |  |  |

### Master Table 2: Distance / Metric Dimensions

| Dimension | Aspect | Paradigm | $\rho_d(p)$ | $T_d[F_d]$ | Visual result |
| --- | --- | --- | --- | --- | --- |
| Distance | Value | Opaque | $1$ | Edge thickness $= dist$ | Long edges thick, short edges thin |
| Distance | Decay / Influence | Transparent | $1 / (1 + dist)^{\beta}$ | $F = influence$ | Close = solid, far = ghost |
| Distance | Gradient | Scatter | $\|\nabla dist\|$ | $F = \|\nabla dist\|$ | Steep accessibility change glows |
| Distance | Threshold | Occlusion | $1$ if $dist < R$, $\epsilon$ otherwise | Slice at $R$ | Focus disk, everything outside fades |
| Distance | Total cost | Absorptive | $1$ everywhere, but integrated | $F = \int\; dist \, dp$ | Single number: total travel cost, edges disappear |
| Distance | Unreachability | Reflective | $1 - \rho_{reach}$ | $F = 1 - reach(p)$ | Holes, deserts, disconnected places pop |

### Master Table 3: Topology / Network Dimensions

| Dimension | Aspect | Paradigm | $\rho_d(p)$ | $T_d[F_d]$ | Visual result |
| --- | --- | --- | --- | --- | --- |
| Degree | Value | Opaque | $\text{normalize}(degree)$ | Node size $= degree$ | Hubs large |
| Betweenness centrality | Value | Opaque | $\text{normalize}(betweenness)$ | Node opacity $= betweenness$ | Bridges solid, leaves faint |
| Closeness centrality | Value | Transparent | $1 / (1 + \text{avg hops})$ | $F = closeness$ | Central nodes opaque, peripheral translucent |
| Community | Membership | Opaque | $1$ if in focal community, $\epsilon$ otherwise | Color $= community$ | One community solid, others ghost |
| Community | Boundary | Reflective | $1$ at boundary edges | $F = [edge \text{ crosses communities}]$ | Only cut edges visible, interiors fade |
| Clustering | Local density | Scatter | Kernel over neighbors | $F = \text{local clustering}$ | Clustered areas blur into blobs |
| Path / Flow | Flow value | Opaque | $\text{normalize}(flow)$ | Edge opacity $= flow$ | Main arteries solid |
| Path | Alternative routes | Transparent | $0.2$ for 2nd best, $0.1$ for 3rd | Show all paths faintly | Redundancy visible as ghost lines |

### Master Table 4: Density / Field Dimensions

| Dimension | Aspect | Paradigm | $\rho_d(p)$ | $T_d[F_d]$ | Visual result |
| --- | --- | --- | --- | --- | --- |
| Density | Value | Scatter | $\text{KDE}(p)$ | $F = \text{KDE}(p)$ | Heatmap, no individual points |
| Density | Peak | Opaque | $1$ at local maxima | $F = [p \text{ is peak}]$ | Only hotspots solid |
| Density | Gradient | Refractive | $\|\nabla density\|$ | Warp: stretch low-density areas | Cartogram, area distorted by density |
| Density | Zero / Empty | Reflective | $1 - \text{normalize}(density)$ | $F = \text{emptiness}$ | Empty space becomes visible |

### Master Table 5: Time / Dynamic Dimensions

| Dimension | Aspect | Paradigm | $\rho_d(p)$ | $T_d[F_d]$ | Visual result |
| --- | --- | --- | --- | --- | --- |
| Time | Instant $t_0$ | Opaque / Slice | $1$ if $t = t_0$, $0$ otherwise | Slice: $M_{t_0}$ | Single frame, like optical focus in time |
| Time | Trajectory | Transparent | $0.1$ per past step, fading | Trail $= \sum \alpha^t p_{t}$ | Motion trail, past = ghost |
| Time | Speed / Change | Scatter | $\|dp/dt\|$ | $F = \text{velocity}$ | Fast-changing nodes glow |
| Time | Periodicity | Refractive | $1$ | $F = \text{Fourier}(time)$ | Cycle bent into circle, phase visible |
| Time | Total duration | Absorptive | $1$ | $F = \int\; dt$ | Lifetime only, path disappears |

### Master Table 6: Manifold / High-Dimensional Structure

| Dimension | Aspect | Paradigm | $\rho_d(p)$ | $T_d[F_d]$ | Visual result |
| --- | --- | --- | --- | --- | --- |
| Chart | Local coordinates | Opaque | Bump: $(1 - d/r)^2$ inside chart | $F = \phi_i(p)$ | One chart's view solid |
| Atlas | Overlap | Transparent | $\rho_i / \sum_j \rho_j$ | Partition of unity blend | Charts blend smoothly at overlap |
| Tangent space \$T_pM\$ | Local linear approx | Scatter | $1$ near $p$, $0$ far | $F = \text{PCA locally}$ | Local flat plane, rest fades |
| Curvature | Bending | Refractive | $\|K(p)\|$ | Warp by curvature | Curved areas stretched |
| Metric $g$ | Local distance | Opaque | $1$ | $ds^2 = g_{ij} dx^i dx^j$ | Distance measured correctly in that chart |
| Fiber | Local features | Transparent | $0.3$ | $F = \text{fiber at } p$ | Base solid, fiber details faint on hover |
| Base | Global topology | Opaque | $0.8$ | $F = \text{base projection}$ | Global shape solid, details ghost |
| Embedding dimension | Extra $N-2$ dims | Absorptive | $1$ | $F = \text{PCA / UMAP projection}$ | High dims absorbed into 2D position |
| Hyperspace subset | Subgraph | Occlusion / Mask | $1$ if in subset, $\epsilon$ otherwise | $F = [p \in S]$ | One subset opaque, rest is context |

### Master Table 7: Correlation / Interaction Between Dimensions

This is the most powerful part. These rows are not for a single dimension, but for a *pair*.

| Interaction | Paradigm | $\rho$ | $T$ | Visual result |
| --- | --- | --- | --- | --- |
| $d_1$ AND $d_2$ | Multiply blend | $\rho_1 \cdot \rho_2$ | $F_1 \times F_2$ | Only places strong in *both* stay solid |
| $d_1$ OR $d_2$ | Screen blend | $1 - (1-\rho_1)(1-\rho_2)$ | $F_1 + F_2 - F_1F_2$ | Places strong in *either* light up |
| $d_1$ XOR $d_2$ | Difference blend | $\|\rho_1 - \rho_2\|$ | $\|F_1 - F_2\|$ | Anomalies: where topology and geography disagree |
| $d_1$ given $d_2$ | Conditional / Refractive | $\rho_1 \mid d_2$ | $F_1$ warped by $d_2$ | Centrality *after* controlling for density |
| $d_1$ correlated with $d_2$ | Scatter / Parallel | Line opacity $= correlation$ | Parallel coordinates polyline | Bundles show correlation, crossing shows anti-correlation |

### How to use the toolkit in 5 steps

**Step 1: List your dimensions**
Example: $D = [\text{position}, \text{distance}, \text{centrality}, \text{density}, \text{time}, \text{community}]$

**Step 2: For each dimension, pick one aspect**
Do not pick "all of centrality." Pick "centrality value" OR "centrality boundary" OR "centrality gradient." One aspect per row.

**Step 3: For each aspect, pick a paradigm $T_d$**
Ask: Do I want this to block, pass through, blur, reflect, bend, absorb, or occlude?
- Block = Opaque
- Pass = Transparent
- Blur = Scatter
- Opposite = Reflective
- Bend = Refractive
- Consume = Absorptive
- Hide behind = Occlusion

**Step 4: Pick a $\rho_d(p)$**
- Focused: Gaussian bump
- Decaying: $1 / (1 + dist)^{\beta}$
- Masked: $1$ inside, $\epsilon$ outside
- Feature-driven: $\text{normalize}(feature)$

Then normalize: $\rho_d = w_d / \sum_j w_j$. This is your partition of unity.

**Step 5: Blend**

$$
F(p) = \sum_d \rho_d(p) \cdot T_d[F_d(p)]
$$

Then choose a blend mode for interactions: Normal, Multiply, Screen, Difference.

### A complete worked example: One city, all paradigms at once

Focus: downtown station $p_0$

- **Position, Opaque, $\rho=1$:** base map solid
- **Distance, Transparent, $\rho = 1/(1+dist)$:** far edges ghost
- **Centrality, Opaque, $\rho = \text{normalize}(betweenness)$:** bridges solid
- **Density, Scatter, $\rho = \text{KDE}$:** population as heatmap, blurred
- **Community, Reflective, $\rho = 1$ at boundaries:** only community borders visible
- **Time, Slice, $\rho = 1$ at $t=8am$:** morning rush slice
- **Travel time, Occlusion, $\rho = 1$ if $<30$ min:** isochrone mask, outside = X-ray context

Result: You see *one* view that incorporates 7 aspects, each in a different optical mode, with total incorporation still summing to 1 at every point. Change one $\rho$ or one $T_d$, and the story changes — without changing the underlying high-dimensional data.

That is the full paradigm: **opacity is not a slider. It is a language for deciding, for each aspect of each dimension, whether it blocks, passes, blurs, reflects, bends, is absorbed, or occludes.**

Want me to turn this into a one-page cheat sheet you can reuse — dimension, aspect, paradigm, $\rho$ formula, $T_d$ — as a compact reference you can paste into a notebook or code file?

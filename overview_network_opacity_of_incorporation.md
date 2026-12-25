Here is the full conversation as one structured document. You can keep this as your reference.

# Opacity of Incorporation
## From Optical Focus to Spatial Networks, Image Editing, Manifolds, and Hyperspace

### Core Idea in One Sentence

> **Opacity of incorporation is a partition of unity that lets you make one dimension, chart, layer, or focal plane opaque at a point, while keeping the others as faint context, with the total incorporation always summing to 1.**

### The Universal Formula

For a space $M$, points $p \in M$, and dimensions $D = \{d_1, ..., d_k\}$:

$$
F(p) = \sum_{d \in D} \rho_d(p) \cdot T_d[F_d(p)]
$$

$$
\sum_{d \in D} \rho_d(p) = 1, \quad 0 \le \rho_d(p) \le 1
$$

- $F_d(p)$ = what dimension $d$ says about point $p$
- $\rho_d(p)$ = how much dimension $d$ is incorporated at $p$ = opacity / alpha
- $T_d$ = paradigm operator = optical mode for that dimension
- $F(p)$ = final blended view

If $\sum \rho_d < 1$, there is a hole. If $\sum \rho_d > 1$, there is double-counting.

---

## Part 1: Optical Focus — The Origin

Optical focus picks one distance plane to be sharp.

- Focal distance = opaque, 100%
- Near / far planes = translucent, fading
- Out of focus = context, not deleted

This is the first example of opacity of incorporation: one single dimension, distance, is incorporated with a bump function peaked at the focal plane.

**Generalization:** In any system, you can pick one dimension's aspect to be the "focal plane" and fade the rest.

---

## Part 2: Spatial Measurement

Spatial measurement is not one dimension. It is several:

- **Position:** $x, y, z$
- **Distance:** Euclidean, Manhattan, network distance, travel time, cost
- **Direction / Bearing:** north, upstream, downstream
- **Extent:** area, density, clustering
- **Proximity:** nearest neighbor, $k$-nearest, within radius

Choosing one measurement is like choosing one focal plane. Example: if you focus on network distance and ignore Euclidean distance, two places that look far apart can be "close" because a highway connects them.

---

## Part 3: Network Graphs and Spatial Features

A normal graph has nodes and edges. A **spatial graph** adds spatial features to both.

### Node features
- Coordinates, elevation, zone, land use
- Spatial centrality: central in space, not just in connections
- Spatial degree: how many neighbors are *nearby*, not just connected

### Edge features
- Length, shape, curvature, travel time
- Direction, slope, capacity
- Whether the edge follows geography or jumps over it, like a flight route

### Whole-graph features
- Spatial clustering: do connected nodes cluster in space?
- Spatial autocorrelation: do nearby nodes behave similarly?
- Planarity: do edges cross, or follow the ground?
- Distance decay: does connection strength fall as distance rises?

A spatial network is therefore **topology + geometry** forced into one picture. Opacity decides which one is incorporated, and how much.

### Opacity in spatial networks

**A. Opacity as focus**
Pick one focal node:
- Distance 0: opacity 100%
- 1-hop: 70%
- 2-hop: 35%
- 3+ hops: 10% or 0%

This is **focus + context**, or ego-network incorporation.

**B. Opacity as distance decay**

$$
\text{opacity} = 1 / (1 + \text{distance})
$$

Close edges solid, far edges ghostly. Proximity is incorporated as a visual dimension.

**C. Opacity as single-aspect filter**
- Show only centrality: opacity = betweenness centrality
- Show only travel time: opacity = speed
- Show only density: opacity = kernel density

Each time, one dimension is incorporated, others are suppressed.

**D. Opacity as layer blending**
- Streets: 100%
- Population density: 40%
- Network communities: 60%

Layers bleed through each other, like out-of-focus planes in optics.

### Example: City road network
- Topology only: highway interchange looks important, even in an empty field
- Space only: downtown looks dense, even if many streets are dead ends
- Both with opacity: node opacity = centrality, node size = density. A place that is *both* central and dense pops out. A place that is only one stays semi-transparent.

---

## Part 4: Image Editing — Opacity and Transparency

Image editors already built the exact machinery.

| Image editing | Spatial network | Manifold |
| --- | --- | --- |
| Layer opacity | One slider for one spatial dimension | Weight of one chart |
| Alpha channel | Per-node / per-edge opacity | Per-point partition function $\rho_i(p)$ |
| Layer mask | Spatial mask: show fully inside radius, fade outside | Support of bump function |
| Fill vs. Opacity | Fade node vs. fade its effects | Fade value vs. fade metric |
| Blend mode | Rule for how two dimensions combine | How two charts / functions combine |
| Alpha compositing / Porter-Duff "over" | `focus × alpha + context × (1 - alpha)` | Partition of unity gluing |
| Clipping mask | Subgraph only visible where region is opaque | Chart only valid where its domain is opaque |

### Key distinctions

**Layer opacity:** 0% = invisible, 100% = solid. Fades everything including effects.

**Fill:** Fades only pixels, leaves layer styles / effects visible.

**Alpha channel:** Per-pixel opacity. White = opaque, black = transparent, gray = partial. In a network: white node = at focus, gray = 1 hop away, black = far away.

**Layer mask:** Grayscale image controlling *where* a layer shows, without deleting pixels. In a network: radial mask `alpha = exp(-distance)`, network mask `alpha = exp(-hops)`, density mask `alpha = local density`.

**Blend modes:**
- **Normal:** stack dimensions
- **Multiply:** only places strong in *both* stay strong — true hubs
- **Screen:** places strong in *either* light up
- **Difference:** highlights where topology and geography disagree — anomalies / missing links

**Alpha compositing formula:**

$$
C = C_{fg} \times \alpha + C_{bg} \times (1 - \alpha)
$$

This is the same as focus + context, and the same as manifold gluing.

---

## Part 5: Pure Mathematics — Manifolds, Hyperspace, Coordinates

### Manifold

A manifold $M$ is a space that looks like $\mathbb{R}^n$ up close, even if globally curved, closed, or twisted.

- **Chart $(U, \phi)$:** assign $(x_1, ..., x_n)$ to points in one patch $U$. One local coordinate system.
- **Atlas:** collection of charts whose patches cover $M$. A layer stack.
- **Transition map $\phi_j \circ \phi_i^{-1}$:** how you convert coordinates when moving from one chart to another. How two overlapping layers align.
- **Tangent space $T_pM$:** flat approximation at point $p$. What "nearby" means here.
- **Metric tensor $g$:** how you measure distance in that chart. Euclidean, travel time, cost, etc.
- **Embedding $M \hookrightarrow \mathbb{R}^m$:** placing a 2D network in 3D terrain, or a graph in high-dimensional feature space.

A spatial network is a manifold in practice: locally flat around one intersection, globally curved / wrapped / distorted. You cannot use one global coordinate system. You need charts.

### Hyperspace — Two Meanings, Both Needed

**Meaning A: Higher-dimensional space**
Space with dimension > 3, like $\mathbb{R}^4$, $\mathbb{R}^{10}$, or a feature space where each node has many attributes. Your network lives in:

$$
(x, y, centrality, density, travel\_time, population, elevation, ...)
$$

Each coordinate is a dimension. Opacity picks which coordinates are incorporated.

**Meaning B: Space of subsets**
In topology, a hyperspace is a space whose *points* are subsets of another space. Example: $2^X$ = all closed subsets of $X$, with Vietoris topology.

A subgraph is a point in hyperspace. An ego-network, a community, a focal neighborhood — each is one point in the hyperspace of all possible subgraphs. Moving the focus is moving through hyperspace.

### Partition of Unity — Opacity, Formally

This is the bridge.

To define a global function on a manifold, you:
1. Cover $M$ with charts $U_i$
2. Assign each chart a smooth bump function $\rho_i$ with $0 \le \rho_i \le 1$
3. Make them sum to 1: $\sum_i \rho_i(p) = 1$ for all $p$

That family $\{\rho_i\}$ is a **partition of unity subordinate to the cover**.

Translate:
- $\rho_i$ = opacity / alpha of layer $i$ at point $p$
- $\sum \rho_i = 1$ = layers blend to 100%, no gaps, no double-counting
- Support of $\rho_i$ = where that chart / layer is incorporated

**Image editing:** `output = foreground × alpha + background × (1 - alpha)`
**Manifold:** `global function = Σ ρ_i × (local function in chart i)`
**Spatial network:** `visible network = Σ opacity_d × feature_d`

Same formula, different language.

### Riemannian Manifold

A Riemannian manifold is $(M, g)$ where $g$ is a metric tensor: at each point $p$, an inner product on $T_pM$.

That is spatial measurement made local and flexible:
- In one chart, distance = Euclidean: $ds^2 = dx^2 + dy^2$
- In another, distance = travel time: $ds^2 = (\text{minutes})^2$
- In a network, distance = shortest-path length

Opacity becomes: how much do you trust / incorporate *this* metric at *this* point?

---

## Part 6: Optical / Transparency / Inclusion Paradigms in Higher Dimensions

Opacity is only one paradigm. In optics there are seven.

| Paradigm | Optics | Math operation | Effect on dimension $d$ |
| --- | --- | --- | --- |
| **Opaque** | Light blocked, $\alpha = 1$ | Projection: keep $x_d$, drop rest | Dimension dominates |
| **Transparent** | Light passes, $\alpha = 0$ | Inclusion as context | Present but does not block |
| **Translucent / Scattering** | Light diffused, frosted glass | Smoothing / Kernel: $\tilde{x}_d = \sum_j K(p, p_j) x_d(p_j)$ | Blurred, density / trend, not exact values |
| **Reflective** | Light bounces, see mirror not behind | Dual / Complement: $1 - x_d$, or boundary \| Incorporated by its opposite, holes, boundaries |  |
| **Refractive** | Light bends, position shifts | Nonlinear warp: $x_d' = f(x_d)$ | Distorted, log scale, fisheye, chart transition |
| **Absorptive** | Light absorbed, becomes heat | Marginalization: $F = \int\; x_d \, dx_d$ | Consumed, total effect remains, $x_d$ disappears |
| **Occlusion / X-ray** | One object hides another | Ordering / Depth test | Hiding, unless X-ray transparency lowers occluder |

Full model:

$$
F(p) = \sum_d \rho_d(p) \cdot T_d[F_d(p)]
$$

Where $T_d$ is the paradigm for dimension $d$.

### Inclusion strategies in high dimensions

**A. Projection — include by dropping**
Project $\mathbb{R}^N \to \mathbb{R}^2$ or $\mathbb{R}^3$. Keep 2 dimensions opaque, absorb rest.
Example: scatterplot, PCA.

**B. Slicing — include by fixing**
Fix $N-2$ dimensions, vary only 2. Take a slice through hyperspace.
Example: optical focus is slicing at $z = z_0$. Isochrone is slicing at travel time = 30 min.

**C. Parallel inclusion — include all in parallel**
Do not project. Lay dimensions side by side.
Example: parallel coordinates. Each dimension gets its own axis, each point becomes a polyline. Line opacity shows density / correlation.

**D. Fiber bundle — include by splitting base + fiber**
- **Base $B$:** large-scale topology, e.g. position, community
- **Fiber $F_p$:** local geometry at each base point, e.g. centrality, density, time

$M$ is a bundle over $B$ with fiber $F$. Base opaque, fiber translucent on demand.

**E. Nesting / Set inclusion**

$$
D_1 \subset D_2 \subset D_3
$$

Example: node $\subset$ ego-network $\subset$ community $\subset$ city $\subset$ region. Outer sets more transparent, inner sets more opaque.

### One dimension, many aspects — Example: Distance

| Aspect of distance | Paradigm | Result |
| --- | --- | --- |
| Value | Opaque | Exact edge length as thickness |
| Gradient | Translucent / Scatter | Heatmap of accessibility change |
| Rank | Refractive | Log-distance, far places compress |
| Threshold | Occlusion / Mask | Hide beyond 2km, isochrone mask |
| Total | Absorptive | Total travel cost, edges disappear |
| Complement | Reflective | Unreachable places, holes in coverage |

You are no longer asking "is this dimension on or off?" You are asking "in what optical mode is this aspect incorporated?"

---

## Part 7: Formal Spec — One Structure, Three Implementations

### Inputs
- $M$: points $p$ — pixels, nodes, edges, manifold points
- $D$: dimensions / aspects / layers / charts
- $F_d(p)$: local function for each $d$
- $w_d(p) \ge 0$: raw weight for each $d$
- Focus $p_0$: optional

### Outputs
- $\rho_d(p)$: normalized opacity, $\sum \rho_d = 1$
- $F(p)$: final incorporated value
- $Alpha(p)$: total focus strength for visualization

### Core rule

$$
\rho_d(p) = \frac{w_d(p)}{\sum_{j \in D} w_j(p)}
$$

### Weight functions $w_d(p)$

**A. Optical focus / Gaussian bump**

$$
w_{focus}(p) = \exp\left(-\frac{(dist(p, p_0) - z_0)^2}{2\sigma^2}\right)
$$

$\sigma$ = depth of field. Small = sharp, large = deep.

**B. Distance-decay**

$$
w_{decay}(p) = \frac{1}{(1 + dist(p, p_0))^{\beta}}
$$

$\beta = 1$ slow fade, $\beta = 2$ fast fade.

**C. Mask / Selection**

$$
w_{mask}(p) = \begin{cases} 1 & \text{if } p \in \text{selection} \\ \epsilon & \text{otherwise} \end{cases}
$$

$\epsilon = 0.05$ to $0.15$ keeps context faint. $\epsilon = 0$ deletes context.

**D. Feature-driven**

$$
w_{feature}(p) = \text{normalize}(feature_d(p))
$$

Example: betweenness, kernel density.

**E. Manifold bump**

$$
w_i(p) = \max(0, 1 - dist(p, c_i)/r_i)^2
$$

Then normalize across overlapping charts.

### Reference pseudocode

```text
for p in points:
    W = {d: weight_fn(d, p, focus) for d in dimensions}
    total = sum(W.values()) or 1
    RHO = {d: W[d]/total for d in dimensions}
    F[p] = sum(RHO[d] * T_d(F_d(d,p)) for d in dimensions)
    ALPHA[p] = RHO[focus_dimension]
```

`ALPHA[p]` = layer opacity, node opacity, or mask whiteness.

### Implementation notes

**Spatial graph (Python):** Set node opacity to `alpha = rho['topo']`, edge opacity to `1/(1+length)`.

**Photoshop / GIMP:** Mask whiteness = `rho_focus * 255`. 255 = white = opaque, 0 = black = transparent.

**Manifold:** $\rho_i$ is the partition of unity function. $F(p) = \sum \rho_i \cdot F_i(p)$ is gluing.

---

## Part 8: Master Cheat Sheet

### Paradigms $T_d$
- **OPAQUE:** $T = F_d$
- **TRANSPARENT:** $T = F_d$, low $\rho$
- **SCATTER:** $T = \sum_j K(p,p_j) F_d(p_j)$
- **REFLECT:** $T = 1 - F_d$ or boundary
- **REFRACT:** $T = f(F_d)$, e.g. log, warp, chart transition
- **ABSORB:** $T = \int\; F_d \, dx_d$
- **OCCLUDE:** $T = F_d$ if in front else hide

### Rho functions
- **FOCUS:** $\exp(-(dist - z_0)^2 / 2\sigma^2)$
- **DECAY:** $1 / (1 + dist)^{\beta}$
- **MASK:** $1$ inside, $\epsilon$ outside
- **FEATURE:** $\text{normalize}(feature)$
- **BUMP:** $\max(0, 1 - dist/r)^2$
- **CONSTANT:** $c$, e.g. context = $0.15$
- **NORMALIZE ALWAYS:** $\rho_d = w_d / \sum_j w_j$

### Master Table — Dimension, Aspect, Paradigm, Rho, $T_d$, Visual

**Position**
- Value, Opaque, $1$, $(x,y)$, base map
- Neighborhood, Scatter, $\exp(-dist^2/2\sigma^2)$, kernel avg, heatmap blob
- Boundary, Reflect, $1$ at edge, $1 - \text{inside}$, outline only
- Elevation, Refract, $1/(1+|z|)$, $\log(1+z)$, height compressed
- Coverage, Occlude, $1$ if reachable else $\epsilon$, $[p \in \text{region}]$, isochrone mask

**Distance**
- Value, Opaque, $1$, thickness = dist, long = thick
- Decay, Transparent, $1/(1+dist)^{\beta}$, influence, far = ghost
- Gradient, Scatter, $|\nabla dist|$, $|\nabla dist|$, steep = glow
- Threshold, Occlude, $1$ if $dist < R$ else $\epsilon$, slice at $R$, focus disk
- Total, Absorb, $1$, $\int\; dist$, total cost only
- Unreachable, Reflect, $1 - \rho_{reach}$, $1 - reach(p)$, holes / deserts

**Topology**
- Degree, Opaque, $\text{normalize}(degree)$, size = degree, hubs large
- Betweenness, Opaque, $\text{normalize}(betweenness)$, opacity = betweenness, bridges solid
- Closeness, Transparent, $1/(1+\text{avg hops})$, closeness, peripheral faint
- Community membership, Opaque, $1$ if focal else $\epsilon$, color = community, one community solid
- Community boundary, Reflect, $1$ at cut edges, $[edge \text{ crosses}]$, cuts only
- Clustering, Scatter, kernel over neighbors, local clustering, clusters blur
- Flow, Opaque, $\text{normalize}(flow)$, opacity = flow, arteries solid
- Alternatives, Transparent, $0.2, 0.1$ for 2nd, 3rd, all paths faint, redundancy ghost

**Density**
- Value, Scatter, $\text{KDE}(p)$, $\text{KDE}(p)$, heatmap
- Peak, Opaque, $1$ at maxima, $[p \text{ is peak}]$, hotspots only
- Gradient, Refract, $|\nabla density|$, warp by density, cartogram
- Empty, Reflect, $1 - \text{normalize}(density)$, emptiness, empty visible

**Time**
- Instant, Opaque / Slice, $1$ if $t=t_0$ else $0$, slice $M_{t_0}$, one frame
- Trajectory, Transparent, $\alpha^t$ fading, trail, motion ghost
- Speed, Scatter, $|dp/dt|$, velocity, fast = glow
- Periodicity, Refract, $1$, Fourier(time), cycle to circle
- Total, Absorb, $1$, $\int\; dt$, lifetime only

**Manifold / High-D**
- Chart, Opaque, bump $(1-d/r)^2$, $\phi_i(p)$, one chart solid
- Atlas, Transparent, $\rho_i / \sum \rho_j$, partition blend, smooth glue
- Tangent, Scatter, $1$ near $p$, $0$ far, local PCA, local flat plane
- Curvature, Refract, $|K(p)|$, warp by curvature, bent areas stretch
- Metric $g$, Opaque, $1$, $ds^2 = g_{ij} dx^i dx^j$, true local distance
- Fiber, Transparent, $0.3$, fiber at $p$, details on hover
- Base, Opaque, $0.8$, base projection, global shape solid
- Embedding, Absorb, $1$, PCA / UMAP, high-d to 2D
- Hyperspace subset, Occlude, $1$ if in $S$ else $\epsilon$, $[p \in S]$, subset opaque

**Interactions — Pairs**
- $d_1$ AND $d_2$, Multiply, $\rho_1 \cdot \rho_2$, $F_1 \times F_2$, both strong = solid
- $d_1$ OR $d_2$, Screen, $1-(1-\rho_1)(1-\rho_2)$, $F_1+F_2-F_1F_2$, either strong = light
- $d_1$ XOR $d_2$, Difference, $|\rho_1 - \rho_2|$, $|F_1 - F_2|$, anomalies
- $d_1$ given $d_2$, Conditional, $\rho_1 \mid d_2$, $F_1$ warped by $d_2$, controlled view
- $d_1 \sim d_2$, Parallel, line opacity = corr, parallel coords polyline, bundles = correlation

### 5-Step Workflow
1. **List D:** [position, distance, centrality, density, time, community]
2. **Pick aspect:** one aspect per row, not "all of centrality"
3. **Pick paradigm $T_d$:** block / pass / blur / reflect / bend / absorb / occlude
4. **Pick $\rho$:** focus / decay / mask / feature / bump / constant, then normalize
5. **Blend:** $F = \sum \rho_d \cdot T_d[F_d]$, then apply blend mode for pairs

### Worked Example — One City, All Paradigms
Focus: downtown station $p_0$
- Position, Opaque, $\rho=1$: base map solid
- Distance, Transparent, $\rho = 1/(1+dist)$: far edges ghost
- Centrality, Opaque, $\rho = \text{normalize}(betweenness)$: bridges solid
- Density, Scatter, $\rho = \text{KDE}$: population as heatmap, blurred
- Community, Reflective, $\rho=1$ at boundaries: only borders visible
- Time, Slice, $\rho=1$ at $t=8am$: morning rush slice
- Travel time, Occlusion, $\rho=1$ if $<30$ min: isochrone mask, outside = X-ray context

Result: one view incorporating 7 aspects, each in a different optical mode, total incorporation still summing to 1 at every point.

---

## Part 9: Key Links

**Spatial networks**
- Spatial network — Wikipedia: https://en.wikipedia.org/wiki/?title=Spatial_network&oldid=998296043
- Introduction to spatial network analysis — GeoLattice: https://zia207.github.io/GeoLattice/notebooks/03_spatial_analysis/03_05_network_analysis/03_05_00_introduction_network_analysis.html
- spnetwork in R: https://rdrr.io/github/edzer/spnetwork/f/vignettes/spn.Rmd

**Distance decay**
- Topological Phase Transitions in Spatial Networks — arXiv: https://arxiv.org/html/1806.10114v1
- Modeling spatial relationships — Esri: https://doc.esri.com/en/arcgis-pro/latest/tool-reference/spatial-statistics/modeling-spatial-relationships.html
- Modeling spatially embedded social networks — ETH: https://www.research-collection.ethz.ch/bitstream/handle/20.500.11850/38212/eth-2938-01.pdf?sequence=1&

**Focus + context / opacity**
- Emphasis / focusContext — Kineviz: https://gl.kineviz.com/docs/manual/emphasis/
- Generalizing focus+context visualization: https://www.academia.edu/3032165/generalizing_focus_context_visualization
- Focus+context using semi-transparency — UTS: https://opus.lib.uts.edu.au/handle/10453/3015
- Focus mode — Graph Explorer: https://github.com/aws/graph-explorer/issues/2890

**Image editing**
- Layer properties — Photoshop: https://helpx.adobe.com/photoshop/mobile/edit-images/manage-layers/layer-properties-overview.html
- Opacity vs. Fill — Photoshop: https://frameandfocal.[STRIPPED 81 bytes] Combining Images — GIMP: https://docs.gimp.org/2.2/en/gimp-image-combining.html
- Alpha Channels Explained: https://www.forgeconvert.com/guides/alpha-channels-explained
- Alpha Compositing — ImageMagick: https://imagemagick.org/compose/

**Manifolds / hyperspace**
- Manifolds, maps, and metrics: https://neovand.github.io/general-relativity/chapter-4.html#figure-polar-metric
- Smooth Manifolds — Interactive Primer: https://interactiveprimer.com/concepts/mathematics/differential-geometry/manifolds/smooth-manifolds
- Riemann's Theory — Stanford Encyclopedia: https://plato.stanford.edu/archIves/spr2003/entries/geometry-19th/supplement.html
- Riemannian manifold — Wikipedia: https://en.wikipedia.org/wiki/?title=Riemannian_manifold&oldid=1172593189
- Riemannian geometry explained: https://vectree.io/c/riemannian-geometry
- Hyperspace — Encyclopedia of Mathematics: https://www.encyclopediaofmath.org/index.php/Hyperspace
- Hypertopology — Wikipedia: https://en.m.wikipedia.org/wiki/Hypertopology#cite_ref-1
- Powerdomains and hyperspaces: https://topology.lmf.cnrs.fr/powerdomains-and-hyperspaces-i-closed-and-open-subsets/

**High-dimensional visualization / occlusion**
- Parallel coordinates: https://markusthill.github.[STRIPPED 74 bytes] Visualising high-dimensional state spaces: https://ar5iv.labs.arxiv.org/html/1905.08729
- Transparency, opacity, translucency — Berkeley CS184: https://people.eecs.berkeley.edu/~sequin/CS184/LECT_09/L26.html
- Transparency and Alpha — VTK Book: https://book.vtk.org/en/latest/VTKBook/07Chapter7.html
- Dynamic Transparency for Occlusion Management: https://dl.ifip.org/db/conf/interact/interact2007-1/ElmqvistAT07.pdf
- FibeRed: Fiberwise Dimensionality Reduction: https://ar5iv.labs.arxiv.org/html/2206.06513
- Random Projections for Manifold Learning — NeurIPS: http://neurips.cc/virtual/2007/poster/967

---

## Final Takeaway

Opacity is not a slider. It is a language for deciding, for each aspect of each dimension, whether it **blocks, passes, blurs, reflects, bends, is absorbed, or occludes** — and for keeping the total incorporation conserved at 1.

Change $\rho$ or $T_d$, and the same high-dimensional data tells a different story, without changing the data.

Here is the one-page cheat sheet. Copy it straight into a notebook, README, or code file — it is designed to be paste-ready.

```markdown
# OPACITY OF INCORPORATION — CHEAT SHEET
# Formula: F(p) = sum_d rho_d(p) * T_d[F_d(p)],  sum_d rho_d(p) = 1
# p = point (pixel / node / manifold point)
# d = dimension / aspect / layer / chart
# rho = opacity of incorporation (partition of unity)
# T_d = paradigm operator (optical mode)
# F_d = local value of dimension d at p

# ------------------------------------------------------------
# 1. PARADIGMS — T_d
# ------------------------------------------------------------
# OPAQUE      : T = F_d                          | blocks, dominates
# TRANSPARENT : T = F_d, low rho                 | passes through, context
# SCATTER     : T = sum_j K(p,p_j) * F_d(p_j)    | blur, kernel, heatmap
# REFLECT     : T = 1 - F_d  OR  boundary(F_d)   | opposite, outline, holes
# REFRACT     : T = f(F_d) e.g. log, warp, chart transition | bend coordinates
# ABSORB      : T = integral F_d dx_d             | consume dimension, keep total
# OCCLUDE     : T = F_d if in front else hide    | depth test, mask, X-ray if rho lowered

# ------------------------------------------------------------
# 2. RHO FUNCTIONS — rho_d(p)
# ------------------------------------------------------------
# FOCUS (Gaussian) : w = exp(-(dist - z0)^2 / (2*sigma^2))  | sigma = depth of field
# DECAY            : w = 1 / (1 + dist)^beta                 | beta=1 slow, beta=2 fast
# MASK             : w = 1 if in selection else eps           | eps=0.05-0.15 = context, 0 = delete
# FEATURE          : w = normalize(feature_d(p))             | e.g. centrality, density
# BUMP (manifold)  : w = max(0, 1 - dist/r)^2                | 0 outside chart radius r
# CONSTANT         : w = c                                   | always present, e.g. context = 0.15
# NORMALIZE ALWAYS : rho_d = w_d / sum_j w_j                | partition of unity, no holes / double-count

# ------------------------------------------------------------
# 3. MASTER TABLE — Dimension | Aspect | Paradigm | rho | T_d | Visual
# ------------------------------------------------------------
# POSITION
# position | value        | OPAQUE      | 1                          | (x,y)                     | base map
# position | neighborhood | SCATTER     | exp(-dist^2/2s^2)         | kernel avg                | heatmap blob
# position | boundary     | REFLECT     | 1 at edge, 0 inside       | 1 - inside(p)             | outline only
# position | elevation    | REFRACT     | 1/(1+|z|)                 | log(1+z), hillshade       | height compressed
# position | coverage     | OCCLUDE     | 1 if reachable else eps    | [p in region]             | isochrone mask
#
# DISTANCE / METRIC
# distance | value        | OPAQUE      | 1                          | thickness = dist          | long = thick
# distance | decay        | TRANSPARENT | 1/(1+dist)^beta            | influence                 | far = ghost
# distance | gradient     | SCATTER     | |grad dist|                | |grad dist|               | steep = glow
# distance | threshold    | OCCLUDE     | 1 if dist<R else eps       | slice at R                | focus disk
# distance | total        | ABSORB      | 1                          | integral dist             | total cost only
# distance | unreachable  | REFLECT     | 1 - rho_reach              | 1 - reach(p)              | holes / deserts
#
# TOPOLOGY / NETWORK
# degree         | value      | OPAQUE      | normalize(degree)       | size = degree             | hubs large
# betweenness    | value      | OPAQUE      | normalize(betweenness)  | opacity = betweenness     | bridges solid
# closeness      | value      | TRANSPARENT | 1/(1+avg hops)          | closeness                 | peripheral faint
# community      | membership | OPAQUE      | 1 if focal else eps     | color = community         | one community solid
# community      | boundary   | REFLECT     | 1 at cut edges          | [edge crosses]            | cuts only
# clustering     | local      | SCATTER     | kernel over neighbors   | local clustering          | clusters blur
# flow           | value      | OPAQUE      | normalize(flow)         | opacity = flow            | arteries solid
# flow           | alternatives| TRANSPARENT| 0.2, 0.1 for 2nd, 3rd   | all paths faint            | redundancy ghost
#
# DENSITY / FIELD
# density | value   | SCATTER     | KDE(p)                     | KDE(p)                    | heatmap
# density | peak    | OPAQUE      | 1 at maxima                | [p is peak]               | hotspots only
# density | gradient| REFRACT     | |grad density|             | warp by density           | cartogram
# density | empty   | REFLECT     | 1 - normalize(density)     | emptiness                 | empty visible
#
# TIME / DYNAMIC
# time | instant     | OPAQUE      | 1 if t=t0 else 0           | slice M_t0                | one frame
# time | trajectory  | TRANSPARENT | alpha^t, fading            | trail                     | motion ghost
# time | speed       | SCATTER     | |dp/dt|                    | velocity                  | fast = glow
# time | periodicity | REFRACT     | 1                          | Fourier(time)             | cycle -> circle
# time | total       | ABSORB      | 1                          | integral dt               | lifetime only
#
# MANIFOLD / HIGH-D
# chart      | local coords | OPAQUE      | bump (1-d/r)^2        | phi_i(p)                  | one chart solid
# atlas      | overlap      | TRANSPARENT | rho_i / sum rho_j     | partition blend           | smooth glue
# tangent    | local linear | SCATTER     | 1 near p, 0 far       | local PCA                 | local flat plane
# curvature  | bending      | REFRACT     | |K(p)|                | warp by curvature         | bent areas stretch
# metric g   | local dist   | OPAQUE      | 1                       | ds^2 = g_ij dx^i dx^j    | true local distance
# fiber      | local feats  | TRANSPARENT | 0.3                     | fiber at p                | details on hover
# base       | global topo  | OPAQUE      | 0.8                     | base projection           | global shape solid
# embedding  | extra dims   | ABSORB      | 1                       | PCA / UMAP                | high-d -> 2D
# hyperspace | subset      | OCCLUDE     | 1 if in S else eps      | [p in S]                  | subset opaque
#
# INTERACTIONS — PAIRS OF DIMENSIONS
# d1 AND d2   | MULTIPLY   | rho1 * rho2                 | F1 * F2                   | both strong = solid
# d1 OR d2    | SCREEN     | 1-(1-rho1)(1-rho2)          | F1+F2-F1*F2               | either strong = light
# d1 XOR d2   | DIFFERENCE | |rho1 - rho2|               | |F1 - F2|                 | anomalies
# d1 | d2     | CONDITIONAL| rho1 given d2              | F1 warped by d2           | controlled view
# d1 ~ d2     | PARALLEL   | line opacity = corr        | parallel coords polyline  | bundles = correlation

# ------------------------------------------------------------
# 4. 5-STEP WORKFLOW
# ------------------------------------------------------------
# 1. LIST D: [position, distance, centrality, density, time, community]
# 2. PICK ASPECT: one aspect per row, not "all of centrality"
# 3. PICK PARADIGM T_d: block / pass / blur / reflect / bend / absorb / occlude
# 4. PICK RHO: focus / decay / mask / feature / bump / constant, then normalize
# 5. BLEND: F = sum rho_d * T_d[F_d], then apply blend mode for pairs

# ------------------------------------------------------------
# 5. QUICK PSEUDOCODE
# ------------------------------------------------------------
# for p in points:
#   w = {d: weight_fn(d, p, focus) for d in D}
#   total = sum(w.values()) or 1
#   rho = {d: w[d]/total for d in D}
#   F[p] = sum(rho[d] * T_d(F_d(d,p)) for d in D)
#   ALPHA[p] = rho[focus_dim]  # set as opacity / mask whiteness

# ------------------------------------------------------------
# 6. CHECKS
# ------------------------------------------------------------
# sum rho = 1 at every p  -> no holes, no double-count
# sum rho < 1            -> hole / missing incorporation
# sum rho > 1            -> overexposure / double-count
# Change rho or T_d -> same data, different story
```

### How to use it in one minute

**If you are in Photoshop / GIMP:**
- `rho` = mask whiteness (255 = opaque, 0 = transparent)
- `T_d` = layer blend mode + filter (Blur = Scatter, Invert = Reflect, Warp = Refract)
- `F(p)` = final composited pixel

**If you are in a spatial graph:**
- `rho` = node / edge opacity
- `T_d` = size, color, thickness, or heatmap
- `F(p)` = final focus + context map

**If you are on a manifold:**
- `rho` = partition of unity function $\rho_i$
- `T_d` = chart map $\phi_i$, transition map, or metric $g$
- `F(p)` = glued global function

That is the whole toolkit in one page: **pick a dimension, pick an aspect, pick a paradigm, pick a $\rho$, normalize, blend.**

Want me to save this as a final summary of the entire conversation — from optical focus to manifolds to this cheat sheet — as a single structured document you can keep?

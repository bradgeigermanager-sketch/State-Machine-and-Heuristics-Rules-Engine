Let's freeze the explanatory descriptions and turn each example we just walked through into **independent, runnable pseudocode**. Same structure, different assumptions, so you can compare them side by side.

Each one is self-contained. You can copy one, change the inputs, and it works without the others.

### Common Setup (used by all 4)

```python
# 5-D space, fixed dimension n = 5
# p: current point, shape (5,)
# t: target point, shape (5,)
# Sigma: (5,5) covariance / metric, defines geometry
# epsilon_prime: resolution in whitened space, e.g. 0.15
# W: whitening matrix = Lambda^{-1/2} * U^T, from eig(Sigma)
# U, Lambda: eigenvectors / eigenvalues, sorted descending

def whiten(delta, W):
    return W @ delta

def unwhiten(delta_prime, W_inv):
    return W_inv @ delta_prime

def project_top_k(vec_prime, k):
    # keep first k components, zero rest
    out = zeros_like(vec_prime)
    out[0:k] = vec_prime[0:k]
    return out
```

All examples use this. The differences are *what moves* and *what you re-estimate*.

---

### Example 1: Static Points, Fixed Space

**Assumption:** $\Sigma$ fixed, $\mathbf{t}$ fixed, $\mathbf{p}$ moves.
**Goal:** Go from $\mathbf{p}_0$ to $\mathbf{t}$ using coarse-to-fine lens.

```python
# INPUTS
p = [0,0,0,0,0]
t = [2.0, 1.90, 0.60, 1.0, 0.40]
Sigma = fixed_covariance()  # from Example 1
W, W_inv = compute_whitening(Sigma)

# PARAMETERS
epsilon_prime = 0.15
R_coarse = 1.0  # switch to medium below this
R_fine = 0.5    # switch to fine below this

for step in range(100):
    delta = t - p
    delta_prime = whiten(delta, W)

    # --- LENS SELECTION ---
    d_coarse = norm(project_top_k(delta_prime, k=2))
    if d_coarse > R_coarse:
        k_active = 2
        step_fraction = 0.5
    elif d_coarse > R_fine:
        k_active = 3
        step_fraction = 0.3
    else:
        k_active = 5
        step_fraction = 0.1

    # --- RESOLUTION GATING ---
    delta_active = project_top_k(delta_prime, k_active)
    for i in range(k_active):
        if abs(delta_active[i]) < epsilon_prime:
            delta_active[i] = 0

    d_active = norm(delta_active)
    if d_active < epsilon_prime:
        break  # arrived in active lens

    # --- HEADING ---
    h_prime = delta_active / d_active

    # --- MOVE ---
    step_prime = h_prime * step_fraction * d_active
    step_real = unwhiten(step_prime, W_inv)
    p = p + step_real

    # LOG: per-dimension profile + collected distance
    print(step, "d_coarse", d_coarse, "d_active", d_active, "profile", delta_active)
```

**What you learn:** Coarse first, fine later. Per-dimension profile tells you *why* you're far.

---

### Example 2: Static Points, Drifting Space

**Assumption:** $\mathbf{t}$ fixed, $\mathbf{p}$ moves, ** $\Sigma(t)$ changes**.
**Goal:** Same as Ex.1, but re-learn geometry as you go.

```python
# INPUTS
p = [0,0,0,0,0]
t = [2.0, 1.90, 0.60, 1.0, 0.40]
Sigma = initial_covariance()  # Sigma_0
W, W_inv = compute_whitening(Sigma)

# LEARNING PARAMETERS
alpha = 0.02          # slow Sigma learning rate
history = []          # recent positions for Sigma estimation
recompute_every = 20

for step in range(100):
    # --- 1. UPDATE GEOMETRY (A+B) ---
    history.append(p)
    if len(history) > 20:
        history.pop(0)
        # only learn if we actually moved
        if norm(p - history[-2]) > epsilon_prime:
            mean = mean(history)
            # exponential moving covariance
            Sigma = (1-alpha)*Sigma + alpha * outer(p-mean, p-mean)

    if step % recompute_every == 0:
        W, W_inv = compute_whitening(Sigma)
        # check if any eigenvalue collapsed -> drop dimension
        # if Lambda[k] < actuator_resolution^2, mark k as unresolvable

    # --- 2. SAME CONTROL LOOP AS EX.1 ---
    delta = t - p
    delta_prime = whiten(delta, W)
    d_coarse = norm(project_top_k(delta_prime, k=2))

    # lens selection identical to Ex.1
    # ... (same as Ex.1 from here)

    # LOG: also log Sigma change
    print(step, "d_fine", norm(delta_prime), "Lambda", diag(Lambda))
```

**Difference from Ex.1:** One extra block at top. You recompute $W$ periodically. If you *don't*, your heading will be wrong after the space rotates, even though $\mathbf{p}$ and $\mathbf{t}$ didn't move.

**Key check:** If $d_{fine}$ *increases* after you moved closer in Euclidean terms, that's drift, not a bug. Your metric changed.

---

### Example 3: Moving Points, Fixed Space

**Assumption:** $\Sigma$ fixed, ** $\mathbf{t}(t)$ moves** with velocity $\mathbf{v}_t$, $\mathbf{p}$ moves.
**Goal:** Intercept, not chase. Aim at predicted position.

```python
# INPUTS
p = [0,0,0,0,0]
t = [2.0, 1.90, 0.60, 1.0, 0.40]
v_t = [0.20, -0.10, 0.30, 0.05, -0.20]  # target velocity, constant
Sigma = fixed_covariance()
W, W_inv = compute_whitening(Sigma)

# PARAMETERS
s_max = 1.0  # max speed in whitened space
epsilon_prime = 0.15

for time in range(100):
    # --- 1. PREDICT INTERCEPT ---
    delta_now = t - p
    delta_now_prime = whiten(delta_now, W)
    d_now = norm(delta_now_prime)

    T_intercept = d_now / s_max  # estimated time to reach

    # predicted target
    t_pred = t + v_t * T_intercept

    # --- 2. HEADING TO PREDICTED POINT ---
    delta_pred = t_pred - p
    delta_pred_prime = whiten(delta_pred, W)

    # --- 3. LENS: COARSE INTERCEPT ---
    # We intentionally use coarse lens for intercept.
    # Trying to intercept in fine space is impossible if target
    # is moving fast in stiff direction.
    k_active = 2 if norm(project_top_k(delta_pred_prime, 2)) > 1.0 else 3

    delta_active = project_top_k(delta_pred_prime, k_active)
    for i in range(k_active):
        if abs(delta_active[i]) < epsilon_prime:
            delta_active[i] = 0

    d_active = norm(delta_active)
    if d_active < epsilon_prime:
        print("Coarse intercept achieved")
        # optionally switch to fine tracking
        break

    h_prime = delta_active / d_active
    step_prime = h_prime * 0.5 * d_active
    step_real = unwhiten(step_prime, W_inv)
    p = p + step_real

    # --- 4. TARGET MOVES (world update) ---
    t = t + v_t  # t moves independently

    print(time, "p", p, "t", t, "d_coarse", norm(project_top_k(delta_now_prime,2)))
```

**Difference from Ex.1:** You add the prediction block. Without it, you chase. With it, you intercept in coarse space.

**Key diagnostic:** Log $\Delta'$ per component over time. You will see $\mathbf{u}_2$ decay (catching up), $\mathbf{u}_4$ stay constant (offset), $\mathbf{u}_5$ grow (losing in stiff direction). That time series *is* the story.

---

### Example 4: Moving Points + Drifting Space (Combined)

**Assumption:** Both $\Sigma(t)$ and $\mathbf{t}(t)$ move.
**Goal:** Adaptive intercept.

This is just Ex.2 + Ex.3 stacked. The order matters:

```python
# INPUTS same as Ex.3, plus Sigma learning from Ex.2

for time in range(100):
    # --- A. LEARN GEOMETRY (from Ex.2) ---
    update_Sigma_from_history(p, history, alpha)
    if time % recompute_every == 0:
        W, W_inv = compute_whitening(Sigma)

    # --- B. PREDICT TARGET (from Ex.3) ---
    # Note: v_t must ALSO be whitened with CURRENT W
    # v_t in original coords is not enough
    v_t_prime = whiten(v_t, W)
    delta_now_prime = whiten(t - p, W)
    T_intercept = norm(delta_now_prime) / s_max
    t_pred = t + v_t * T_intercept

    # --- C. LENS + HEADING (from Ex.1) ---
    delta_pred_prime = whiten(t_pred - p, W)
    # ... lens selection, resolution gating, step ...

    # --- D. WORLD UPDATE ---
    p = p + step_real
    t = t + v_t
    # Sigma will drift externally here in real world,
    # you re-estimate it next loop from history
```

**Why order matters:** You must re-whiten $\mathbf{v}_t$ *after* you update $W$. If you use old $W$, your predicted intercept will be wrong in the stiff direction — the exact direction where error hurts most.

---

### How to Read the Four Together

| Example | $\Sigma$ | $\mathbf{t}$ | Core New Idea |
| --- | --- | --- | --- |
| **1. Static** | Fixed | Fixed | Lens: coarse → fine |
| **2. Drifting Space** | Changes | Fixed | Re-learn $W$, distance can increase while moving closer |
| **3. Moving Points** | Fixed | Moves | Predict intercept, coarse intercept only |
| **4. Combined** | Changes | Moves | Re-whiten velocity, then predict |

Same core loop in all four:

```
whiten -> lens -> gate by resolution -> heading -> unwhiten -> step
```

The only thing that changes is *what you update before you whiten*.

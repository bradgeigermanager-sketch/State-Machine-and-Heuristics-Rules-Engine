Let's build it as a real toolbox — one module you can import for all four examples, not four separate scripts.

Same core, plug in different behaviors.

### `nd_nav.py` — Modular Toolkit

```python
import numpy as np

# ============================================================
# 1. GEOMETRY: Whitening / Metric
# ============================================================

class Metric:
    """
    Holds Sigma, its eigendecomposition, and whitening matrices.
    Fixed for Ex.1 & 3, adaptive for Ex.2 & 4.
    """
    def __init__(self, Sigma, epsilon_prime=0.15):
        self.Sigma = np.array(Sigma, dtype=float)
        self.epsilon_prime = epsilon_prime
        self._recompute()

    def _recompute(self):
        # eigendecomposition, sorted descending by eigenvalue
        vals, vecs = np.linalg.eigh(self.Sigma)
        idx = np.argsort(vals)[::-1]
        self.Lambda = vals[idx]
        self.U = vecs[:, idx]  # columns = eigenvectors
        # Whitening: W = Lambda^{-1/2} * U^T
        # Guard against zero / tiny eigenvalues
        inv_sqrt = 1.0 / np.sqrt(np.maximum(self.Lambda, 1e-9))
        self.W = np.diag(inv_sqrt) @ self.U.T
        self.W_inv = self.U @ np.diag(np.sqrt(np.maximum(self.Lambda, 1e-9)))

    def whiten(self, delta):
        return self.W @ delta

    def unwhiten(self, delta_prime):
        return self.W_inv @ delta_prime

    def is_resolvable(self, k):
        # Can we actually move / measure in eigenvector k?
        # If Lambda is tiny, resolution in original space is tiny
        return self.Lambda[k] > 1e-6

    def update_from_history(self, history, alpha=0.02):
        """
        Adaptive Sigma (Ex.2 / Ex.4).
        history: list of recent p positions (original space)
        Only call if you actually moved.
        """
        if len(history) < 2:
            return
        hist = np.array(history)
        mean = hist.mean(axis=0)
        # exponential moving covariance
        diff = hist[-1] - mean
        new_Sigma = (1 - alpha) * self.Sigma + alpha * np.outer(diff, diff)
        self.Sigma = new_Sigma
        self._recompute()

# ============================================================
# 2. LENS: Coarse -> Fine
# ============================================================

class Lens:
    """
    Multi-resolution lens (C).
    Decides how many eigenvectors are active based on coarse distance.
    """
    def __init__(self, R_coarse=1.0, R_fine=0.5,
                 k_coarse=2, k_medium=3, k_fine=5,
                 step_coarse=0.5, step_medium=0.3, step_fine=0.1):
        self.R_coarse = R_coarse
        self.R_fine = R_fine
        self.k_coarse = k_coarse
        self.k_medium = k_medium
        self.k_fine = k_fine
        self.step_coarse = step_coarse
        self.step_medium = step_medium
        self.step_fine = step_fine

    def select(self, delta_prime):
        """
        Returns (k_active, step_fraction, d_coarse, d_active)
        """
        d_coarse = np.linalg.norm(delta_prime[:self.k_coarse])
        if d_coarse > self.R_coarse:
            k, frac = self.k_coarse, self.step_coarse
        elif d_coarse > self.R_fine:
            k, frac = self.k_medium, self.step_medium
        else:
            k, frac = self.k_fine, self.step_fine
        return k, frac, d_coarse

    def gate_by_resolution(self, delta_active, epsilon_prime):
        """
        Zero out components below resolution (per-dimension).
        Returns gated vector.
        """
        gated = delta_active.copy()
        gated[np.abs(gated) < epsilon_prime] = 0.0
        return gated

    def profile(self, delta_prime, k_active):
        """
        Per-dimension diagnosis: which components contribute?
        Returns normalized profile.
        """
        active = np.zeros_like(delta_prime)
        active[:k_active] = delta_prime[:k_active]
        total = np.linalg.norm(active)
        if total == 0:
            return active
        return np.abs(active) / total

# ============================================================
# 3. HEADING: Static, Intercept, Pursuit
# ============================================================

def heading_to(delta_prime, lens, metric):
    """
    Static heading (Ex.1). Returns step_prime, info dict.
    """
    k, frac, d_coarse = lens.select(delta_prime)
    delta_active = np.zeros_like(delta_prime)
    delta_active[:k] = delta_prime[:k]
    delta_active = lens.gate_by_resolution(delta_active, metric.epsilon_prime)

    d_active = np.linalg.norm(delta_active)
    if d_active == 0:
        return np.zeros_like(delta_prime), {"arrived": True, "d_coarse": d_coarse}

    h_prime = delta_active / d_active
    step_prime = h_prime * frac * d_active

    info = {
        "arrived": False,
        "k_active": k,
        "d_coarse": d_coarse,
        "d_active": d_active,
        "profile": lens.profile(delta_prime, k),
    }
    return step_prime, info

def heading_to_intercept(p, t, v_t, metric, lens, s_max=1.0):
    """
    Moving target intercept (Ex.3).
    Aim at t_pred, not t. Uses coarse lens for intercept.
    """
    delta_now_prime = metric.whiten(t - p)
    d_now = np.linalg.norm(delta_now_prime)
    T = d_now / max(s_max, 1e-9)

    # Predict
    t_pred = t + v_t * T
    delta_pred_prime = metric.whiten(t_pred - p)

    # For intercept, force coarse lens - do not chase fine space
    k = lens.k_coarse if np.linalg.norm(delta_pred_prime[:lens.k_coarse]) > lens.R_coarse else lens.k_medium
    frac = lens.step_coarse if k == lens.k_coarse else lens.step_medium

    delta_active = np.zeros_like(delta_pred_prime)
    delta_active[:k] = delta_pred_prime[:k]
    delta_active = lens.gate_by_resolution(delta_active, metric.epsilon_prime)

    d_active = np.linalg.norm(delta_active)
    if d_active == 0:
        return np.zeros_like(delta_pred_prime), {"arrived": True, "T": T}

    h_prime = delta_active / d_active
    step_prime = h_prime * frac * d_active

    info = {"arrived": False, "k_active": k, "d_active": d_active, "T": T, "t_pred": t_pred}
    return step_prime, info

def heading_with_inertia(p_prime, v_prime, target_prime, metric, lens,
                         a_max=0.6, v_max=1.0):
    """
    Both moving with inertia (Ex.4 pursuit).
    p_prime, v_prime, target_prime are in WHITENED space.
    Returns new v_prime, step_prime.
    Enforces reachable set: ||a|| <= a_max, ||v|| <= v_max
    """
    # Desired velocity: point toward target, limited by distance
    delta_prime = target_prime - p_prime
    d = np.linalg.norm(delta_prime)
    if d == 0:
        desired_v = np.zeros_like(delta_prime)
    else:
        # slow down as we get close - proportional control
        desired_speed = min(v_max, d * 0.5)
        desired_v = (delta_prime / d) * desired_speed

    # Required acceleration
    a_desired = desired_v - v_prime
    a_norm = np.linalg.norm(a_desired)
    if a_norm > a_max:
        a_desired = a_desired / a_norm * a_max

    v_new = v_prime + a_desired
    v_norm = np.linalg.norm(v_new)
    if v_norm > v_max:
        v_new = v_new / v_norm * v_max

    step_prime = v_new  # p'_{t+1} = p'_t + v'_new (dt=1)
    return v_new, step_prime

# ============================================================
# 4. RUNNERS: One function per example, all using same tools
# ============================================================

def run_static(p0, t, Sigma, steps=100, verbose=True):
    """Ex.1: Static points, fixed space"""
    metric = Metric(Sigma)
    lens = Lens()
    p = np.array(p0, dtype=float)
    t = np.array(t, dtype=float)

    for i in range(steps):
        delta_prime = metric.whiten(t - p)
        step_prime, info = heading_to(delta_prime, lens, metric)
        if info["arrived"]:
            break
        p = p + metric.unwhiten(step_prime)
        if verbose:
            print(f"[{i}] d_coarse={info['d_coarse']:.3f} d_active={info['d_active']:.3f} "
                  f"k={info['k_active']} profile={np.round(info['profile'],2)} p={np.round(p,2)}")
    return p

def run_drifting_space(p0, t, Sigma0, Sigma_drift_fn, steps=100):
    """Ex.2: Static points, drifting space"""
    metric = Metric(Sigma0)
    lens = Lens()
    p = np.array(p0, dtype=float)
    t = np.array(t, dtype=float)
    history = [p.copy()]

    for i in range(steps):
        # World drifts Sigma externally (for demo)
        metric.Sigma = Sigma_drift_fn(i, metric.Sigma)
        metric._recompute()

        # Optional: also learn from history
        # metric.update_from_history(history, alpha=0.02)

        delta_prime = metric.whiten(t - p)
        step_prime, info = heading_to(delta_prime, lens, metric)
        if info["arrived"]:
            break
        p = p + metric.unwhiten(step_prime)
        history.append(p.copy())
        print(f"[{i}] Lambda={np.round(metric.Lambda,3)} d_fine={np.linalg.norm(delta_prime):.3f} p={np.round(p,2)}")
    return p

def run_moving_target(p0, t0, v_t, Sigma, steps=20):
    """Ex.3: Moving target, fixed space, intercept"""
    metric = Metric(Sigma)
    lens = Lens()
    p = np.array(p0, dtype=float)
    t = np.array(t0, dtype=float)
    v_t = np.array(v_t, dtype=float)

    for i in range(steps):
        step_prime, info = heading_to_intercept(p, t, v_t, metric, lens)
        if info["arrived"]:
            print(f"[{i}] Intercepted coarse")
            break
        p = p + metric.unwhiten(step_prime)
        t = t + v_t  # target moves
        delta_now_prime = metric.whiten(t - p)
        print(f"[{i}] p={np.round(p,2)} t={np.round(t,2)} "
              f"d_coarse={np.linalg.norm(delta_now_prime[:2]):.3f} "
              f"d_fine={np.linalg.norm(delta_now_prime):.3f} T_pred={info['T']:.2f}")
    return p, t

def run_pursuit_with_inertia(p0, t0, v_t, Sigma, steps=20):
    """Ex.4 (from last turn): Both moving, inertia, reachable set"""
    metric = Metric(Sigma)
    lens = Lens()
    p = np.array(p0, dtype=float)
    t = np.array(t0, dtype=float)
    v_t = np.array(v_t, dtype=float)

    # Work in whitened space for dynamics
    p_prime = metric.whiten(p)
    v_prime = np.zeros(5)

    for i in range(steps):
        # Predict target in whitened space
        t_prime = metric.whiten(t)
        v_t_prime = metric.whiten(v_t)
        d_now = np.linalg.norm(t_prime - p_prime)
        T = d_now / 1.0
        t_pred_prime = t_prime + v_t_prime * T

        # Use coarse target for pursuit (top 2)
        target_coarse_prime = np.zeros(5)
        target_coarse_prime[:2] = t_pred_prime[:2]

        # Inertia-constrained heading
        v_prime, step_prime = heading_with_inertia(
            p_prime, v_prime, target_coarse_prime, metric, lens,
            a_max=0.6, v_max=1.0
        )
        p_prime = p_prime + step_prime
        p = metric.unwhiten(p_prime)
        t = t + v_t

        delta_prime = metric.whiten(t - p)
        d_coarse = np.linalg.norm(delta_prime[:2])
        d_fine = np.linalg.norm(delta_prime)
        print(f"[{i}] p'={np.round(p_prime,2)} v'={np.round(v_prime,2)} "
              f"d_coarse={d_coarse:.3f} d_fine={d_fine:.3f}")

        if d_coarse < 0.30:
            print("  -> Coarse capture held")
    return p, t
```

### How to use it — all 4 examples from one import

```python
import numpy as np
from nd_nav import run_static, run_moving_target, run_pursuit_with_inertia

Sigma0 = np.array([
    [1.0, 0.95, 0, 0, 0],
    [0.95, 1.0, 0, 0, 0],
    [0, 0, 1.0, 0, 0],
    [0, 0, 0, 0.25, 0],
    [0, 0, 0, 0, 4.0],
])

p0 = [0,0,0,0,0]
t0 = [2.0, 1.90, 0.60, 1.0, 0.40]
v_t = [0.20, -0.10, 0.30, 0.05, -0.20]

# Ex.1
print("=== EX 1: STATIC ===")
run_static(p0, t0, Sigma0, steps=10)

# Ex.3
print("\n=== EX 3: MOVING TARGET ===")
run_moving_target(p0, t0, v_t, Sigma0, steps=10)

# Ex.4
print("\n=== EX 4: PURSUIT WITH INERTIA ===")
run_pursuit_with_inertia(p0, t0, v_t, Sigma0, steps=10)
```

### What makes it modular

- **`Metric`** is the only place that knows about $\Sigma$. Swap fixed for adaptive by calling `update_from_history()`. The rest of the code doesn't care.
- **`Lens`** is the only place that knows about coarse/medium/fine. Change `R_coarse`, `k_coarse`, etc., and all examples change lens behavior together.
- **`heading_to` vs `heading_to_intercept` vs `heading_with_inertia`** are three interchangeable heading policies. They all take `delta_prime` and return `step_prime`. You can plug any policy into any runner.
- **All dynamics happen in whitened space.** `p_prime`, `v_prime` are whitened. You only un-whiten at the very end to get real coordinates. That's what makes acceleration limits spherical and simple.

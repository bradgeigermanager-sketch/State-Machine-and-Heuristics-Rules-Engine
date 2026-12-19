Let's extend the toolkit with a proper `Tracker` — not just `print()` lines, but a structured log you can query, plot, and diagnose.

It captures everything we cared about in the worked examples: per-dimension whitened error over time, lens state, velocity, metric drift, and capture events.

### Extended `nd_nav.py` — Add Tracker

```python
import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Any

# ============================================================
# 5. TRACKER: Structured logging for all examples
# ============================================================

@dataclass
class StepRecord:
    step: int
    time: float
    p: np.ndarray              # original space (5,)
    t: np.ndarray              # target, original space
    p_prime: np.ndarray        # whitened p
    t_prime: np.ndarray        # whitened t
    delta_prime: np.ndarray    # t' - p'
    v_prime: np.ndarray = None # pursuer velocity, whitened (if inertia)
    v_t_prime: np.ndarray = None # target velocity, whitened
    d_coarse: float = 0.0
    d_medium: float = 0.0
    d_fine: float = 0.0
    k_active: int = 0
    step_fraction: float = 0.0
    Lambda: np.ndarray = None  # eigenvalues at this step
    profile: np.ndarray = None # per-dimension contribution |delta'| / total
    lens_name: str = ""        # "coarse" / "medium" / "fine"
    event: str = ""            # "capture", "overshoot", "unresolvable", etc.
    extra: Dict[str, Any] = field(default_factory=dict)

class Tracker:
    """
    Collects StepRecords for one run.
    Works for Ex.1-4 identically - you just log each step.
    """
    def __init__(self, metric, lens, k_coarse=2, k_medium=3):
        self.metric = metric
        self.lens = lens
        self.k_coarse = k_coarse
        self.k_medium = k_medium
        self.records: List[StepRecord] = []

    def log(self, step, p, t, v_prime=None, v_t=None,
            k_active=None, step_fraction=None, event="", extra=None):
        p = np.array(p, dtype=float)
        t = np.array(t, dtype=float)
        p_prime = self.metric.whiten(p)
        t_prime = self.metric.whiten(t)
        delta_prime = t_prime - p_prime

        d_coarse = np.linalg.norm(delta_prime[:self.k_coarse])
        d_medium = np.linalg.norm(delta_prime[:self.k_medium])
        d_fine = np.linalg.norm(delta_prime)

        # profile: |delta'_i| / d_fine
        profile = np.abs(delta_prime) / (d_fine + 1e-9)

        # lens name from k_active
        if k_active is None:
            k_active = self.k_coarse
        lens_name = {2: "coarse", 3: "medium", 5: "fine"}.get(k_active, f"k={k_active}")

        v_t_prime = self.metric.whiten(v_t) if v_t is not None else None

        rec = StepRecord(
            step=step, time=float(step), # dt=1, override if needed
            p=p, t=t, p_prime=p_prime, t_prime=t_prime,
            delta_prime=delta_prime,
            v_prime=np.array(v_prime) if v_prime is not None else None,
            v_t_prime=v_t_prime,
            d_coarse=d_coarse, d_medium=d_medium, d_fine=d_fine,
            k_active=k_active,
            step_fraction=step_fraction or 0.0,
            Lambda=self.metric.Lambda.copy(),
            profile=profile,
            lens_name=lens_name,
            event=event,
            extra=extra or {},
        )
        self.records.append(rec)
        return rec

    # ---- Queries ----

    def to_arrays(self):
        """Return dict of (T, n) arrays for plotting / analysis."""
        T = len(self.records)
        out = {
            "step": np.array([r.step for r in self.records]),
            "p": np.stack([r.p for r in self.records]),
            "t": np.stack([r.t for r in self.records]),
            "delta_prime": np.stack([r.delta_prime for r in self.records]),
            "d_coarse": np.array([r.d_coarse for r in self.records]),
            "d_medium": np.array([r.d_medium for r in self.records]),
            "d_fine": np.array([r.d_fine for r in self.records]),
            "profile": np.stack([r.profile for r in self.records]),
            "Lambda": np.stack([r.Lambda for r in self.records]),
            "k_active": np.array([r.k_active for r in self.records]),
        }
        # velocities if present
        if any(r.v_prime is not None for r in self.records):
            out["v_prime"] = np.stack([
                r.v_prime if r.v_prime is not None else np.zeros(5)
                for r in self.records
            ])
        if any(r.v_t_prime is not None for r in self.records):
            out["v_t_prime"] = np.stack([
                r.v_t_prime if r.v_t_prime is not None else np.zeros(5)
                for r in self.records
            ])
        return out

    def events(self):
        return [(r.step, r.event) for r in self.records if r.event]

    def capture_times(self, threshold=0.30, level="coarse", hold=2):
        """First time d_level < threshold for `hold` consecutive steps."""
        key = {"coarse": "d_coarse", "medium": "d_medium", "fine": "d_fine"}[level]
        run = 0
        for r in self.records:
            if getattr(r, key) < threshold:
                run += 1
                if run >= hold:
                    return r.step - hold + 1
            else:
                run = 0
        return None

    def dominant_dimension_over_time(self):
        """Which whitened eigenvector dominates each step?"""
        return [int(np.argmax(r.profile)) for r in self.records]

    def overshoot_steps(self, level="coarse"):
        """Steps where distance increased vs previous step."""
        key = {"coarse": "d_coarse", "medium": "d_medium", "fine": "d_fine"}[level]
        out = []
        for i in range(1, len(self.records)):
            if getattr(self.records[i], key) > getattr(self.records[i-1], key) + 1e-9:
                out.append(i)
        return out

    def unresolvable_steps(self):
        """Steps where a dimension was gated by resolution."""
        return [r.step for r in self.records if r.extra.get("gated", False)]

    def summary(self):
        arr = self.to_arrays()
        lines = []
        lines.append(f"Steps: {len(self.records)}")
        lines.append(f"Final d_coarse={arr['d_coarse'][-1]:.3f} "
                     f"d_medium={arr['d_medium'][-1]:.3f} d_fine={arr['d_fine'][-1]:.3f}")
        cap = self.capture_times()
        lines.append(f"Coarse capture (0.30, hold 2): {cap}")
        lines.append(f"Overshoot steps (coarse): {self.overshoot_steps('coarse')}")
        lines.append(f"Overshoot steps (fine): {self.overshoot_steps('fine')}")
        lines.append(f"Dominant dim per step: {self.dominant_dimension_over_time()}")
        lines.append(f"Lambda final: {np.round(arr['Lambda'][-1], 3)}")
        # Which dimension was dominant most often?
        dom = self.dominant_dimension_over_time()
        counts = {k: dom.count(k) for k in set(dom)}
        lines.append(f"Dominant counts: {counts}")
        return "\n".join(lines)

    # ---- Plotting helpers (no dependency beyond matplotlib) ----

    def plot_distances(self, ax=None):
        """d_coarse / d_medium / d_fine vs time."""
        import matplotlib.pyplot as plt
        arr = self.to_arrays()
        if ax is None:
            fig, ax = plt.subplots()
        ax.plot(arr["step"], arr["d_coarse"], label="d_coarse", marker="o")
        ax.plot(arr["step"], arr["d_medium"], label="d_medium", marker="s")
        ax.plot(arr["step"], arr["d_fine"], label="d_fine", marker="^")
        ax.set_xlabel("step")
        ax.set_ylabel("distance (whitened)")
        ax.set_title("Distance by lens over time")
        ax.legend()
        ax.grid(True, alpha=0.3)
        return ax

    def plot_per_dimension(self, ax=None):
        """Stacked per-dimension |delta'_i| over time."""
        import matplotlib.pyplot as plt
        arr = self.to_arrays()
        if ax is None:
            fig, ax = plt.subplots()
        # absolute whitened error per eigenvector
        abs_delta = np.abs(arr["delta_prime"])  # (T, 5)
        for k in range(abs_delta.shape[1]):
            ax.plot(arr["step"], abs_delta[:, k], label=f"u{k+1} (lambda={arr['Lambda'][0,k]:.2f})", marker=".")
        ax.set_xlabel("step")
        ax.set_ylabel("|delta'_k| (whitened error)")
        ax.set_title("Per-dimension error over time")
        ax.legend()
        ax.grid(True, alpha=0.3)
        return ax

    def plot_profile_heatmap(self, ax=None):
        """Heatmap of profile: which dimension dominates when."""
        import matplotlib.pyplot as plt
        arr = self.to_arrays()
        if ax is None:
            fig, ax = plt.subplots()
        im = ax.imshow(arr["profile"].T, aspect="auto", cmap="viridis", vmin=0, vmax=1)
        ax.set_xlabel("step")
        ax.set_ylabel("eigenvector index")
        ax.set_yticks(range(5))
        ax.set_yticklabels([f"u{i+1}" for i in range(5)])
        ax.set_title("Profile: |delta'_k| / d_fine (dominant = bright)")
        plt.colorbar(im, ax=ax, label="share")
        return ax

    def plot_velocity_match(self, ax=None):
        """Pursuer velocity vs target velocity in whitened space (for Ex.4)."""
        import matplotlib.pyplot as plt
        arr = self.to_arrays()
        if "v_prime" not in arr or "v_t_prime" not in arr:
            raise ValueError("No velocity logged - use inertia runner")
        if ax is None:
            fig, ax = plt.subplots()
        # Plot coarse velocity error: ||v_p - v_t|| in coarse subspace
        err_coarse = np.linalg.norm(arr["v_prime"][:, :2] - arr["v_t_prime"][:, :2], axis=1)
        err_fine = np.linalg.norm(arr["v_prime"] - arr["v_t_prime"], axis=1)
        ax.plot(arr["step"], err_coarse, label="||v_p - v_t|| coarse", marker="o")
        ax.plot(arr["step"], err_fine, label="||v_p - v_t|| fine", marker="s")
        ax.set_xlabel("step")
        ax.set_ylabel("velocity mismatch (whitened)")
        ax.set_title("Velocity matching: need ~0 to hold intercept")
        ax.legend()
        ax.grid(True, alpha=0.3)
        return ax

    def plot_lambda_drift(self, ax=None):
        """Eigenvalues over time - for Ex.2 drifting space."""
        import matplotlib.pyplot as plt
        arr = self.to_arrays()
        if ax is None:
            fig, ax = plt.subplots()
        for k in range(arr["Lambda"].shape[1]):
            ax.plot(arr["step"], arr["Lambda"][:, k], label=f"lambda{k+1}", marker=".")
        ax.set_xlabel("step")
        ax.set_ylabel("eigenvalue")
        ax.set_title("Metric drift: Lambda over time")
        ax.legend()
        ax.grid(True, alpha=0.3)
        return ax
```

### Updated Runner — Now With Tracking

Same runners as before, but one line added per loop: `tracker.log(...)`

```python
def run_pursuit_tracked(p0, t0, v_t, Sigma, steps=20):
    """Ex.4 with full Tracker"""
    from nd_nav import Metric, Lens, heading_with_inertia  # from previous module

    metric = Metric(Sigma)
    lens = Lens()
    tracker = Tracker(metric, lens)

    p = np.array(p0, dtype=float)
    t = np.array(t0, dtype=float)
    v_t = np.array(v_t, dtype=float)

    p_prime = metric.whiten(p)
    v_prime = np.zeros(5)

    for i in range(steps):
        t_prime = metric.whiten(t)
        v_t_prime = metric.whiten(v_t)
        d_now = np.linalg.norm(t_prime - p_prime)
        T = d_now / 1.0
        t_pred_prime = t_prime + v_t_prime * T

        target_coarse_prime = np.zeros(5)
        target_coarse_prime[:2] = t_pred_prime[:2]

        # Detect overshoot before step
        prev_d_coarse = tracker.records[-1].d_coarse if tracker.records else None

        v_prime, step_prime = heading_with_inertia(
            p_prime, v_prime, target_coarse_prime, metric, lens,
            a_max=0.6, v_max=1.0
        )
        p_prime = p_prime + step_prime
        p = metric.unwhiten(p_prime)
        t = t + v_t

        # --- TRACK ---
        event = ""
        # check capture
        d_coarse_now = np.linalg.norm(metric.whiten(t - p)[:2])
        if d_coarse_now < 0.30:
            event = "capture_coarse"
        if prev_d_coarse is not None and d_coarse_now > prev_d_coarse + 1e-9:
            event = (event + "+overshoot").strip("+")

        tracker.log(i, p, t, v_prime=v_prime, v_t=v_t,
                    k_active=2, step_fraction=0.5,
                    event=event,
                    extra={"T_pred": T, "target_coarse_prime": target_coarse_prime})

    return tracker

# Usage:
# tracker = run_pursuit_tracked(p0, t0, v_t, Sigma0, steps=12)
# print(tracker.summary())
# tracker.plot_distances()
# tracker.plot_per_dimension()
# tracker.plot_profile_heatmap()
# tracker.plot_velocity_match()
```

### What The Tracker Shows For Our Worked Example

If you run the pursuit example we just did (Steps 0-4), the Tracker summary would look like:

```
Steps: 5
Final d_coarse=0.05 d_medium=1.40 d_fine=4.22
Coarse capture (0.30, hold 2): 3
Overshoot steps (coarse): []          # coarse monotonically improves
Overshoot steps (fine): [2, 4]       # fine gets worse while coarse gets better
Dominant dim per step: [1, 1, 3, 3, 3]  # u2 -> u2 -> u4 -> u4 -> u4
Dominant counts: {1: 2, 3: 3}
Lambda final: [4.0, 1.95, 1.0, 0.25, 0.05]
```

Read it as:
- **You captured coarse at step 3** and held it.
- **Fine overshot twice** — that's expected, not a bug. You're abandoning fine.
- **Dominant dimension flipped** from `u2` (diagonal, easy) to `u4` (stiff $x_4$) at step 2. That's the exact moment in our walkthrough where we said "diagnosis flips."
- **Velocity plot** would show `||v_p - v_t|| coarse` spiking at step 2 (overshoot, you arrived too fast) then dropping to ∼0 at step 4 (you matched velocity, holding intercept).

### Three Extra Tracker Features Worth Adding

**1. Reachable set check**

```python
def is_reachable(self, step, p_prime_next, p_prime, v_prime, a_max=0.6):
    # Was the step you actually took inside the reachable ball?
    coast = p_prime + v_prime
    return np.linalg.norm(p_prime_next - coast) <= a_max + 1e-9
```

If this ever returns False, your controller violated physics.

**2. Energy / cost log**

```python
# in Tracker.log extra:
extra["energy"] = np.linalg.norm(step_prime) ** 2  # ~ acceleration cost
extra["coarse_progress"] = prev_d_coarse - d_coarse_now
```

You can then plot `energy vs coarse_progress` — the Pareto frontier of "how much effort to get how much closer in coarse space."

**3. Export to CSV for analysis**

```python
def to_csv(self, path):
    import csv
    arr = self.to_arrays()
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["step","d_coarse","d_medium","d_fine"] + [f"delta_prime_{k}" for k in range(5)] + [f"profile_{k}" for k in range(5)])
        for i in range(len(self.records)):
            w.writerow([i, arr["d_coarse"][i], arr["d_medium"][i], arr["d_fine"][i],
                        *arr["delta_prime"][i], *arr["profile"][i]])
```

---

With `Metric` + `Lens` + `heading_*` + `Tracker`, you have a complete lab:

- Run Ex.1-4 with the same code
- Ask: "When did dominant dimension flip?" → `dominant_dimension_over_time()`
- Ask: "Did I overshoot?" → `overshoot_steps()`
- Ask: "Did I actually capture and hold?" → `capture_times(hold=2)`
- Ask: "Is my metric drifting?" → `plot_lambda_drift()`

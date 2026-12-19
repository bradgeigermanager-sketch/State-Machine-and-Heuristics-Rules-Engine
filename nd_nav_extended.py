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

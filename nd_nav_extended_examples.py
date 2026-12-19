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

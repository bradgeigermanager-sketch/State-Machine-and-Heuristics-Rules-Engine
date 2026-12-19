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

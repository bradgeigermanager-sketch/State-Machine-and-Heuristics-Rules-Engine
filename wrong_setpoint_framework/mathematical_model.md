# Mathematical Model

## Local regulation versus overall performance
Let x(t) be system state, y(t)=h(x(t)) measured output, r(t) active setpoint, u(t) control action, d(t) disturbance, and θ(t) controller/plant parameters.

A controller may minimize local tracking cost:

`e(t)=r(t)-y(t)`

`J_local=∫[e(t)^T Q e(t)+u(t)^T R u(t)]dt`

The overall goal requires a distinct evaluation:

`J_goal=∫[D(x(t),G)+λ Risk(x(t))+μ Cost(u(t))+ν Uncertainty(t)]dt`

where G is the independently defined goal. The central warning is:

**A decrease in local tracking error does not imply an improvement in overall goal performance.**

A controller can reduce tracking error while increasing risk, exhausting reserves, masking damage, or stabilizing an unacceptable state.

## Hard constraints
Represent non-negotiable requirements as gᵢ(x(t),u(t),d(t)) ≤ 0 over the required operating interval. A weighted objective must not conceal a hard-constraint violation. Use explicit safety guards or constrained optimization.

## Dynamic target and parameter drift
Allow r and θ to change over time. A change is not automatically wrong; it is suspect when its authority, evidence, direction, or relationship to the goal is invalid or untraceable. Track target value, units, source, authority, change history, reason, evidence, validation date, and review triggers.

## Hidden compensation
A measured output may remain near nominal while internal condition worsens. Monitor relevant internal state, reserves, resource consumption, maintenance burden, and dependence on compensatory action—not only the regulated output.

## Attractors and hysteresis
A stable equilibrium is not necessarily desirable. Define an independently validated safe set S_safe. A stable equilibrium outside it is a candidate pathological attractor, not automatically a proven one.

Hysteresis means the resulting state depends on the path taken; removing a disturbance may not restore the earlier regime. Recovery requires tests of state, parameters, reserves, and transition behavior.

## Comparative evaluation
For each intervention compare baseline, predicted and observed outcomes; uncertainty; short- and long-horizon effects; constraint violations; and effects on connected systems and stakeholders. Do not invent domain weights or thresholds.

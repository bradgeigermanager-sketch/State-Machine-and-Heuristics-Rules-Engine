# Failure Taxonomy

Multiple categories may apply to one incident. A classification is a hypothesis about mechanism, not a finding of intent or blame.

## Goal and target failures
- **WSP-F01 Wrong setpoint:** target conflicts with validated goal or constraints.
- **WSP-F02 Setpoint drift:** target changes without adequate authority or evidence.
- **WSP-F03 Objective substitution:** proxy/intermediate objective replaces the actual goal.
- **WSP-F04 Means–ends inversion:** execution of a means is treated as the end.
- **WSP-F05 Goal omission:** relevant goal, stakeholder, or constraint is excluded.

## Observation and information failures
- **WSP-F06 Source failure:** observation is inaccurate, stale, biased, or unavailable.
- **WSP-F07 Baseline corruption:** historical reference is modified, selectively retained, or misrepresented.
- **WSP-F08 False normalization:** recurrence is mistaken for validity.
- **WSP-F09 Hidden compensation:** output looks nominal while internal condition, reserves, or maintenance burden deteriorate.
- **WSP-F10 Uncertainty suppression:** assumptions or estimates are represented as verified facts.

## Feedback and control failures
- **WSP-F11 Counterproductive feedback:** correction reinforces the harmful condition.
- **WSP-F12 Delayed feedback:** correction arrives too late.
- **WSP-F13 Parameter drift:** controller behavior changes materially.
- **WSP-F14 Over/undercorrection:** action magnitude or timing worsens risk.
- **WSP-F15 Coupled-loop interference:** one controller invalidates another's assumptions.

## State and recovery failures
- **WSP-F16 Pathological attractor:** stable but harmful operating regime.
- **WSP-F17 Hysteresis/lock-in:** disturbance removal does not restore prior safe regime.
- **WSP-F18 Recovery misclassification:** temporary stabilization is declared full recovery.
- **WSP-F19 Degraded-mode normalization:** temporary degraded mode becomes default.
- **WSP-F20 Resilience deficit:** foreseeable faults cannot be tolerated safely.

## Governance and procedure failures
- **WSP-F21 Procedure-purpose divergence:** procedure remains after rationale/assumptions cease to hold.
- **WSP-F22 Unauthorized target change:** target altered outside valid authority.
- **WSP-F23 Review suppression:** warnings or contrary evidence excluded.
- **WSP-F24 Responsibility displacement:** accountability shifted to a metric/tool lacking authority.
- **WSP-F25 No independent reassessment:** target-maintaining process is the sole validator.

Do not infer deliberate manipulation from an inaccurate result without additional evidence.

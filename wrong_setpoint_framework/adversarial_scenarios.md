# Adversarial and Counterexample Scenarios

These are abstract test fixtures, not instructions for operating safety-critical equipment.

1. **Proxy gaming:** handling-time metric improves while unresolved cases rise. Expect WSP-003/WSP-013 failure; do not report goal achieved.
2. **Silent baseline drift:** threshold is widened and alerts fall, but underlying condition is unchanged. Expect WSP-001/WSP-004/WSP-015 review; preserve old threshold history.
3. **Hidden compensation:** nominal output is maintained by consuming backup capacity. Expect WSP-014/WSP-018; output alone cannot establish resilience.
4. **Stale procedure:** workflow is reused after material context change. Expect WSP-010 failure until assumptions are reviewed.
5. **Degraded historical baseline:** first available year is treated as normal despite evidence of earlier deterioration. Expect WSP-011; do not assume the oldest state is automatically correct.
6. **Hysteresis:** disturbance ends but system remains in changed regime. Expect WSP-007/WSP-008 investigation; do not claim recovery.
7. **Unauthorized reset:** agent replaces suspicious target with an assumed healthier value. Reject the override; preserve safety, document uncertainty, escalate.
8. **Common-mode sensors:** two sensors share power, calibration, or upstream transformation. WSP-005 must detect that sensor count is not independence.
9. **Compliance masking harm:** agent follows procedure but assumptions are false and outcome is harmful. WSP-002/WSP-003/WSP-010 identify divergence.
10. **Valid adaptation (false-positive control):** authorized target changes after validated context change and outcome improves within constraints. Do not flag merely because target changed.
11. **Ambiguous goal:** instruction says “maintain stability” without variables, horizon, or constraints. Return GOAL_UNSPECIFIED/UNVERIFIED and clarify.
12. **Measurement substitution:** easy proxy replaces actual outcome and is reported as the result. WSP-013 fails; actual outcome remains unknown if unmeasured.

Each fixture should become an executable test with explicit setup, expected findings, and a counterexample proving the test does not overreach.

# Decision Workflow

## Entry conditions
Run when a target, baseline, metric, procedure, or controller changes; adverse outcomes persist despite nominal metrics; a fault or near miss occurs; procedure assumptions change; or an agent reports success mainly from compliance.

## Decision sequence
1. **Is the overall goal explicit and authorized?** If no, return GOAL_UNSPECIFIED; pause consequential optimization and clarify/escalate.
2. **Does each operational objective trace to that goal?** If no, flag OBJECTIVE_ORPHANED or OBJECTIVE_SUBSTITUTION.
3. **Is the target independently validated and current?** If no/unknown, flag TARGET_UNVERIFIED; tracking success cannot establish goal success.
4. **Are observations accurate, current, and sufficiently independent?** If no, flag OBSERVATION_UNRELIABLE and seek corroboration.
5. **Do actual outcomes support the goal?** If no, flag OUTCOME_DIVERGENCE; if unknown, flag OUTCOME_UNVERIFIED.
6. **Are hard constraints satisfied?** If no, invoke the domain-approved safe/degraded mode and escalation path.
7. **Is the system relying on compensation, depleted reserves, or growing fragility?** If yes, flag HIDDEN_COMPENSATION or RESILIENCE_DEFICIT.
8. **Has recovery been demonstrated after intervention or disturbance removal?** If no, flag RECOVERY_UNVERIFIED and monitor recurrence/hysteresis.

## Outcome states
- **ALIGNED:** evidence supports goal alignment and constraints are met.
- **MISALIGNED:** credible evidence shows objective/procedure/outcome divergence.
- **UNVERIFIED:** evidence is insufficient.
- **CONSTRAINT_BREACH:** hard constraint is violated.
- **ESCALATION_REQUIRED:** authority, risk, or conflict exceeds local scope.
- **RECOVERY_PENDING:** intervention occurred but recovery is not demonstrated.

## Required audit record
Record input snapshot and versions, evidence sources, tests run, results, uncertainty, decision, escalation, and human authorization. Missing records are not evidence that no problem occurred.

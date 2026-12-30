# State Transitions, Degraded Operation, and Recovery

## Review states
UNASSESSED, ALIGNED, WATCH, UNVERIFIED, MISALIGNED, DEGRADED_SAFE_MODE, ESCALATION_REQUIRED, RECOVERY_PENDING, RECOVERED_VERIFIED.

## Transition rules

| From | Trigger | To | Guard |
|---|---|---|---|
| UNASSESSED | Evidence available | WATCH | Initial checks begin |
| WATCH | Required tests pass | ALIGNED | Goal, target, observations, outcomes, constraints verified |
| WATCH | Evidence missing/contradictory | UNVERIFIED | No unsupported success claim |
| WATCH | Credible goal divergence | MISALIGNED | Evidence and severity recorded |
| Any active state | Hard constraint breach | DEGRADED_SAFE_MODE | Domain-approved safe-mode action only |
| MISALIGNED | Scope/authority exceeded | ESCALATION_REQUIRED | Preserve evidence and safe state |
| MISALIGNED | Authorized correction begins | RECOVERY_PENDING | Intervention and criteria recorded |
| RECOVERY_PENDING | Criteria pass over required window | RECOVERED_VERIFIED | Independent evidence required |
| RECOVERY_PENDING | Recurrence or failed criteria | MISALIGNED | Reopen investigation |
| RECOVERED_VERIFIED | Review expires or material change | WATCH | Revalidation required |

A status cannot become more favorable merely because a warning disappears, a metric is redefined, or an observation source is removed.

## Degraded-mode requirements
Define entry conditions, permitted/prohibited actions, operating limits, reserve assumptions, monitoring cadence, responsible authority, repair/exit conditions, maximum review interval, and escalation triggers. A degraded mode is not a new normal; persistence requires explicit reauthorization and reassessment.

## Recovery is a separate claim
Recovery is not equivalent to removing the initiating disturbance, returning one output to nominal, cessation of alarms, resuming ordinary procedure, or absence of a new incident during a short interval.

Recovery requires predeclared criteria covering relevant state variables, internal reserves, controller parameters, residual risk, and outcomes over an appropriate time window.

## Hysteresis and audit events
Where multiple stable regimes are possible, test whether validated conditions restore the intended safe regime. Record TargetChanged, BaselineChanged, ProcedureRevised, ObservationInvalidated, ConstraintBreached, SafeModeEntered, InterventionAuthorized, RecoveryAssessed, and RecoveryVerified as append-only events with timestamp, actor, evidence references, and prior/new version identifiers.

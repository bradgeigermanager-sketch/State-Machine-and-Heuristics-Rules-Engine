# Wellbeing reassessment workflow integration

## Purpose

This adapter converts a policy evaluator result into auditable events in the universal `WorkflowRegistry`. It does not create clinical judgments or alter the generic workflow instance state.

## Event lifecycle

1. `REASSESSMENT_TRIGGERED`: records policy and assessment references, trigger reasons, assigned owner, due timestamp, source references, and an explicit `clinical_disposition: NONE`.
2. `REASSESSMENT_ACKNOWLEDGED`: only the recorded owner can acknowledge the task.
3. `REASSESSMENT_OUTCOME_RECORDED`: requires acknowledgment and a controlled outcome vocabulary. A completed outcome requires a review-note or evidence reference. An outcome is an administrative record, not an automated clinical finding.
4. `REASSESSMENT_ESCALATED`: explicitly recorded by an actor after the due time, with recipient and reason. The adapter never sends notifications or escalates automatically.
5. `status()`: derives OPEN, ACKNOWLEDGED, OVERDUE, ESCALATED, or OUTCOME_RECORDED from the immutable event history and caller-supplied evaluation time.

## Accountability and limits

- Every event uses the registry's append-only event stream, sequence, correlation/causation fields, policy and definition versions, and hash chain.
- Assignment is recorded, not authenticated. The host must authenticate actors and authorize calls; the adapter only checks the actor reference equals the assigned owner.
- Deadlines are supplied by the caller and must follow trigger creation. No universal deadlines are assumed.
- Overdue status is computed; it does not mutate records or silently escalate.
- Escalation is an explicit event, not a message delivery. Notification, delivery confirmation, and retry semantics are outside this adapter.
- Outcomes preserve `DECLINED`, `UNABLE_TO_COMPLETE`, `NOT_APPLICABLE`, and `INCONCLUSIVE` as distinct states. None is treated as completion or non-compliance.
- This integration does not change the workflow instance state, close the underlying workflow, determine urgency, diagnose, score risk, recommend treatment, or establish clinical truth.

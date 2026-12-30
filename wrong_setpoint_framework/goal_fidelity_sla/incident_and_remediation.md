# SLA Incidents, Severity, and Remediation
Version 0.1.0 — draft

## Incident classes
- S1 — semantic omission: material qualifier, actor, constraint, or affected party lost.
- S2 — interpretation drift: a tentative reading becomes treated as authoritative without review.
- S3 — proxy capture: metric or procedure completion substitutes for the intended outcome.
- S4 — constraint violation: plan conflicts with a prohibition, safety boundary, or authorization.
- S5 — feedback inversion: system reinforces a harmful or goal-divergent state.
- S6 — evidence/provenance failure: source, version, observation quality, or audit trail cannot be reconstructed.
- S7 — correction propagation failure: updated goal or evidence does not reach dependent plans and procedures.
- S8 — linguistic overreach: simplified lexical or formal representation is treated as complete despite contextual or pragmatic uncertainty.

Severity depends on actual or plausible impact, reversibility, exposure, affected parties, and whether the system acted or merely suggested. Do not infer severity from model confidence alone.

## Required incident record
Record incident ID, time, affected system/model/version, source and goal references, interpretation versions, affected objectives/procedures/setpoints, detected failure mode, actual and plausible impact, evidence, uncertainty, containment action and authority, notification/escalation, correction, downstream propagation, independent verification, and lessons.

## Response lifecycle
1. Detect and preserve evidence.
2. Contain within authorized controls; do not invent a new operational target.
3. Notify the accountable owner and affected parties as required.
4. Determine whether the source goal, interpretation, operational objective, procedure, measurement, or feedback loop failed.
5. Identify immediate and systemic causes without assuming intent.
6. Correct the faulty layer and all dependent artifacts.
7. Independently verify semantic fidelity, constraints, and outcomes.
8. Record residual risk and re-open SLA review where needed.

## Remedies and service credits
A profile may define corrective action deadlines, independent review, reprocessing, notification, rollback, or service credits. Remedies must not incentivize suppressing reports, downgrading severity, narrowing scope, or rushing unsafe closure. Safety and rights-impacting incidents cannot be remedied solely by a financial credit.

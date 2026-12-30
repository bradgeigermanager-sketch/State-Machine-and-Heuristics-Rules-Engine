# Goal–Objective–Procedure–Outcome Relationship

## Canonical chain
OverallGoal → OperationalObjective → Setpoint/Baseline → Procedure → Action → Observation → ActualOutcome.

Every relationship requires evidence and an accountable authority. A chain is not valid merely because each element exists.

| Element | Validation question |
|---|---|
| Overall goal | What end is sought, by whose authority, under what constraints? |
| Operational objective | How does this measurable target advance the goal? |
| Setpoint/baseline | What evidence validates this reference and its current use? |
| Procedure | Do its assumptions and actions still support the objective? |
| Action | What actually occurred, including deviations? |
| Observation | Is the report accurate, current, independent, and uncertainty-aware? |
| Actual outcome | Did the real-world result advance the goal without violating constraints? |

## Separate status dimensions
Maintain distinct fields for:
- execution status: whether the procedure was followed;
- objective status: whether the operational objective was achieved;
- goal status: whether the overall goal advanced;
- constraint status: whether hard constraints remained satisfied;
- evidence status: whether observations are reliable enough.

Never collapse these into one success flag:

- Procedure compliant does not imply goal achieved.
- Local metric improved does not imply overall outcome improved.
- Stable state does not imply safe state.

## Relationship metadata
Each objective, target, and procedure should record:
- parent goal/objective identifiers;
- supports relationship and rationale;
- authorizing authority and approval reference;
- evidence and assumptions;
- constraints;
- validity dates and review triggers;
- version and provenance history.

An objective without a valid parent relationship is orphaned. A procedure whose parent objective is invalid is potentially counterproductive even when correctly executed.

## Change and substitution controls
When an objective, baseline, procedure, metric, or source changes:
1. Preserve the prior version and provenance.
2. Record the exact change and authorizing source.
3. Identify downstream dependencies.
4. Re-evaluate the parent-goal relationship.
5. Test whether apparent improvement reflects changed measurement rather than changed reality.
6. Keep old and revised results distinguishable.

A proxy must be explicitly labeled as a proxy, with evidence of predictive validity and conditions under which it ceases to be acceptable.

## Conflicts and authority
Do not silently resolve conflicting goals by choosing the easiest one to measure. Record competing requirements, authority, affected parties, risks, unknowns, and escalation path. Hard safety/legal constraints must not be hidden inside an ordinary weighted score.

## Minimum record example
~~~yaml
id: objective.example
kind: operational_objective
statement: "Maintain the monitored variable within validated safe limits"
parent_goal_ids: [goal.survivability]
setpoint:
  value: null
  unit: null
  source: approved_domain_standard
  validated_at: null
procedure_ids: [procedure.monitor_and_correct]
authority:
  owner: null
  approval_reference: null
evidence:
  sources: []
  confidence: unknown
  limitations: []
constraints: [constraint.safety_envelope]
validity:
  valid_from: null
  review_due: null
  review_triggers: [sensor_change, incident, drift, adverse_outcome]
status: proposed
~~~
Null fields are intentional; implementations must not invent domain values or authorities.

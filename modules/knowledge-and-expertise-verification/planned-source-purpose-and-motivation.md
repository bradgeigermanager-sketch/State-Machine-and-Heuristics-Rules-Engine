# Planned Source Purpose, Instrumental Reasons, and Motivation

## Governing principle

A plan to obtain, copy, preserve, inspect, verify, or refer to a source should be understood in relation to the useful purpose the planner is trying to accomplish. The planned source action is not an isolated administrative event: it is ordinarily a proposed means toward some end.

The model therefore records a traceable chain:

1. **Underlying purpose:** the work, decision, activity, or outcome the planner is trying to accomplish.
2. **Source-related reason:** why this particular source, source class, or version is expected to help with that purpose.
3. **Acquisition/verification reason:** why obtaining, copying, preserving, inspecting, or verifying it is an appropriate step toward making the source useful and safe to rely upon.
4. **Actual use or reliance:** whether and how the source was in fact consulted, incorporated, or relied upon.
5. **Contribution and outcome:** what the source changed, enabled, prevented, or improved, if anything.

The first three links describe the prospective instrumental rationale. The last two require separate evidence of what happened.

## What a plan can support

A deliberate, contemporaneous plan that connects a source action to a work purpose may support a bounded inference that the planner considered the source potentially useful for that purpose. For example, a plan to obtain and verify a controlling policy before deciding eligibility may indicate that the planner considered the policy relevant to accurate application of the criteria.

The strength of that inference depends on the record:
- a bare task such as "download document" establishes little about purpose;
- a recorded source candidate and linked work item establish a prospective relationship;
- an articulated reason for the source and for verification makes the instrumental rationale clearer;
- contemporaneous evidence connecting the action to the intended purpose strengthens the inference;
- later explanations must be marked as later explanations, not silently represented as the original motivation.

## Keep motivation distinct from objective usefulness

The record must distinguish:
- **objective usefulness:** whether the source actually was relevant or useful;
- **anticipated usefulness:** whether the planner expected it might help;
- **recorded rationale:** the reason documented in the plan;
- **purpose linkage:** evidence that the source action was connected to the underlying work purpose;
- **personal motivation:** the planner's actual mental reason, which may require direct or otherwise reliable evidence;
- **actual reliance:** whether the source was consulted or relied upon;
- **realized contribution:** what the source actually changed or enabled;
- **outcome:** whether the work product or decision improved.

A plan is evidence of a planned action and, when sufficiently specific, may be evidence of anticipated instrumental value. It is not conclusive proof of a person's private mental state, exact motivation, knowledge of the source contents, or expertise.

## Why acquisition, copying, and verification matter

The reason for acquiring a source may differ from the reason for verifying or copying it:
- **Obtaining/retrieving** may make otherwise unavailable information accessible.
- **Copying/preserving** may support stable access, reproducibility, continuity, auditability, or protection against later disappearance or change, subject to rights and retention limits.
- **Verifying** may establish that the source is the correct source/version, authentic, intact, authoritative, applicable, current, and suitable for the intended use.
- **Inspecting/extracting** may identify the relevant passages, definitions, exceptions, dependencies, or data fields.
- **Cataloguing/linking** may make the material reusable and traceable without repeating work.

Do not assume every acquisition action serves every purpose. Record the specific reason and consider whether a less costly or less intrusive action would achieve the same end.

## Proportionality and counterfactual value

Assess both:
- the anticipated value of the source action (accuracy, completeness, effectiveness, efficiency, traceability, risk reduction, or another stated benefit); and
- the cost and risk of not taking it (error, unsupported conclusions, missed exceptions, repeated retrieval, rework, or inability to reproduce the work).

Also consider acquisition, verification, copying, licensing, privacy, security, delay, integration, and opportunity costs. A planned action is not automatically reasonable merely because a benefit was named; nor is it unreasonable merely because the source ultimately proved unavailable or unhelpful. Assess the decision using information reasonably available when it was made.

## Evidence and temporal guardrails

For material source actions, preserve:
- the original planning record and timestamp;
- the underlying purpose and linked work item;
- the source candidate and intended version, if known;
- the source-related reason and the separate acquisition/verification reason;
- the expected benefit and assumptions;
- the actor, decision, and authorization for copying or access where relevant;
- later changes to the plan, including supersession or cancellation;
- actual retrieval, verification, inspection, use, contribution, and outcome evidence as separate events.

A later-discovered benefit does not prove the planner anticipated it. A later explanation does not establish contemporaneous motivation. A planned verification does not prove verification occurred. An acquired or verified source does not prove it was used. A used source does not necessarily improve the result.

## Machine-enforceable guardrails

- A material source action should link to an identified underlying work purpose.
- The source-related reason and the acquisition/verification reason are separately represented.
- A recorded rationale is not automatically proof of private motivation.
- Purpose linkage requires evidence and a locator when asserted as established.
- A claim about actual motivation requires its own supporting evidence and locator.
- Contradictory motivation evidence remains CONFLICTED or NOT_SUPPORTED, not silently resolved.
- Actual reliance requires separate evidence and a traceable locator.
- Anticipated value, verified fitness, actual reliance, demonstrated contribution, and realized outcome remain distinct.
- No adverse inference about wrongdoing or culpability follows solely from failure to obtain, copy, or verify a source.

## Implementation

The extended reference evaluator and regression tests are in `python/planned_source_value.py` and `python/test_planned_source_value.py`. The RDF vocabulary is `planned-source-value-rules.ttl`.

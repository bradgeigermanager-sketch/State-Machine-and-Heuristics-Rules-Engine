# Transition periods and time-dependent expectations

**Status:** Draft design, version 1.0.0

## Purpose

Represent periods during which expectations, permissions, responsibilities, workload, access, or assessment standards change because a subject or system is entering, adapting to, pausing, resuming, ending, or transferring a role, process, relationship, environment, or capability.

A transition period is not a universal excuse, automatic exemption, or fixed duration. Its existence and effects must be established from applicable policy, agreement, context, or a defensible risk-based rule.

## Core principle

Do not silently presume that a transition period exists or does not exist. Do not invent its duration. Record the source, trigger, scope, start, planned end or closure condition, review points, and consequences for each affected expectation.

Where context strongly suggests a transition may be relevant but its existence or terms are unknown, return **UNKNOWN / REVIEW REQUIRED**, not an invented period or an immediate adverse inference.

## Period kinds

| Kind | Purpose | Typical expectation treatment |
|---|---|---|
| Onboarding / induction | Introduce role, system, environment, rules, tools, people, and procedures | Orientation and learning duties apply; full performance expectations may be staged |
| Warm-up / ramp-up | Gradually increase activity, workload, complexity, or responsibility | Progressive thresholds and checkpoints |
| Acclimation / settling-in | Allow adaptation to a new environment, team, schedule, or operating context | Context-sensitive adjustment; not automatic waiver of essential duties |
| Training / supervised practice | Build or verify specified capability | Practice and supervision requirements; independent work limited by risk |
| Probation / trial | Evaluate fit or performance under a defined arrangement | Explicit criteria, support, review dates, and decision process; never infer from label alone |
| Grace / cure / remediation | Allow correction after a deficiency, delay, or breach | Specific remedy, deadline, support, and consequences |
| Cooldown / rest / recovery | Reduce risk after exertion, stress, exposure, operation, or incident | Temporary restrictions or rest; safety requirements remain |
| Cooling-off / reflection | Create distance before a consequential decision, transaction, or interaction | Decision/action deferred or constrained for a defined purpose |
| Suspension / hold | Temporarily pause some activity, access, or expectation | Only specified obligations or permissions are paused; safety and preservation duties may remain |
| Re-entry / reactivation | Resume after absence, suspension, inactivity, or material change | Revalidation, refresh, or staged restoration may be required |
| Handover / transition-out | Transfer responsibilities, knowledge, assets, or control | Residual duties and handover milestones remain active |
| Offboarding / wind-down | End role, access, process, or relationship safely | Access termination, records, confidentiality, return, and continuity duties may survive |

These labels are not interchangeable. In particular, an operational cooldown is not the same as a legal or contractual cooling-off right; probation is not onboarding; and suspension is not termination.

## Expectation phases

A period should define its effect on each expectation, not merely its label:

- **IMMEDIATE:** applies from the relevant trigger.
- **DEFERRED:** does not begin until a specified date, event, or condition.
- **STAGED:** applies at explicitly defined levels or milestones.
- **REDUCED:** applies at a temporary lower threshold, with the exact threshold stated.
- **ACTIVE:** applies in full.
- **PAUSED:** temporarily not required or not executable, only to the extent stated.
- **RESTRICTED:** applies with stated limits, supervision, or safeguards.
- **RESIDUAL:** continues after the main role/process ends.
- **UNKNOWN:** insufficient evidence to determine the applicable phase.

A period may affect different expectations differently. For example, a new operator may be expected to follow safety rules immediately, complete induction promptly, and reach independent throughput targets gradually.

## Required record

Each period record should identify:

1. subject or system and relevant role/process;
2. period kind and explicit purpose;
3. source of authority or basis (policy, agreement, law, documented decision, operational safety rationale, or contextual rule);
4. triggering event and evidence of that event;
5. start time and time zone;
6. planned end, duration, or objective closure condition;
7. whether the period is automatic under a known rule or individually approved;
8. affected expectations, duties, permissions, resources, and exclusions;
9. staged milestones, thresholds, and assessment methods;
10. support, access, supervision, and opportunity provided;
11. review cadence and extension/shortening criteria;
12. decision-maker, notice, and appeal/escalation route where relevant;
13. effects of interruption, absence, changed scope, or new risk;
14. closure evidence and any residual obligations.

Do not treat a missing end date as infinite duration. Event-closed periods need a defined closure condition and review mechanism.

## Inference and defaults

- A role change, new tool, new environment, return from absence, or transfer may indicate a need to ask whether a transition period applies; it does not by itself prove a particular period or duration.
- A known policy may establish a default period. Apply it only when its applicability conditions are met and cite/version the policy.
- If no duration is specified, do not fabricate one. Seek clarification or apply a separately documented risk-control rule.
- An expectation cannot be treated as fully enforceable before its effective trigger unless it is explicitly immediate.
- A period does not erase the expectation; it changes timing or performance conditions only as specified.
- Periods do not automatically waive safety, legal, security, confidentiality, preservation, or non-retaliation duties.
- A person or system should not be penalized for failing an unstated milestone or an expectation that was not communicated or reasonably accessible.
- An extension must have a reason, scope, review date, and notice; repeated extensions require scrutiny.
- Overlapping periods are evaluated per expectation. The most specific applicable rule governs only where its authority and precedence are established. Unresolved conflicts yield CONFLICTED or UNKNOWN, not silent selection.

## Special treatment of cooling-off periods

The phrase "cooling-off" can refer to distinct mechanisms. Always identify the purpose:

- physiological or operational recovery;
- incident stabilization or safety stand-down;
- deliberation before a consequential decision;
- conflict-of-interest or separation period;
- statutory, contractual, consumer, or employment-related cancellation/withdrawal window.

Legal rights and deadlines are jurisdiction- and transaction-specific. This model records the rule and does not invent or generalize a legal cooling-off period.

## Safety and fairness

1. Define a minimum safe baseline that remains applicable during transitions.
2. Distinguish learning objectives from production obligations.
3. Make milestones observable, proportionate, communicated, and achievable with the provided opportunity.
4. Do not infer unwillingness, incompetence, or fault from a staged or deferred expectation.
5. Do not use transition status to excuse avoidable harm or conceal lack of supervision.
6. Preserve historical assessments; transitions add context and new evidence rather than rewriting prior records.

## State-machine integration

A transition-period evaluator should output both:
- the **period state** (NOT_ESTABLISHED, SCHEDULED, ACTIVE, REVIEW_DUE, CLOSED, or CONFLICTED); and
- the **expectation phase** (IMMEDIATE, DEFERRED, STAGED, REDUCED, ACTIVE, PAUSED, RESTRICTED, RESIDUAL, or UNKNOWN).

These are separate dimensions. An ACTIVE period can contain immediate safety expectations and deferred independent-performance expectations simultaneously.

The evaluator is a policy aid, not a substitute for applicable legal, employment, safety, clinical, or contractual rules.

# Adaptation, Retry, and Continuation Policy

## 1. Predeclare the evaluation frame

Before an attempt, record:
- goal and intended outcome;
- success criteria and their version;
- risk, cost, resource, and time constraints;
- approach fingerprint and version;
- relevant context and external dependencies;
- expected observable indicators and observation window.

## 2. Classify outcome before choosing the next action

Evaluate each criterion separately where possible. Record measured progress, evidence quality, uncertainty, and any failure mode. A mixed result can contain both progress and failure on different criteria; do not force it into one simplistic label.

Distinguish outcome from execution quality: a sound approach can be blocked by external conditions, and a flawed approach can succeed by chance. Preserve this distinction in the record.

## 3. Decision policy

- **Success:** continue or reuse if the goal remains active, the context is within the validated scope, and monitoring supports continued effectiveness. Replicate when appropriate; do not overgeneralize.
- **Partial progress:** continue if the trajectory is meaningful, the remaining gap is understood, and cost/risk remain acceptable. Otherwise vary or investigate.
- **No progress:** review the approach and assumptions before another equivalent attempt. Define what new information or changed condition would justify retrying unchanged.
- **Failure:** diagnose the failure mode. Change a relevant dimension, gather information, replace the method, escalate, or stop.
- **Blocked externally:** address the blocker or wait for a specified condition; retry only when the blocking condition has changed or a controlled retry is justified.
- **Inconclusive / not yet observable:** improve measurement or wait for the observation window; do not label as failure or success prematurely.
- **Not assessed:** evaluate before authorizing an automatic repeat unless a safe, preauthorized process explicitly permits it.

## 4. Repeated unsuccessful outcomes

A retry policy must specify a failure-review threshold, retry limit, risk scope, variation rule, and stop conditions. At the review threshold:
1. compare approach fingerprints and contexts;
2. identify recurring failure modes;
3. check whether the success criterion is still valid;
4. inspect assumptions and dependencies;
5. determine whether evidence supports another unchanged retry;
6. select a meaningful variation or information-gathering step;
7. document expected discriminating outcome.

Repeated identical attempts without a new rationale should be flagged as a repetition loop. The system should not automatically execute another loop iteration.

## 5. When unchanged retries are justified

Examples include:
- a transient outage has ended;
- a rate limit or external dependency has cleared;
- a stochastic process warrants a predeclared number of independent trials;
- an earlier attempt was interrupted before meaningful exposure;
- a corrected input is now available while the core method remains appropriate;
- a replication is needed to estimate reliability.

The justification must be specific, bounded, and testable. “Try again” alone is insufficient.

## 6. Successful outcomes

Successful methods may be retained as candidate reusable procedures. Promote confidence in their applicability only across documented replications and contexts. Record the validated operating envelope, limitations, monitoring signals, and rollback conditions. If success degrades, reopen review rather than assuming the method remains effective.

## 7. Risk-sensitive stopping and escalation

A retry limit is not permission to exhaust every retry. Stop sooner when harm risk, cost, irreversibility, legal/ethical constraints, or opportunity cost crosses a threshold. High-impact or safety-critical attempts require human review and appropriate authorization before further experimentation.

## 8. Prevent gaming the metric

Do not:
- redefine success after seeing the result without versioning the criterion;
- count repeated executions as independent evidence;
- treat activity or effort as progress;
- optimize a proxy metric while the actual goal deteriorates;
- hide failures by resetting attempt counters;
- suppress partial progress or adverse side effects;
- keep an approach solely because it succeeded once;
- abandon a valid approach solely because its outcome is delayed.

## 9. Learning across tasks

Transfer lessons only when relevant features and conditions match. A failure in one context is not proof that an approach fails everywhere; a success in one context is not proof of generality. Record the transfer rationale and preserve context boundaries.

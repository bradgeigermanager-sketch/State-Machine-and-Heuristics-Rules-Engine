# Expectation governance, interruptions, and overlapping transitions

## Implied expectations are not self-authenticating

Distinguish an explicit expectation from an implied one and from an assumption. A role description, repeated practice, access to information, notice, scope, and a reasonable opportunity may collectively support an implied expectation. No single contextual clue is sufficient by itself. The model must retain the evidence for each signal.

An implied expectation may be used to guide clarification, planning, and prospective alignment when its basis is sufficiently documented. It must not, by itself, support an adverse finding of fault, unwillingness, incompetence, or breach. Such findings require an explicit and fair standard, reliable evidence, and applicable process. Partial signals produce REVIEW_REQUIRED; conflicting evidence produces CONFLICTED; no adequate signals produce UNSUPPORTED.

An explicit expectation is not itself proof of breach or culpability either. The expectation evaluator answers only whether the standard is sufficiently established for assessment. A separate assessment must establish the applicable duty, notice, capability/opportunity, conduct, reliable evidence, causation where relevant, and consideration of applicable exceptions or defenses. Never convert the existence of a standard directly into a finding against a subject.

## Interruptions, absence, and resumption

An interruption is an event, not an automatic extension. Record its cause, timing, affected expectations, evidence, and whether an authorized decision-maker explicitly approved a clock pause. Do not assume that illness, leave, system downtime, missing access, reassignment, or delayed training restarts an entire onboarding or assessment period.

A resumption preserves elapsed history. It may require a refreshed plan or a staged re-entry, but the model must not reset the clock or erase prior progress unless an explicit, reasoned, communicated rule authorizes that effect. The effect may differ by expectation: a blocked task may pause while safety, preservation, or communication duties continue.

A pause without a quantified duration does not yield a computable adjusted end. The evaluator must return a quantification requirement rather than guessing. An extension submitted after the original period has elapsed cannot silently revive it; require a separately authorized reopening or a new period. An approved early-closure event may close a period even when it was originally event-closed rather than date-closed.

## Extensions and early closure

An extension requires a recorded basis, reason, authorized approver, notice, affected expectation identifiers, and a specific later end or review condition. It is not retroactively presumed. Repeated extensions should be separately justified and reviewed for systemic causes such as inadequate training, inaccessible tools, unclear criteria, or unrealistic targets.

Early closure likewise requires an authorized, communicated event and should not silently erase residual duties. Scope changes must identify exactly which expectations are affected.

## Overlapping periods and precedence

Several periods may coexist, such as onboarding, supervised training, probation, and a temporary recovery restriction. Evaluate each expectation independently. A general onboarding phase does not automatically override a task-specific safety restriction.

A rule may prevail only through explicitly declared authority precedence and specificity. Do not use recency, convenience, seniority labels, or the order in which records happen to be loaded as an implicit conflict-resolution rule. If equally ranked rules prescribe different phases, return CONFLICTED and require an authorized resolution. If no authoritative and communicated rule applies, return UNKNOWN.

## Timeline and auditability

Keep an append-only event history: declaration, notice, start, milestone, interruption, resumption, extension, scope change, review, closure, and residual obligation. Each event should carry a timestamp with timezone, source, actor/approver where relevant, affected expectation IDs, and a reason. Corrections should supersede or annotate prior records rather than erase them.

A timeline view should distinguish:
- what was expected;
- when it became effective;
- which phase applied;
- what evidence or authority established that phase;
- what changed and who approved the change;
- what remained unchanged;
- what is unresolved.

The reference implementation in `python/transition_governance.py` evaluates expectation-basis sufficiency, explicit adjustments, and overlap precedence. It intentionally does not infer a pause duration from an interruption: the duration must be explicitly quantified by a separate approved record. It also does not determine breach, fault, or culpability.

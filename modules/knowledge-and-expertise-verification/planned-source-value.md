# Planned Source Value and Work-Improvement Recognition

## Purpose

A plan to obtain, copy, preserve, verify, inspect, or refer to a source can reveal an implicit planning judgment: the source may improve the work for which it is being considered. This is more than a citation-management concern. It is a prospective recognition of possible instrumental value.

The expected contribution may include:
- greater factual accuracy or confidence;
- greater completeness and fewer omissions;
- improved effectiveness, relevance, or decision quality;
- improved consistency, reproducibility, or alignment with applicable requirements;
- reduced duplicated effort, repeated retrieval, or avoidable rework;
- better traceability, auditability, provenance, and explainability;
- discovery of constraints, exceptions, dependencies, alternatives, or risks;
- more efficient allocation of time and resources.

## What planning does and does not establish

A deliberate plan to refer to or acquire a particular source can support a bounded inference that the planner considered the source potentially relevant or useful to an identified task, claim, decision, or deliverable.

It does not, by itself, establish:
- that the source exists, is obtainable, authentic, current, accurate, authoritative, or applicable;
- that its contents actually improve the work;
- that the source was successfully acquired, copied, inspected, or verified;
- that the planner knew the source's contents or had expertise in its subject;
- that the source was ultimately used, relied upon, or incorporated;
- that the expected benefit was realized or outweighed acquisition cost;
- that failure to obtain it was wrongful, negligent, or culpable.

Keep these propositions separate:
1. **Anticipated value:** the source is expected or considered capable of helping.
2. **Verified source properties:** identity, version, provenance, integrity, authority, currency, access rights, and relevant content have been checked.
3. **Demonstrated contribution:** comparison or evaluation shows what the source actually changed, corrected, completed, prevented, or enabled.
4. **Realized outcome:** the resulting work or decision measurably improved, or did not improve.
5. **Actual reliance:** evidence establishes whether and how the source was considered in the work or decision.

## Planning record

For each material planned source, record:
- the work product, process, claim, decision, or operation it may improve;
- the anticipated contribution and why it is relevant;
- which dimensions are expected to improve (accuracy, completeness, effectiveness, efficiency, traceability, etc.);
- the baseline or known gap the source may address;
- the confidence and assumptions behind the expected benefit;
- acquisition, verification, review, rights, and integration costs;
- the earliest useful point in the workflow and the latest safe acquisition milestone;
- what would count as evidence of actual contribution;
- alternatives if the source is unavailable or unsuitable.

This makes source acquisition part of substantive work planning and resource optimization, not an isolated clerical task.

## Proportionality and value-of-information

Do not retrieve every conceivable source. Compare expected benefit with acquisition cost, delay, risk, duplication, and opportunity cost. A lightweight check of an existing verified source may be preferable to a new retrieval. A high-impact source may justify early acquisition even when it is costly or slow.

The assessment may be qualitative. Do not invent numerical precision. Where estimates are used, record assumptions, uncertainty, and who supplied them. Consider the cost of not obtaining the source: avoidable error, incompleteness, rework, unsupported claims, missed constraints, and future repeated retrieval.

## Use and learning loop

After acquisition and review:
- record whether the source was relevant and fit for purpose;
- link the exact passages/data/sections to claims or workflow steps;
- record corrections, additions, constraints, exceptions, and decisions influenced;
- note whether expected benefits were realized, not realized, or remain uncertain;
- preserve contrary evidence and limitations;
- update future planning estimates and reusable source packages.

A source may be useful even if it does not support the initially anticipated claim: it may expose a mistaken assumption, qualify a conclusion, identify an exception, or show that a proposed action is not appropriate.

## Guardrails against hindsight

Do not treat an anticipated benefit as a benefit already achieved. Do not treat a source's later usefulness as proof that the planner knew its contents earlier. Do not treat a planned reference as proof of actual consultation or reliance. Preserve the timestamp and provenance of planning records so later assessments distinguish contemporaneous rationale from post-hoc explanation.

## Machine-enforceable principles

- Planned acquisition/reference may imply anticipated utility, not verified utility.
- Anticipated utility must be linked to a task, claim, decision, or deliverable.
- Expected contribution and evidence basis are recorded separately.
- Source verification does not itself prove realized work improvement.
- Actual contribution requires traceable evidence of what changed or was enabled.
- Actual reliance requires its own evidence.
- Value assessment includes acquisition cost, delay, duplication, and cost of non-acquisition.
- Reuse is preferred when an existing package is adequate, current, and authorized.
- Absence of realized benefit does not automatically make the acquisition unreasonable; the decision is assessed against information available at planning time.
- A source's usefulness does not establish the planner's subject-matter expertise or knowledge of its contents.


## Purpose, instrumental rationale, and motivation

A planned source action should also be connected to the useful purpose of the work in the first place. Record the chain from the underlying work purpose, to why the particular source is expected to help, to why obtaining/copying/preserving/inspecting/verifying it is a useful step toward that purpose.

These are distinct:
1. **Underlying purpose:** what the planner is trying to accomplish.
2. **Source-related reason:** why this source may help accomplish it.
3. **Acquisition/verification reason:** why the specific action is needed to make the source accessible, stable, trustworthy, or suitable for use.
4. **Actual reliance:** whether the source was actually consulted or relied upon.
5. **Contribution/outcome:** what it changed or enabled and whether the work improved.

A sufficiently specific contemporaneous plan may support an inference of anticipated instrumental usefulness. A bare acquisition task may not establish the underlying purpose. A recorded rationale is not conclusive proof of private motivation; claims about actual motivation require their own evidence. Later explanations must not be silently recast as contemporaneous reasons.

Obtaining, copying/preserving, and verifying can serve different purposes: access, continuity, reproducibility, auditability, identity/version control, integrity, authority, currency, applicability, or suitability. Record the particular reason rather than assuming all purposes apply. Consider both the benefit of the action and the cost/risk of not taking it, alongside privacy, rights, security, delay, integration, and opportunity costs.

The extended evaluator separately reports `motivation_state` and `reliance_state`. A purpose linkage requires evidence and a locator to be treated as supported; a claim about actual motivation requires its own evidence and locator. A plan alone cannot establish private motivation or actual reliance. See `planned-source-purpose-and-motivation.md` for the full framework.

## Implementation

Reference evaluator: `python/planned_source_value.py`; tests: `python/test_planned_source_value.py`; ontology: `planned-source-value-rules.ttl`.

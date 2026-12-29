# General decision-validity framework

## Purpose

Provide reusable decision-quality gates for consequential decisions across domains: authorization, eligibility, access, grants, denials, suspension, termination, exceptions, renewal, appeals, and reversal. Domain-specific rules remain explicit inputs; the common engine does not invent their substantive standards.

## Two independent dimensions

Every decision has at least two independent dimensions:

1. **Procedural validity:** Was the decision made by an authorized and sufficiently impartial decision-maker, under identified rules, with required notice, response opportunity, applicable evidence, and a valid process?
2. **Substantive support:** Does the evidence actually support the merits of the outcome under the relevant domain standard?

A procedurally sound process can still reach an unsupported or conflicted conclusion. Conversely, a conclusion that happens to be substantively correct does not cure a procedurally unauthorized decision. Never collapse these dimensions.

## Common decision record

Record a stable decision ID, decision type, subject, purpose, exact scope, decision-maker, authority basis, effective interval, applicable rules, required prerequisites, evidence and provenance, notice, response opportunity, impartiality review, substantive result, timestamp, and any prior decision it supersedes.

Each requirement must declare whether it applies and whether it is mandatory. Non-applicable requirements are explicitly marked, not silently omitted. Evidence must match the requirement and be reliable, current, provenance-backed, and in scope. Absence or stale evidence is UNKNOWN, not REFUTED.

## Evaluation states

- `VALID_FOR_RELIANCE`: common procedural gates and mandatory evidence gates pass. This does not certify substantive correctness or authorize execution.
- `INVALID`: a mandatory prerequisite is affirmatively refuted or the effective interval is structurally invalid.
- `INCOMPLETE`: required information, evidence, notice, or process is missing.
- `CONFLICTED`: material records or evidence remain incompatible.
- `EXPIRED`: the decision's effective interval has ended.
- `SUPERSEDED`: reserved for a decision explicitly replaced by a later authorized record.
- `REQUIRES_REVIEW`: procedure passes but substantive support remains unknown or needs separate review.

The reference evaluator currently computes the first six core outcomes except automatic supersession detection; supersession is represented through explicit links and append-only history and should be resolved by a repository-level decision ledger.

## Decision-type profiles

The generic record is not a universal policy. A profile for each decision type should specify its required fields and evidence. For example:

- Authorization/access: principal, resource, actions, purpose, approver authority, least-privilege scope, start/end, revocation mechanism, and operation-time check.
- Eligibility: criterion version, evidence window, exceptions, notice, and reassessment/expiry.
- Suspension: specific protective basis, necessity, scope, review date, duration, and route to contest; distinguish temporary restriction from termination.
- Termination: independent authority, grounds, notice, response, effective date, transition/handover, and residual obligations.
- Exception: rule being varied, reason, scope, approver, safeguards, expiry, and review.
- Appeal: exact decision challenged, standing/route, independent reviewer, record considered, response, outcome, and reasons.
- Reversal: exact prior decision, authorized basis, superseding decision ID, effective time, downstream effects, and preservation of the original record.

## Appeals and reversals are append-only

Do not edit the original decision to make it appear that a later review never happened. Append a review event tied to the exact decision ID. A reversal must point to a separately recorded superseding decision. Preserve the original decision, evidence, reasons, and effective interval; record what changed, why, when, under whose authority, and which downstream actions require correction or notification.

## Safety and scope boundaries

- A valid decision record does not itself execute an action or grant a permission.
- Operational enforcement must independently check current authority, scope, expiry, revocation, and relevant state at the time of action.
- No inference from expertise, credential, role, or prior grant to current authority.
- No retroactive adverse effect without an explicit, valid basis and review.
- Consequences and sanctions require separate authority, proportionality, and process.
- High-impact decisions require human review and domain-specific policy/legal configuration.
- Preserve uncertainty and conflicts rather than manufacturing certainty.

## Implementation

- `python/decision_validity.py`: common gate evaluator and append-only review history.
- `python/test_decision_validity.py`: regression tests for authority, notice, response, evidence quality, time bounds, conflicts, substantive/procedural separation, appeal, and reversal.
- `decision-validity-rules.ttl`: RDF vocabulary and rule catalogue.
- OWL provides vocabulary; SHACL checks record shape; executable code evaluates policy gates. Open-world RDF absence must not be treated as false.

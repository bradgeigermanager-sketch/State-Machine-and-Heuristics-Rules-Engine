# Pathway Awareness, Surfacing, and Revisit Policy

## 1. Baseline snapshot

Each discovery cycle should identify:
- graph and source-corpus snapshot identifiers;
- index and adapter versions;
- node/edge/predicate coverage;
- time range and domain scope;
- traversal depth, branching limits, filters, and exclusions;
- query/task context;
- whether search was truncated, incomplete, or partially inaccessible.

Without a comparable baseline, classify novelty as indeterminate rather than new.

## 2. Compare successive observations

For each candidate path, compare:
- endpoint identities and versions;
- ordered intermediate nodes;
- ordered relationship assertions and direction;
- relation types and composition rules;
- source and extraction lineage;
- temporal validity;
- granularity and specificity profiles;
- prior discovery and review records.

Classify changes independently: structural, newly observable, newly indexed, newly surfaced, rediscovered, or changed structure. A path can have more than one change dimension; retain the underlying facts rather than forcing one label.

## 3. Detect and rank attention

Compute queue priority from separately recorded factors:
- relevance to active goal or user query;
- possible consequence or downstream dependency;
- novelty relative to comparable snapshots;
- urgency or time sensitivity;
- uncertainty and potential for mistaken association;
- review effort and expected information gain;
- whether it was previously deferred or missed.

Priority must not be used as a confidence proxy. Do not suppress low-priority paths permanently; retain a discoverable backlog and periodic sampling so the system can detect stale assumptions and blind spots.

## 4. Revisit triggers

Create explicit triggers for:
- a new node or edge joining a known path's endpoints or neighborhoods;
- a new intermediate entity or relation assertion;
- source correction, new source version, or newly independent source lineage;
- a change in taxonomy, alias mapping, ontology, or extraction model;
- changed task purpose, scope, risk, or granularity requirement;
- contradiction or invalidation of a path step;
- a new downstream workflow dependency;
- index refresh or improved traversal/search capability;
- elapsed review interval for high-impact deferred paths.

Triggers should carry condition, scope, due time where appropriate, and outcome. Close or reschedule them with a reason.

## 5. Deduplication and recurrence

Use a stable path fingerprint that includes ordered node and assertion identifiers plus version/scope rules. Do not rely only on endpoint pairs: multiple materially different routes can connect the same endpoints.

Group equivalent observations for display while retaining each discovery run and source lineage. A resurfaced path should normally show "previously known" or "rediscovered", not count as a novel independent finding.

Use configurable cooldowns for repeated unchanged surfacing. Bypass cooldown when a material change, contradiction, urgency, or explicit request occurs.

## 6. Missed-path audits

Periodically sample known node pairs, high-degree nodes, disconnected components, recently added nodes, and paths previously marked truncated or inaccessible. Record the search boundary and audit method. A missed-path audit can reveal limitations in the discovery process; it does not prove that a candidate path is valid.

Report:
- newly found paths;
- old paths newly exposed;
- previously surfaced paths not retrieved;
- paths omitted due to bounds or filters;
- inaccessible or failed source/index segments;
- unresolved candidate routes requiring review.

## 7. Evidence independence

Track source lineage at the observation and path-step levels. Repeated retrievals, mirrored pages, copied documents, and multiple extraction runs from the same upstream material must not be counted as independent corroboration. Awareness records prove that a system observed or surfaced a path, not that the path's real-world interpretation is correct.

## 8. Human review and consequential actions

For ambiguous, identity-sensitive, causal, safety-relevant, or high-impact routes, require a scoped review before promotion. Surfacing alone must never:
- create a direct endpoint assertion;
- merge entities;
- assert `owl:sameAs` or `owl:differentFrom`;
- silently modify a canonical taxonomy;
- initiate an external or consequential action.

Preserve the candidate and the reason for deferral or rejection so future evidence can reopen it.

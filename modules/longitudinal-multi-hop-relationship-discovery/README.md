# Longitudinal Multi-Hop Relationship Discovery, Evaluation, and Sorting

## Purpose

Model how graph elements that are increasingly distant or indirectly connected can become discoverable, comparable, evaluable, and useful for review over time. Distance includes more than graph hops: semantic, temporal, geographic, organizational, causal, provenance, functional, and other domain-specific separation may matter. A connection may pass through multiple layers of intermediate entities, events, claims, datasets, concepts, or relationships.

The system should expand the set of *eligible candidates* as graph coverage, observations, source access, and validated intermediate links grow. It must not treat a longer path, a newly visible path, or repeated graph traversal as evidence that the endpoints are meaningfully related.

## Core distinction

- **Reachability:** a path can be traversed under declared edge and node rules.
- **Discoverability:** the path or candidate can be found by a specified process at a given time.
- **Evaluability:** there is enough context and evidence to assess the proposed connection.
- **Relationship support:** evidence supports a scoped relationship between endpoints.
- **Usefulness/relevance:** the supported relationship matters to a stated task or question.
- **Truth/identity/causality:** stronger claims requiring their own domain-appropriate evidence; none follows from reachability alone.

A path may be reachable but undiscovered, discovered but unevaluable, evaluable but unsupported, supported but irrelevant to a particular task, or relevant while still uncertain.

## Distance is multidimensional

Record the dimensions independently rather than compressing them into one universal distance score:

- Topological: hop count, path length, path direction, edge sequence.
- Semantic: conceptual distance, taxonomy depth, relation compatibility, definition overlap.
- Temporal: interval gaps, ordering, simultaneity, freshness, and whether intermediate links coexist in time.
- Geographic/spatial: units, coordinate reference system, route versus straight-line distance, uncertainty.
- Organizational/social: number and type of intermediary roles or organizations; do not infer trust, consent, friendship, or contact permission.
- Causal: number and quality of proposed causal steps; temporal sequence is not causation.
- Provenance: source lineage depth, dependency, and independent corroboration.
- Functional/process: number and type of transformations or process stages between resources.

A dimension may be unknown or not applicable. Do not treat unknown as zero, infinite, or negative evidence.

## Longitudinal discovery lifecycle

1. Capture graph snapshot, source coverage, and discovery method/version.
2. Generate candidates from direct edges, multi-hop paths, new nodes/edges, new source records, new identifiers, cross-domain mappings, temporal changes, and previously inaccessible graph partitions.
3. Preserve the exact path: ordered nodes, ordered edges, edge direction, relation types, versions, and intermediate-node roles.
4. Deduplicate paths that share the same underlying assertions or upstream sources; path count is not evidence count.
5. Check temporal compatibility, edge validity, relation composition, domain boundaries, and whether intermediates are actual asserted links or merely navigational links.
6. Estimate discovery priority and review opportunity separately from relationship confidence.
7. Evaluate endpoint relationship against source evidence, alternative paths, counterexamples, and missing/contradictory links.
8. Classify outcome and scope; retain unresolved and rejected candidates with reasons.
9. Reassess dependent graph edges, claims, decisions, summaries, and indexes when a path changes.
10. Store the snapshot and schedule event-triggered or periodic rediscovery.

## Path semantics and evidence

Each path step must point to a versioned graph assertion or an explicitly typed traversal edge. For each step record:
- subject, predicate, object;
- assertion status and scope;
- source record/version and exact locator;
- evidence item and source lineage;
- valid-time interval and recorded-time interval when available;
- edge provenance, transformation, and confidence rationale;
- whether the edge is asserted, inferred, derived, navigational, or merely co-occurring.

Intermediate nodes are not transparent connectors. Record their type, identity confidence, role in the path, and why the traversal may continue through them. A path whose middle edge means "located near" cannot silently compose into "caused", "owns", "endorses", or "is identical to".

## Relationship composition rules

Use an explicit, domain-governed composition policy for every relation sequence. Outcomes include:
- composable under a named rule and scope;
- composable only as a weaker/qualified relation;
- non-composable;
- directionally invalid;
- temporally incompatible;
- semantically ambiguous;
- blocked pending evidence or human review.

Never infer transitivity from a relation name or repeated path. For example, similarity, proximity, follows, membership, referral, shared source, and association are not automatically transitive. Even a valid composed relation may support only "reachable through" or "connected via", not a direct relationship between endpoints.

## Discovery and prioritization

Maintain separate measures for:
- candidate discovery likelihood/opportunity;
- path observability and coverage;
- path validity and temporal compatibility;
- source independence and evidence quality;
- relationship support/confidence;
- uncertainty and alternative explanations;
- task-specific relevance/utility;
- impact if missed or incorrectly asserted;
- review cost and urgency.

Use ordinal or calibrated estimates with a stated population, horizon, and rationale. Do not multiply arbitrary edge scores or assume confidence decays/increases linearly with hop count. Longer paths may deserve review when they expose a novel bridge, connect previously isolated evidence, or provide independent triangulation; they may deserve lower priority when they consist of weak, duplicated, stale, or semantically incompatible edges.

## Temporal growth and review triggers

Re-run discovery when new intermediate nodes/edges appear, edge status changes, new independent evidence arrives, source versions change, temporal intervals become compatible/incompatible, a new mapping bridges vocabularies, a previously hidden partition becomes accessible, or a dependent claim is corrected. Track first-seen time, path-changed time, discovery run, prior candidate status, and time-to-review. A growing graph increases possible candidate reach; it does not guarantee that actual relationships grow or become more likely.

## Safeguards

- Graph distance is not evidence strength, importance, causation, identity, endorsement, trust, consent, or permission.
- Do not infer sensitive personal relationships or affiliations from incidental graph paths.
- Do not treat repeated paths sharing one source or one assertion as independent corroboration.
- Preserve negative, contradictory, missing, and alternative-path evidence.
- Avoid combinatorial path explosion with bounded, explainable candidate generation, but report the search boundary and missed-path limitations.
- Do not use one universal hop cutoff; select cutoffs per task and graph density, and test recall loss.
- Avoid popularity/centrality bias and unfairly lower visibility for sparse or under-documented nodes.
- Do not automatically create direct edges, merge entities, propagate allegations, or take external actions from a multi-hop path.
- Apply privacy, access, retention, purpose limitation, and human-review requirements appropriate to the data.
- A path can be structurally valid while its endpoint interpretation is false.

## Metrics

Report separately: candidate coverage by hop band and distance dimension; novel-path discovery rate; valid-path precision; relation-composition rejection rate; temporal incompatibility rate; endpoint-assessment outcome distribution; independent source-lineage count; duplicated-path ratio; path diversity after source deduplication; discovery-to-review latency; correction propagation coverage; false-positive and missed-connection rates on temporal holdouts; path-search truncation and resource cost.

Stratify metrics by domain, node/edge type, language, source quality, graph density, and access conditions. Evaluate with independently adjudicated and time-separated test sets.

## Validation

The shared OWL/Turtle ontology defines path, path step, discovery run, candidate relationship, composition rule, and assessment records. SHACL checks structural completeness and evidence links. Tests must demonstrate that multi-hop reachability never silently becomes a direct or transitive relationship.

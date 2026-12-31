# Interpersonal Network Reachability and Relationship Growth

**Status:** Draft v1.0.0

## Purpose
Model how people become indirectly connected over time through interpersonal relationships, communication, shared communities, collaboration, and introductions. The central concept is increasing network reachability: more people may become reachable through paths of mutual connections, even without direct acquaintance.

## Do not collapse different relationship meanings
Represent separately:
- Direct interpersonal relationship (with stated type and evidence)
- Mutual acquaintance / shared connection
- Introduction or referral
- Communication event
- Collaboration or shared activity
- Shared group, institution, or community
- Inferred graph path (e.g. friend-of-friend)
- Self-described friendship or trust (only when explicitly supported)

A path does not prove friendship, endorsement, trust, consent, or willingness to be contacted. A social-media follow, contact-list entry, group membership, or public interaction is not automatically a friendship.

## Graph and time model
Use people and groups as nodes; typed, directed or undirected, time-bounded relationships as edges; and communication/introduction/collaboration events as provenance-bearing activities. Store when an edge was valid, when it was recorded, who asserted it, visibility/consent scope, evidence, and confidence limitations. Preserve historical snapshots and relationship changes rather than rewriting the past.

## Key network measures
- Direct degree: number of distinct direct connections.
- Two-hop reach: distinct people reachable through one intermediate person.
- k-hop reach: distinct people reachable within k edges.
- Component size: people connected through any path in a defined graph.
- Shortest-path distance: minimum relationship steps, not social closeness.
- Bridging opportunities: nodes or communities connecting otherwise separate clusters.
- Temporal reach growth: change in reachable nodes between comparable snapshots.
- Path diversity: number of materially distinct paths, adjusted for shared sources and common intermediaries.
- Reciprocity and edge persistence: descriptive measures only; not proof of relationship quality.

Always define graph boundary, inclusion criteria, time window, edge types, directionality, deduplication, and missing-data limits. Report absolute counts and denominators, not just percentages.

## Longitudinal interpretation
A network can become more connected because:
1. New direct relationships form.
2. Existing relationships are newly discovered or documented.
3. Communities become linked through introductions or shared activity.
4. Previously disconnected groups gain communication channels.
5. Data coverage improves without real-world relationships changing.

Separate **real network growth** from **observability growth**. A larger recorded graph may mean better documentation rather than more relationships. Compare like-for-like snapshots and record changes in collection methods.

## Trust, safety, and consent
Do not infer an individual's trustworthiness, beliefs, private behavior, or consent from graph position. Do not expose private social graphs, infer sensitive affiliations, or facilitate stalking, doxxing, coercive targeting, or unwanted contact. Use consent-aware access controls, aggregation, data minimization, retention limits, and correction mechanisms. For public aggregate research, apply privacy-preserving thresholds and avoid re-identification.

## SHACL validation role
SHACL checks structural completeness: edge type, endpoints, temporal scope, provenance, and visibility policy. It does not prove that a relationship exists or that a path implies friendship. OWL describes the vocabulary; Turtle stores the graph; application logic computes reachability and temporal metrics.

## Testable hypotheses
- In some growing communities, the share of pairs connected within two or three hops increases over time.
- More cross-community bridges can reduce average path length.
- Better data capture can increase measured reachability without changing actual social ties.
- A network can grow in size while becoming more fragmented or unequal in access.

These are empirical hypotheses, not universal laws. Test on representative, consented, comparable snapshots; report uncertainty and sampling bias.

## Metrics and guardrails
Track direct ties separately from indirect reach; new edges separately from newly observed edges; unique reachable nodes; component and cluster changes; edge provenance completeness; stale edge share; consent/visibility coverage; and error/correction rates. Never label all two-hop contacts as friends.

# Longitudinal Pathway Awareness

## Purpose

Make additional pathways between graph nodes progressively easier to discover, recognize, retrieve, compare, and review as the graph, source corpus, indexing, query context, and discovery methods evolve.

The extension concerns **awareness of pathways**, not automatic validation of the relationships those pathways contain.

## Four different kinds of change

1. **Structural change:** new nodes, edges, assertions, or intermediates actually alter the graph.
2. **Discoverability change:** a path already present becomes reachable by a new algorithm, index, query, vocabulary mapping, or search boundary.
3. **Attention change:** a known path becomes more relevant or visible in a task, interface, workflow, or review queue.
4. **Epistemic change:** new independent evidence or a better evaluation changes what can responsibly be concluded about the path.

Do not collapse these into one "path strength" or "path confidence" score.

## Lifecycle

A path may move through these states, with historical transitions retained:

- unknown / not indexed;
- discoverable but not surfaced;
- detected or retrieved;
- surfaced for a context;
- reviewed;
- deferred with a reason and revisit condition;
- inaccessible or invalidated within a specified scope.

The same path may be known in one workflow and undiscovered in another. Awareness is therefore contextual, method-dependent, and time-stamped.

## Discovery mechanisms

Support at least:
- new node or edge arrival;
- new intermediate-node identification;
- newly available predicates or relation types;
- new labels, aliases, mappings, or vocabulary alignments;
- newly indexed documents or structured records;
- improved extraction, entity resolution, or search adapters;
- changed query intent or task context;
- new graph traversal bounds or path-composition rules;
- periodic re-evaluation of previously missed or deferred paths;
- downstream dependency changes that make a dormant path relevant.

Every discovery run records version, method, scope, time, coverage, and truncation/search boundaries.

## Novelty distinctions

- `new_structure`: path structure did not exist in the compared graph snapshot.
- `newly_observable`: underlying source or graph material existed but was not previously available to the system.
- `newly_indexed`: content was available but not covered by the prior index.
- `rediscovered`: path was recorded before and surfaced again.
- `previously_known`: no material novelty; surfaced in another context.
- `changed_structure`: a path was extended, shortened, split, merged, or had a material step change.
- `indeterminate`: prior snapshots or search coverage are insufficient to classify novelty.

A new search result is not automatically a new graph relationship.

## Surfacing and attention

Attention priority is a queue-management decision. It may consider task relevance, expected impact, novelty, urgency, uncertainty, downstream dependencies, and review cost. It must remain separate from truth, confidence, evidence sufficiency, and identity.

The system should expose why a pathway was surfaced, what changed since the last observation, and what would cause it to be revisited. Avoid repeatedly surfacing the same path without a new reason; use deduplication and cooldowns while preserving audit history.

## Safety and epistemic constraints

- Reachability is not proof of a direct endpoint relationship.
- More paths do not necessarily mean more independent support.
- Repeated discovery from the same source, extraction, or index lineage is not independent corroboration.
- Missing from a result set does not mean absent from the graph or false; interpret absence only within declared coverage and search limits.
- A path becoming easier to notice does not increase its factual probability by itself.
- Do not merge endpoint entities, assert new direct edges, or trigger consequential actions solely because a path is surfaced.
- Preserve contradictory paths and alternative explanations.
- Keep path direction, temporal validity, relation semantics, granularity, provenance, and uncertainty intact.
- Record discovery failures, truncated searches, inaccessible sources, and known blind spots.

## Integration

This extension builds on the shared multi-hop relationship model and granularity/specificity fit assessments. A path's individual steps and endpoint claims remain subject to the existing composition, provenance, and fit policies. The awareness layer supplies longitudinal observability and review scheduling around those records; it does not replace them.

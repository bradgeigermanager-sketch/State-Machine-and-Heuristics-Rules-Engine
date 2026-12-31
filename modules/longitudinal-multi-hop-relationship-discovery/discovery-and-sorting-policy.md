# Discovery and Sorting Policy

## Candidate generation

Generate candidates from:
1. New or revised relationship assertions.
2. New intermediate entities, events, datasets, concepts, identifiers, and mappings.
3. Newly available source records or source versions.
4. Previously inaccessible graph partitions or newly authorized connectors.
5. Temporal interval changes and newly aligned time windows.
6. Cross-domain bridges approved by vocabulary or mapping policy.
7. Corrections that invalidate, redirect, or qualify prior paths.
8. Scheduled rediscovery of bounded neighborhoods and previously unresolved candidates.

Candidate generation records the run, graph snapshot, algorithm version, traversal predicates, direction rules, hop/dimension bounds, exclusions, truncation, and source access limitations.

## Sorting dimensions

Do not sort by hop count alone. Retain independent feature columns:

| Dimension | Question |
|---|---|
| Novelty | Does this path expose a previously unseen bridge or intermediate resource? |
| Evidence quality | Are the edge assertions sourced, current, precise, and independently supported? |
| Lineage diversity | How many genuinely independent source lineages support the steps? |
| Composition validity | Is there a named domain rule that permits the relation sequence to compose? |
| Temporal compatibility | Can the edge validity intervals coexist for the claim being evaluated? |
| Semantic compatibility | Are the predicates and node roles compatible with the proposed endpoint interpretation? |
| Task relevance | Does this path help answer the declared question or operational objective? |
| Consequence | What is the cost of missing or incorrectly asserting this connection? |
| Uncertainty | Which steps, identifiers, intervals, or source dependencies remain unresolved? |
| Review cost | What effort is required to validate the path and alternatives? |

Produce a transparent priority band and rationale. If a numeric model is used, publish its target, training labels, calibration, feature definitions, missing-data treatment, and version. Do not describe ordinal bands as calibrated probabilities.

## Priority policy

A practical default ordering is:
- **Very high:** new independent evidence resolves a high-impact ambiguity or correction; a path is at risk of being incorrectly relied upon.
- **High:** novel bridge with strong, independent, temporally compatible evidence and a clear task-relevant review question.
- **Moderate:** plausible multi-hop candidate with useful coverage but unresolved composition or limited evidence.
- **Low:** weak, redundant, stale, semantically ambiguous, or low-relevance paths.
- **Deferred:** outside authorized purpose, missing prerequisites, excessive privacy risk, or resource cost disproportionate to expected value.
- **Unknown:** insufficient data to prioritize reliably.

A longer path may outrank a shorter one when its evidence and task value are stronger. A short path may be rejected if its edge semantics do not compose. A high priority means "review soon", not "believe this relationship".

## Bounded traversal and path explosion

Use task-specific, configurable limits for hop count, edge types, temporal windows, node classes, and computational budget. Use reproducible traversal order and record the exact boundary. Deduplicate equivalent paths by canonicalized assertion identifiers and source lineage, but retain materially different intermediate sequences.

When limits are reached:
- set the discovery run's truncation flag;
- record excluded edge/node classes and remaining budget;
- expose whether ranking may have omitted lower-ranked candidates;
- never call the result exhaustive;
- schedule follow-up searches when additional resources become available.

## Composition decision table

| Condition | Outcome |
|---|---|
| All edges are typed, evidence-linked, temporally compatible, and a named composition rule applies | composable_scoped |
| Only a weaker endpoint relation is justified | composable_weaker_relation |
| Predicate semantics do not compose | non_composable |
| Edge direction or role constraints fail | directionally_invalid |
| Required intervals do not overlap | temporally_incompatible |
| Intermediate role or predicate meaning is ambiguous | semantically_ambiguous |
| Evidence, permissions, or adjudication are missing | blocked_pending_review |
| No composition review has occurred | not_assessed |

## Longitudinal feedback

Record candidate states as append-only events: discovered, queued, under_review, supported_scoped, partially_supported, unsupported, contradicted, deferred, superseded, or reopened. New evidence can reopen a prior decision. Do not train or calibrate the discovery ranker on unreviewed model-generated labels as if they were ground truth.

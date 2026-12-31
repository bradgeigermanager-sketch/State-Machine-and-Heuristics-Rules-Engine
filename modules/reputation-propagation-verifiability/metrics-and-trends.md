# Metrics and Trends

## Network structure and discovery
- Reachable-claim coverage: proportion of in-scope claims discoverable through permitted graph paths.
- Cross-cluster path coverage: share of claims with traceable paths spanning distinct communities.
- Bridge diversity: distinct bridges between clusters, reported with privacy thresholds.
- Path redundancy: alternative paths to evidence; paths sharing upstream sources are not independent.
- Network cohesion trend: change in components, modularity, and cross-cluster connectivity over time.

These describe discoverability and structure only, not reputation.

## Evidence and verifiability
- Provenance completeness: share of claims with traceable source, time, scope, and transformation history.
- Independent lineage count: distinct evidence origins after dependency resolution.
- Cross-observer coverage: diversity of eligible observers with first-hand or independently derived observations.
- Reproducibility rate: proportion of assessments another qualified reviewer can reproduce from retained inputs and method version.
- Contradiction visibility: proportion of material counterclaims and contrary evidence linked to an assessment.
- Correction propagation latency: time between an accepted correction and its appearance in dependent summaries.
- Freshness/expiry compliance: share of time-sensitive assessments re-reviewed within declared validity windows.

## Reputation propagation and distortion
- Propagation amplification: downstream mentions relative to unique originating evidence lineages.
- Cascade concentration: share of propagation attributable to a small number of sources or hubs.
- Source-dependency concentration: degree to which apparently separate reports share upstream dependencies.
- Context-loss rate: share of propagated claims omitting material scope, uncertainty, date, or status.
- Correction reach: share of known downstream copies or summaries receiving a correction.
- Dispute persistence: time unresolved material disputes remain visible and linked.

High amplification with low lineage diversity warns of repetition masquerading as corroboration.

## Entity-specific interpretation
For people and groups, assess attributable conduct, scope, and context; do not transfer group-level claims to individuals or vice versa. For devices and systems, measure performance against specified operating envelopes, configuration, maintenance, calibration, and test conditions. Do not compare unlike entities or domains without an explicit justified method.

## Evaluation design
Use temporal snapshots and holdout evidence to test whether increased connectivity improves evidence discovery, independent corroboration, and reproducibility. Compare before/after bridge formation while controlling for collection volume, source quality, and access changes.

Do not infer that network expansion caused a better reputation or greater truthfulness. Selection effects, publicity, coordinated activity, and improved data capture may explain observed changes.

Report denominators, missing data, confidence intervals where meaningful, privacy suppression, and sensitivity to dependency assumptions. Avoid a single leaderboard or universal reputation score.

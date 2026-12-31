# Metrics and Evaluation

Metrics are descriptive diagnostics, not a substitute for claim-level assessment. Report denominators, sampling frame, time window, missingness, and uncertainty.

## Network structure

- **Reachable coverage:** proportion of eligible evidence holders reachable through permitted paths.
- **Path diversity:** count or distribution of materially distinct paths, with shared intermediaries identified.
- **Cross-community bridge coverage:** proportion of relevant communities connected by accountable, permitted verification routes.
- **Temporal reach change:** change in reachable coverage between comparable snapshots.
- **Tie persistence:** duration of a relationship, without interpreting persistence as trust.

## Evidence quality

- **Evidence-origin diversity:** distinct primary origins, not repost counts.
- **Independence-adjusted corroboration:** corroboration after documented source and method dependencies are considered.
- **Provenance completeness:** proportion of evidence records with origin, method, time, context, and integrity metadata.
- **Reproducibility rate:** proportion of eligible checks independently reproduced under stated conditions.
- **Counterevidence coverage:** proportion of assessments documenting plausible contrary evidence and attempted falsification.
- **Claim freshness:** age relative to the domain's justified review interval.

## Process quality

- **Correction latency:** time from verified correction to propagation to known dependent claims and consumers.
- **Appeal resolution time:** time to review and resolve a contest.
- **Identity false-merge / false-split rate:** measured on reviewed samples.
- **Verification access disparity:** differences in ability to obtain review across groups or contexts.
- **Stale-claim exposure:** rate at which expired or superseded claims remain presented as current.

## Evaluation design

Use temporal snapshots and held-out observations. Compare otherwise similar claims with differing network access only when selection effects can be assessed. Record changes in collection coverage, platform policy, incentives, and instrumentation. Avoid causal claims from simple before/after network growth.

Test for:
- circular sourcing and shared upstream dependencies;
- correlated sensor or model errors;
- adversarial coordination and brigading;
- false identity merges;
- delayed or blocked correction propagation;
- unequal access and disparate impacts;
- overconfidence from high centrality or popularity;
- privacy leakage from graph publication.

No metric should become a hidden global trust or suspicion score. Keep measures claim-specific, explainable, contestable, and fit for their stated purpose.

# Metrics and longitudinal trend rules

## 1. Collection growth
Record total items, unique items, versions, duplicates, corrections, deletions, and newly linked records separately. Report absolute and relative growth with time window and scope. An increasing item count alone is not evidence of increased coverage or quality.

## 2. Collection overlap
For normalized, comparable item sets A and B, Jaccard overlap is |A ∩ B| / |A ∪ B|. Also report directional coverage: |A ∩ B| / |A| and |A ∩ B| / |B|. These answer different questions. Resolve entity identity and version equivalence before comparison.

## 3. Claim parity
Compare structured claim components: subject/entity, predicate, object/value, units, temporal scope, geography, conditions, qualifiers, and confidence. Text similarity may assist candidate matching but cannot decide factual equivalence by itself.

## 4. Evidence independence
Create lineage/dependency clusters. Count independent evidence families, not just URLs or publisher names. Record copied text, syndication, shared upstream datasets, common authorship, common instruments, common ownership, and shared analytical methods. Dependence is dimension-specific: sources can share a dataset but independently verify a separate observation.

## 5. Cross-observation intensity
Measure observed source-to-source references, cross-checks, shared identifiers, linked records, correction notices, and data synchronizations. Normalize by source size, collection size, and time window. Distinguish an observation from a successful verification.

## 6. Update parity
For each independently verified correction, measure time until dependent collections reflect the correction. Report median and distribution, not only averages. Preserve cases where correction did not propagate or was rejected with stated rationale.

## 7. Trend estimation
Use at least three comparable time points for a directional trend label where feasible. Two points show change, not a robust continuous trend. Record changing membership, sampling frame, schema, definitions, source scope, and missing snapshots. Use INDETERMINATE when comparability is insufficient.

## 8. Parity is not consensus
A rising agreement score can mean better cross-checking, but can also mean common-source dependence, homogenization, censorship, or copied error. Pair parity metrics with source independence, primary evidence, contradiction retention, correction rates, and error-detection performance.

## 9. Suggested composite dashboard (do not collapse to one score)
Display separate time series for:
- unique collection growth and coverage;
- cross-observation/cross-check activity;
- collection, metadata, claim, evidence, and reference parity;
- independent evidence-family count;
- unresolved contradiction rate;
- correction discovery and propagation latency;
- false-match and false-agreement rates;
- source entry/exit and scope changes.

## 10. Interpretation labels
INCREASING, DECREASING, STABLE, MIXED, INDETERMINATE. State the time period, comparison set, method, confidence, and alternative explanations. Do not extrapolate a local trend into a universal law.

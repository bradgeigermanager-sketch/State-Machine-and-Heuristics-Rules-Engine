# Review policy and longitudinal metrics

## Claim-level review, not entity-level reputation
Review atomic claims and relationships. Do not assign a single generalized credibility, risk, guilt, or trustworthiness score to a person or group. A source can be reliable for one domain and weak for another.

## Review interval selection
Choose cadence from volatility of the asserted fact; consequence if stale or wrong; rate of relevant change; source update frequency and historical reliability; availability of independent evidence; and legal/privacy constraints. Use scheduled review and event triggers (new evidence, source correction, boundary change, ownership transfer, role change, conflicting record, appeal). Document why an interval is appropriate. If no review is due or feasible, display last review date and stale-risk clearly.

## Independence and repeatability
A re-review by the same reviewer using the same derivative source is not independent corroboration. Record reviewer, method, evidence families, conflicts of interest, and whether review could be reproduced. Automated review supports triage and consistency checks, not domain-appropriate human adjudication where stakes require it.

## Reviewability dimensions
Track traceable evidence and provenance; reproducibility; availability of contradictory evidence; independent review coverage; temporal/geographic specificity; correction, appeal, and retraction support; privacy/accessibility balance; freshness relative to policy; identity disambiguation and false merge/split performance.

## Entity-specific considerations
- People: minimize personal data; distinguish public-role facts from private-life data; do not expose home addresses or sensitive attributes; require strong evidence for identity linkage.
- Groups/organizations: version membership and governance claims; distinguish legal entity, informal group, chapter, coalition, and temporary association.
- Objects: preserve serial/catalog identifiers where appropriate; record custody and transformation; distinguish object continuity from component replacement.
- Places: version names, boundaries, coordinates, jurisdiction, and coordinate reference systems; a point coordinate is not a complete place identity.
- Events: distinguish occurrence, date/time, location, participants, and interpretation as separate claims.

## Metrics
- Sourced claim coverage = claims with traceable evidence / claims in scope.
- Current review coverage = claims reviewed within policy / reviewable claims due.
- Independent corroboration coverage = claims with independent evidence families / claims requiring corroboration.
- Provenance completeness = records with required lineage fields / records sampled.
- Correction latency = elapsed time from verified correction to dependent record update.
- Identity resolution error = false merges and false splits measured against adjudicated samples.
- Review reproducibility = sampled reviews independently reproducible under the same protocol.

Do not treat missing records as negative evidence. Report sampling bias, scope, confidence intervals where meaningful, and unresolved claims.

## State transitions
A new review creates a new assessment; it does not erase the previous assessment. Changed evidence may supersede or retract an assessment. Prior state, reason, author, and time remain inspectable. Appeals and corrections are linked, not hidden.

## Operational review loop
1. Discover entities and candidate references.
2. Resolve duplicates conservatively; preserve ambiguity.
3. Decompose records into atomic claims.
4. Attach evidence, source lineage, valid-time, and recorded-time.
5. Prioritize claims due for review using documented policy.
6. Run SHACL structural checks.
7. Compare sources and evidence.
8. Obtain independent review where warranted.
9. Record scoped outcome, limitations, and next-review date.
10. Propagate corrections to dependent records and retain an audit trail.

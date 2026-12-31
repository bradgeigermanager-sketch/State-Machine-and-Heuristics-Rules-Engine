# Reputation Propagation and Verifiability in Expanding Networks

## Purpose
Model how reputation-related claims, evidence, corrections, and assessments travel through increasingly connected networks of people, groups, organizations, devices, and other entities. Connect this to interpersonal friend-of-friend reachability without treating graph proximity as proof, endorsement, trust, or permission.

The central hypothesis is that a larger, more cohesively cross-connected network can make claims easier to discover, compare, trace, and independently verify. This is a hypothesis about verifiability opportunity, not a guarantee that claims are true or reputation is deserved.

## Core distinctions
1. Reputation signal — an attributed statement, rating, observation, history, or assessment about an entity, scoped to a subject, domain, period, and source.
2. Evidence — records or observations supporting, contradicting, or contextualizing a claim.
3. Reputation assessment — a bounded interpretation of evidence under a declared method.
4. Propagation event — transmission, quotation, summary, transformation, endorsement, dispute, or correction of a reputation claim.
5. Verifiability opportunity — practical ability to locate evidence, trace provenance, obtain independent observations, and reproduce a review.
6. Trust or reliance decision — a separate purpose-specific decision; never infer it automatically from reputation metrics.

A reputation is not a universal scalar. Preserve domain, time, context, source, method, confidence, and uncertainty.

## Supported entity classes
- People: specific conduct or demonstrated performance, not presumed character.
- Groups and organizations: attributable actions, policies, outputs, and governance; do not transfer every member's conduct to every other member.
- Devices and systems: reliability, safety, calibration, maintenance, security, and performance under specified operating conditions.
- Other entities: places, services, projects, datasets, artifacts, and events where appropriate.

Evidence standards must be domain-appropriate. Device telemetry is not a substitute for interpersonal testimony; a group's statement is not automatically independent evidence about an individual.

## Network and propagation model
Represent entities and relationship types as a temporal, typed graph. Represent reputation claims and evidence as provenance-bearing objects connected to entities, sources, observers, and propagation events.

Track separately:
- direct observations and first-hand evidence;
- independent corroboration;
- copied, syndicated, coordinated, or common-upstream reports;
- referrals and friend-of-friend paths;
- endorsements and explicit attestations;
- disputes, retractions, corrections, and changed assessments;
- visibility and accessibility of evidence.

A claim repeated through many connected nodes may have only one evidentiary origin. Count independent evidence lineages, not repetitions or graph paths.

## Verifiability opportunity model
Assess distinct dimensions: provenance completeness; evidence accessibility; source independence and diversity; cross-community observation; temporal coverage and freshness; reproducibility; contradiction and correction visibility; identity resolution confidence; and domain/scope fit.

Do not collapse these into an unqualified verified score. If an aggregate index is used for triage, publish components, weights, missingness, uncertainty, scope, and version; never use it as proof.

A larger or denser graph may improve discovery and comparison, but can also amplify coordinated misinformation, stale claims, popularity bias, privacy leakage, and reputational cascades. Measure both benefits and failure modes.

## Required safeguards
- Graph proximity is not direct relationship, endorsement, trust, credibility, consent, or permission to contact.
- Repetition is not independent corroboration.
- Popularity, centrality, reach, and volume are not evidence quality.
- A claim should identify source, subject, domain, time, and evidentiary basis where available.
- Preserve favorable, unfavorable, contradictory, and exculpatory evidence under the same rules.
- Distinguish allegation, observation, finding, opinion, inference, and established fact.
- Do not infer a person's reputation from friends, family, associates, or community membership.
- Do not assign collective blame to group members or infer an individual's conduct from group affiliation.
- Device/system reliability is conditional on model, configuration, environment, maintenance, and operating envelope.
- Provide correction, appeal, context, and expiry/review mechanisms.
- Apply data minimization, consent-aware access, privacy protections, retention limits, and anti-harassment controls.
- Never enable stalking, doxxing, blacklisting, coercive targeting, or discriminatory exclusion.

## Review lifecycle
1. Register a scoped reputation claim without treating it as established.
2. Resolve the subject conservatively and record ambiguity.
3. Attach evidence and source lineage.
4. Identify propagation paths and common upstream dependencies.
5. Seek independent observations and counterevidence.
6. Assess domain fit, time validity, and method.
7. Publish a scoped assessment with uncertainty and limitations.
8. Propagate corrections and changed assessments to dependent summaries.
9. Reassess on expiry, new evidence, source compromise, or material context change.

See metrics-and-trends.md, decision-model.md, ontology.ttl, shapes.ttl, and test-vectors.json. Metrics are diagnostic, not verdicts.

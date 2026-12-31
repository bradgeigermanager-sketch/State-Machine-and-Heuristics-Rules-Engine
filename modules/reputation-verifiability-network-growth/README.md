# Reputation Verifiability and Network Growth

## Purpose

Model how the growth and cross-connection of interpersonal, organizational, institutional, technical, and device networks can increase the opportunities to verify claims about an entity's reputation over time.

This module extends the interpersonal-network reachability model. A friend-of-a-friend path can create an additional route through which a claim, observation, correction, or request for verification may travel. Similar structures occur among organizations, teams, devices, services, sensors, maintainers, suppliers, and other entities.

## Core distinction

**Network reachability is an opportunity for verification, not verification itself.** A larger or more cohesive cluster may make independent observations, provenance checks, contradiction discovery, and correction propagation easier. It may also amplify copied errors, coordinated manipulation, stale claims, exclusion, or reputational cascades.

Never equate:
- reachability with direct relationship;
- repeated claims with independent corroboration;
- popularity, centrality, or connectivity with trustworthiness;
- reputation with an intrinsic or permanent property;
- absence of negative reports with proof of good conduct;
- a device's network membership with proof that its measurements are accurate.

## Entity scope

Supported entity classes include people, groups, organizations, institutions, devices, software agents, services, sensors, records, places, and events. Relationships must be typed and scoped; a device connection is not a friendship, and organizational affiliation is not endorsement.

## Model layers

1. **Entity and identity:** stable identifiers, aliases, identity confidence, and conservative entity resolution.
2. **Relationship graph:** typed, directed/undirected, time-bounded edges with provenance and visibility constraints.
3. **Reputation claims:** atomic, scoped, time-bounded claims about specified conduct, capability, reliability, or service performance.
4. **Evidence and observations:** source, method, observation time, collection time, context, uncertainty, and limitations.
5. **Source dependence:** shared upstream sources, copied content, common instrumentation, common incentives, and other dependence.
6. **Verification events:** independent checks, replication, contradiction, adjudication, correction, and appeal.
7. **Network evolution:** new relationships, newly discovered ties, changed reachability, community bridges, and data-collection changes.
8. **Decision context:** what a claim is fit to support, for whom, under what risk and authority.

## Suggested metrics

Track separately:
- reachable entities and path lengths;
- number of distinct evidence origins;
- independent corroboration coverage;
- source-dependence-adjusted corroboration;
- claim provenance completeness;
- recency and temporal coverage;
- contradiction detection and resolution;
- correction propagation latency;
- verification reproducibility;
- identity-resolution error rates;
- coverage gaps and unequal access to verification.

Do not collapse these into a universal reputation score. If a domain-specific score is necessary, publish its scope, evidence, uncertainty, weighting, calibration, expiry, appeal path, and prohibited uses.

## Safety and governance

Use data minimization, consent-aware visibility, purpose limitation, access controls, retention limits, and privacy-preserving aggregation. Do not build tools for stalking, doxxing, coercive targeting, secret social scoring, or inferring sensitive affiliations. Do not expose private relationship graphs merely because they improve graph connectivity.

Reputational claims must be contestable and correctable. Preserve contradictory and exculpatory evidence. Distinguish allegation, observation, inference, finding, and opinion. Apply heightened review before consequential decisions about people.

## Non-goals

This module does not establish a person's character, certify a device, make legal findings, or authorize decisions based on network structure alone. It supplies a framework for evaluating when network structure improves or degrades verifiability.

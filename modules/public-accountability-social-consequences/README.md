# Public Accountability, Social Responses, and Consequence Modeling

Status: Draft v1.0.0

## Purpose
Model how discovery, credible reporting, adjudication, and public communication about harmful conduct can change incentives to participate in, enable, conceal, or repeat it. Track consequences separately across safety/survival, liberty/autonomy, livelihood, relationships/trust, access/participation, and reputation/social standing.

This is descriptive decision support. It does not prescribe public shaming, harassment, retaliation, vigilantism, blacklisting, or punishment outside legitimate processes. It distinguishes accountability from rumor, lawful criticism from coercion, and proportionate protection from unjustified exclusion.

## Separate the layers
1. Conduct: specific acts, omissions, patterns, time, scope, and affected parties.
2. Evidence state: SUPPORTED, REFUTED, UNKNOWN, or CONFLICTED under a stated standard.
3. Discovery: private disclosure, protected report, investigation, public documentation, adjudication, or direct observation.
4. Response: criticism, disapproval, trust withdrawal, distancing, refusal to cooperate, voluntary boycott, protective separation, formal discipline, or lawful sanction.
5. Consequence: observed or modeled change in safety, liberty, livelihood, relationships, access, trust, or standing.
6. Causal attribution: evidence that the response/consequence resulted from the conduct or discovery rather than confounders, mistaken identity, prejudice, unrelated events, or manipulation.
7. Normative review: accuracy, proportionality, legality, fairness, consistency, and correction.

Never collapse these layers into one “bad actor” label or popularity score.

## Response taxonomy
- Expressive: criticism, condemnation, objection, protest, public disapproval, counterspeech.
- Relational: reduced trust, refusal to endorse, distancing, ending voluntary association, relationship boundaries.
- Transactional: refusal of discretionary cooperation, consumer choice, contract review, voluntary boycott.
- Participatory: loss of invitations, roles, platform privileges, membership, or discretionary opportunities, subject to rights and rules.
- Protective: safety planning, no-contact boundaries, safeguarding, access restrictions, separation from vulnerable people or resources.
- Institutional: investigation, audit, corrective action, discipline, role removal, professional restrictions under applicable authority.
- Legal: civil process, criminal investigation, court orders, conviction, sentencing, or other legally authorized action.
- Restorative: acknowledgement, restitution, remediation, behavior change, monitored return, restored trust, or continued boundaries.

A response is not justified merely because it is common, popular, or strongly expressed.

## Consequence dimensions
| Dimension | Examples | Qualification |
|---|---|---|
| Safety/survival | credible threats, physical danger, loss of protective support, access to essential care/shelter | distinguish actual risk from rhetoric |
| Liberty/autonomy | detention, movement restrictions, no-contact orders, loss of decision authority | distinguish state action, private boundaries, voluntary choices |
| Livelihood/security | lost work, contracts, income, customers, housing, resources | document mechanism, magnitude, duration |
| Relationships/trust | damaged relationships, withdrawal of confidence, reduced cooperation | do not infer universal rejection |
| Access/participation | exclusion from events, roles, communities, platforms, institutions | record authority, policy, appeal, exceptions |
| Reputation/standing | credibility loss, reduced endorsements, public disapproval, status change | popularity is not truth, culpability, or moral worth |

Do not combine these dimensions into one scalar severity score by default. Reputational decline cannot compensate for increased physical danger; popularity is not a proxy for safety, freedom, culpability, or justice.

## Evidence and attribution
Record provenance, source independence, directness, temporal relevance, corroboration, counterevidence, identity confidence, and limitations. Repetition, trending topics, reaction counts, or public statements do not independently establish conduct. Preserve contradictory and exculpatory evidence. Correct mistaken identification and update derived summaries where feasible.

## Deterrence
A deterrence hypothesis may consider perceived probability of detection, accurate attribution, proportionate response, expected consequence, response delay, and opportunity for remediation. These are hypotheses to test, not universal behavioral laws.

Do not assume harsher consequences produce better deterrence. False positives, disproportionate sanctions, retaliation, secrecy incentives, selective enforcement, and distrust can undermine safety and reporting. Favor accurate detection, predictable fair process, proportionate responses, prevention, repair, and protection of affected people.

## Mandatory safeguards
- No guilt inference from accusation, public attention, unpopularity, association, or refusal to comment.
- Verify identity; do not infer identity from name similarity or weak matching.
- No doxxing, threats, harassment, coercive exposure, or mob action.
- No retaliation against good-faith reporters, witnesses, complainants, or people seeking help.
- Separate protected/private reporting from public disclosure; disclose only what is necessary and lawful.
- Record authority and jurisdiction for formal restrictions or sanctions.
- Provide notice, opportunity to respond, appeal/correction paths, and review dates where appropriate.
- Record disparate impact, selective enforcement, conflicts of interest, and procedural defects.
- Reassess when evidence changes, risk subsides, or remediation is demonstrated.

## Artifacts
- ontology.ttl: RDF/OWL vocabulary and non-entailments.
- shapes.ttl: SHACL constraints.
- response-taxonomy.json: controlled vocabulary and consequence dimensions.
- test-vectors.json: positive, negative, unknown, conflict, and fairness scenarios.
- decision-model.md: processing sequence and deterrence model.

Turtle represents the graph; OWL defines vocabulary and relationships; SHACL validates records; application logic performs evidence and policy decisions. OWL open-world semantics remain: absence of a statement is not proof of absence or guilt.

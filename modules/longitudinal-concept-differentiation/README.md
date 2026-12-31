# Longitudinal Concept Confusion, Comparison, and Differentiation

## Purpose

Model the tendency for concepts, claims, facts, entities, identities, names, records, and relationships that are initially conflated, ambiguously associated, or incompletely distinguished to become candidates for comparison over time—and then to be differentiated when evidence supports a distinction.

This is a longitudinal review framework, not an assumption that all similar-looking things are different. It explicitly separates:

1. likelihood/opportunity of comparison;
2. likelihood that a proposed association or match is mistaken;
3. evidential support for a particular differentiation outcome;
4. operational decision to keep records separate, link them, merge them, or leave them unresolved.

A high comparison likelihood is not evidence of mismatch. A high mismatch likelihood is not proof of difference. A comparison event is not itself a differentiation result.

## Conceptual lifecycle

```text
observed association / ambiguous match
          |
          v
candidate association recorded
          |
          v
comparison opportunity assessed
  - why compare now?
  - what changed or converged?
  - comparison likelihood (ordinal)
  - mismatch likelihood (separate ordinal)
          |
          v
controlled comparison event
  - normalize scope without overwriting originals
  - compare attributes, definitions, claims, time, provenance
  - identify common and independent sources
  - record contradictions, missingness, and uncertainty
          |
          v
differentiation assessment
  - distinct in scope
  - overlapping but non-equivalent
  - equivalent only within stated scope
  - related, not identical
  - false match / misassociation
  - unresolved / insufficient evidence
          |
          v
review graph dependencies and downstream conclusions
          |
          v
schedule reassessment when evidence, context, or source changes
```

## Why comparison likelihood can increase over time

Comparison opportunities may become more likely as:
- more records, observations, sources, or graph elements become available;
- a search, retrieval, audit, review, or user task places candidates side by side;
- shared names, labels, attributes, events, locations, or source references trigger candidate matching;
- contradictory facts or incompatible time intervals become visible;
- a new source supplies a discriminator that was previously unavailable;
- cross-project or cross-domain graph connections expose similar terms with different meanings;
- corrections, duplicate detection, identity resolution, or source-version changes trigger re-evaluation;
- repeated interactions reveal that a broad concept needs finer-grained distinctions.

These are comparison triggers, not proof of identity or non-identity.

## Separate dimensions; do not collapse them into one score

Track at least four distinct dimensions:

| Dimension | Question | Permitted interpretation |
|---|---|---|
| Comparison likelihood | How likely is a comparison opportunity to arise within a defined horizon and workflow? | An operational forecast; calibrate against observed comparison events if numeric probabilities are used. |
| Mismatch likelihood | Given the currently available signals, how plausible is it that the candidate association is wrong or materially overbroad? | A triage estimate, not a finding. |
| Evidence sufficiency | Is the evidence adequate to support a scoped distinction or identity decision? | An evidence appraisal, with limitations and source dependence. |
| Differentiation outcome | What does the reviewed evidence establish within the declared scope? | A versioned, reviewable conclusion; may remain unresolved. |

The current ontology uses ordinal categories (very_low, low, moderate, high, very_high, unknown) rather than pretending to provide calibrated probabilities. If numeric probabilities are introduced later, record the target event, prediction horizon, reference population, base rate, calibration method, sample size, uncertainty interval, and observed calibration performance. Never interpret an ordinal category as a percentage.

## Comparison triggers and longitudinal signals

Represent triggers explicitly, including:
- new evidence or source version;
- changed definition, schema, identifier, or ontology mapping;
- conflict between claims or attributes;
- temporal inconsistency or overlapping validity intervals;
- common name or label with divergent identifiers;
- suspected duplicate, false merge, alias, or entity split;
- newly available independent observation;
- new cross-domain relationship or dependency;
- downstream decision failure or retrieval error;
- scheduled review, expiry, or correction.

Keep source observations, derived features, model-generated candidate matches, human assessments, and final operational decisions distinguishable.

## Differentiation dimensions

Compare candidates along the dimensions relevant to their type:

- **Concepts:** definitions, intension/extension, scope, discipline, abstraction level, synonyms, homonyms, near-synonyms, overlap, parent/child relationships, historical meaning.
- **Claims/facts:** subject, predicate, object, qualifiers, units, time, geography, population, conditions, modality, source, evidence, and confidence.
- **Entities:** stable identifiers, attributes, provenance, temporal continuity, physical/digital boundaries, and independent identifiers.
- **Identities:** identity evidence, alias evidence, record-system semantics, identifier uniqueness guarantees, and the possibility of duplicate or shared identifiers.
- **Relationships:** direction, role, context, time, source, strength, and whether the relationship is asserted, inferred, or merely navigational.
- **Events:** participants, time intervals, location, causal attribution, event boundaries, and source lineage.

A difference in one attribute does not automatically prove different identity; the attribute may change over time or be erroneous. Similarity in many attributes does not prove same identity.

## Identity and concept mapping policy

Use explicit, provenance-bearing assertion resources for uncertain identity and mapping:
- possible_match, probable_match, confirmed_same, confirmed_distinct, rejected_match, unresolved, superseded.
- SKOS mapping relations for concepts: exactMatch, closeMatch, broadMatch, narrowMatch, relatedMatch; state the mapping scope and review basis.
- owl:sameAs only where strict identity is established and the equivalence consequences are intended. It is not a fuzzy-match edge.
- Do not assert owl:differentFrom merely because evidence is absent, incomplete, or inconsistent. Use a scoped differentiation assessment and a provenance-bearing assertion instead.
- Names, images, addresses, proximity, shared sources, common attributes, or graph adjacency alone never establish identity.
- A confirmed distinction may be local to a time, context, or identifier system; do not overgeneralize it to all possible contexts.

## Supporting data and provenance

Every comparison or differentiation assessment should link to:
- the compared graph resources;
- the exact source records and versions;
- source selectors (line, page, table, row, JSON Pointer, record key, or observation identifier);
- source lineage and independence assessment;
- the comparison method, normalization rules, and feature set;
- positive, negative, contradictory, and qualifying evidence;
- the assessor/agent and activity;
- assessment time, scope, limitations, and next review trigger.

Preserve original values and normalized comparison values separately. Record transformations and units. A missing field is not a negative value. Two copies of one upstream source are not independent corroboration.

## Graph update and correction behavior

When a distinction is accepted:
1. Create a new, versioned differentiation/identity assertion; do not overwrite the original association.
2. Mark the prior candidate association as rejected, narrowed, superseded, or still unresolved, with a reason and provenance.
3. Re-evaluate graph edges that depended on the earlier association.
4. Re-run affected SHACL, referential-integrity, and semantic consistency checks.
5. Identify dependent claims, calculations, summaries, search indexes, and decisions; flag them for scoped review.
6. Propagate corrections with provenance and preserve the prior graph snapshot.
7. Reassess downstream results rather than blindly rewriting them.
8. Keep reversible links and audit history; never merge or delete entities automatically from a similarity score.

## SHACL validation expectations

Shapes in the shared linkage module validate that comparison and differentiation records:
- compare at least two resources;
- identify their scope, trigger, and rationale;
- keep comparison likelihood and mismatch likelihood as separate controlled fields;
- link relevant evidence;
- record outcome and assessment time;
- use controlled identity statuses;
- provide provenance and review metadata.

SHACL checks structural completeness and policy constraints. It does not determine whether two real-world entities are identical or different. That requires evidence appraisal and, where appropriate, domain-specific adjudication.

## Evaluation and calibration

Measure separately:
- candidate generation precision/recall against reviewed match cases;
- comparison-trigger precision and missed-comparison rate;
- false-merge and false-split rates;
- time from new discriminator evidence to comparison;
- time from comparison to correction;
- unresolved-case rate and reasons;
- source independence and evidence coverage;
- correction propagation coverage and downstream error persistence;
- calibration of any numeric likelihood estimates;
- differential error rates across relevant entity types, languages, domains, and data-quality conditions.

Use temporal holdouts and independent adjudication sets. Avoid evaluating the model on labels generated by the same matching system. Report uncertainty and class imbalance.

## Test vectors

See test-vectors.json. They include ambiguous names, changing attributes, concept overlap, shared upstream sources, conflicting timestamps, aliases, duplicate records, false merges, false splits, missing evidence, later-arriving discriminators, and correction propagation.

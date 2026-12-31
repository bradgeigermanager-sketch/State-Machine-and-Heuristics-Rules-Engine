# OWL, Turtle, SHACL, Knowledge-Graph Elements, and Supporting Data

## Purpose
Define a traceable integration pattern connecting ontology terms and validation shapes to graph instances and the supporting records that justify, qualify, or contextualize them.

This module uses established vocabularies where practical:
- OWL 2 for classes, properties, equivalence, subclassing, and logical axioms.
- RDF/RDFS for graph statements and basic vocabulary.
- Turtle for readable RDF serialization.
- SHACL Core for graph validation.
- PROV-O for entities, activities, agents, derivation, and attribution.
- Dublin Core Terms for source and descriptive metadata.
- SKOS for controlled concepts and mappings.
- SOSA/SSN when representing observations, samples, sensors, and procedures.
- DCAT when describing datasets and distributions.

The local namespace in the examples is illustrative: `https://example.org/kg/`. Deployments MUST replace it with a stable, controlled namespace and publish a namespace policy.

## Four connected layers
1. **Schema/meaning layer:** OWL classes and properties describe what graph resources mean and how they relate.
2. **Instance/data layer:** Turtle RDF statements instantiate entities, claims, events, measurements, and relationships using stable IRIs.
3. **Validation layer:** SHACL node/property shapes specify required fields, datatypes, cardinalities, controlled values, and graph integrity expectations.
4. **Evidence/provenance layer:** source documents, observations, datasets, calculations, extraction activities, reviewers, and versions are linked to claims and assessments.

A fifth optional **presentation/index layer** may expose search labels, summaries, graph navigation, and user-facing links. It must not replace the underlying semantic and provenance records.

## Core design rules
- Use stable IRIs for persistent graph resources; labels are not identifiers.
- Distinguish an entity from a claim about that entity, and a claim from its evidence.
- Represent source documents and datasets as resources with provenance, not merely pasted URL strings.
- Link claims to supporting and contradicting evidence separately.
- Record source version, retrieval time, publication/observation time, content hash where available, and extraction/analysis activity.
- Distinguish direct evidence from derived evidence and copied/shared-upstream sources.
- Keep confidence and validity scoped to a claim, method, time, and context; avoid a universal truth score.
- Treat missing properties differently from explicit negative values.
- Keep OWL's open-world semantics separate from SHACL validation results. A SHACL violation means the supplied data graph failed a declared validation expectation; it does not by itself prove a real-world statement false.
- Keep ontology entailments separate from asserted source observations and human assessments.
- Do not use `owl:sameAs` for approximate matches, aliases, uncertain identity, or mere similarity. Use explicit mapping/identity assertion resources with confidence and provenance when identity is not exact.
- Preserve original data and transformations; do not overwrite source evidence with normalized interpretations.

## Evidence linkage pattern
A knowledge claim is a first-class resource. It links to:
- the subject and predicate/object proposition;
- its scope and temporal validity;
- supporting, contradicting, and qualifying evidence;
- source records and source versions;
- activities that retrieved, extracted, transformed, calculated, or reviewed the evidence;
- responsible agents or systems;
- assessments, confidence rationale, limitations, and corrections.

Prefer `prov:wasDerivedFrom` and `prov:wasGeneratedBy` for provenance; use domain-specific predicates for semantic roles such as supports or contradicts. A source's existence does not automatically make it reliable or independent.

## Named graphs and dataset organization
Use named graphs to separate at least:
- ontology/schema graph;
- asserted source data graph;
- derived/inferred graph;
- validation report graph;
- review/assessment graph;
- historical snapshot graph.

Record graph version, generation activity, and source manifest. Do not silently mix inferred triples with direct observations. Define whether validation operates on asserted data only, a materialized inference graph, or their union.

## Mapping existing repositories and files
For each source file or record, create a source-resource record with a stable IRI, repository/path, commit or version, content hash where available, media type, retrieval timestamp, and canonical URL. Each extracted graph element should link back to the exact source resource and extraction activity. For line-addressable text, retain line/section/page selectors; for PDFs, retain page and, where possible, bounding-region selectors. For structured data, retain record key, table, row, column, or JSON Pointer.

Never claim a source supports a proposition merely because the proposition appears in the same file. Record the exact supporting passage/record and the extraction or review method.

## Validation workflow
1. Load ontology and controlled vocabularies.
2. Load asserted data and evidence/provenance records.
3. Decide whether reasoning is enabled and which entailment regime applies.
4. Validate the specified data graph against the relevant SHACL shapes.
5. Store the SHACL validation report, shapes version, data graph version, and validator/version.
6. Resolve violations or explicitly record accepted exceptions with authority, rationale, scope, and expiry.
7. Run referential-integrity and evidence-coverage checks.
8. Publish graph views with links to source records and validation status.

SHACL validation is not fact verification. It tests conformance to declared shapes. Evidence appraisal and factual review remain separate processes.

## Included artifacts
- `ontology.ttl`: example domain ontology and evidence linkage vocabulary.
- `shapes.ttl`: SHACL Core shapes for claims, evidence, sources, and review assessments.
- `example-graph.ttl`: small end-to-end example with support and contradiction.
- `mapping-contract.md`: mapping and URI conventions.
- `test-vectors.json`: conceptual integration acceptance cases.

All examples are illustrative and must be adapted to a project namespace, governance policy, and domain-specific vocabularies.


## Longitudinal comparison and differentiation

The shared ontology and SHACL shapes now include a longitudinal comparison/differentiation vocabulary, documented in [Longitudinal Concept Confusion, Comparison, and Differentiation](../longitudinal-concept-differentiation/README.md).

Important distinctions:
- Comparison opportunity likelihood is separate from mismatch likelihood.
- Mismatch likelihood is a triage estimate, not proof of different identity.
- Evidence sufficiency is separate from the final scoped differentiation outcome.
- Comparison events and assessments retain exact supporting records, source versions, selectors, method, scope, assessor, and timestamps.
- Identity assertions and concept mappings remain explicit resources. Similarity never silently becomes owl:sameAs or owl:differentFrom.
- A distinction can be valid only within a specified source version, domain, time, or identifier system.
- New distinctions trigger dependency review and correction propagation while preserving prior graph snapshots.

The example graph demonstrates two domain concepts with a shared lexical label: comparison likelihood is high, mismatch risk is assessed separately, the concepts are differentiated within cited scope, and a broader related-concept mapping is retained without asserting equivalence.

The SHACL shapes validate record structure and evidence linkage; they do not adjudicate real-world identity or concept meaning.


## Longitudinal multi-hop relationship discovery

The shared ontology and shapes also define ordered relationship paths, path steps, discovery runs, candidate relationships, composition rules, and path evaluations. These allow increasingly distant or indirect connections to become discoverable and reviewable as graph coverage grows, without treating reachability as proof of an endpoint relationship.

See [Longitudinal Multi-Hop Relationship Discovery](../longitudinal-multi-hop-relationship-discovery/README.md), its [discovery and sorting policy](../longitudinal-multi-hop-relationship-discovery/discovery-and-sorting-policy.md), and the [acceptance test vectors](../longitudinal-multi-hop-relationship-discovery/test-vectors.json). The Turtle example graph includes a three-hop, separately sourced path that remains explicitly "not a direct relationship."


## Grain-size specificity and fit-for-purpose requirements

The shared ontology and SHACL shapes now include `GranularityProfile`, `GranularityDimension`, `SpecificityRequirement`, `TolerancePolicy`, and `GranularityAssessment`. These model whether information is "close enough" for a declared task, or too coarse, over-specific, incomparable, conflicting, or indeterminate.

Fit is purpose- and dimension-specific: the same rounded value may be adequate for a rough inventory and inadequate for precision calibration. Profiles retain resolution, uncertainty, coverage, aggregation method, and aggregation loss. See [Granularity and Specificity Fit](./granularity-specificity-fit/README.md), the [assessment policy](./granularity-specificity-fit/assessment-policy.md), and [acceptance test vectors](./granularity-specificity-fit/test-vectors.json). The example graph demonstrates both outcomes for the same rounded profile.


## Longitudinal pathway awareness and progressive discovery

The pathway-awareness extension records how additional routes become known, indexed, retrievable, surfaced, reviewed, or overlooked over successive graph snapshots. It distinguishes a genuinely new path structure from an old path newly exposed by added nodes, edges, metadata, indexing, query context, or search capability.

The model adds awareness records, pathway observations, change events, index snapshots, novelty assessments, attention assessments, and revisit triggers. It preserves the distinction between:
- graph structure changing;
- the system's ability to discover that structure changing;
- a pathway becoming more visible in a particular task or interface;
- the pathway being evaluated as a supported relationship.

A pathway can become more noticeable without becoming more credible. Repeated discovery from one source or one extraction lineage is not independent corroboration. Absence from a search result is meaningful only within a declared index snapshot, coverage, method, and search boundary.

See [Longitudinal Pathway Awareness](./longitudinal-pathway-awareness/README.md), the [awareness and revisitation policy](./longitudinal-pathway-awareness/awareness-policy.md), and [acceptance test vectors](./longitudinal-pathway-awareness/test-vectors.json).


## Outcome-responsive repetition and adaptation

The extension records attempts against explicit goals and success criteria, then links observed results to decisions about continuing, varying, replacing, pausing, escalating, or stopping an approach.

It distinguishes success, partial progress, no progress, failure, external blockage, inconclusive outcomes, and outcomes not yet observable. Retries record whether they are equivalent to earlier attempts or differ in method, parameters, assumptions, inputs, timing, context, resources, scope, or measurement.

Repeated failure or no progress triggers review under a bounded, risk-scoped retry policy. A justified unchanged retry remains possible when there is a concrete reason, such as transient interruption, stochastic variation, or a corrected external blocker. Successful approaches can continue when success criteria remain met and monitoring shows no regression. Partial progress is measured rather than flattened into success or failure.

See [Outcome-Responsive Repetition](./outcome-responsive-repetition/README.md), the [adaptation and retry policy](./outcome-responsive-repetition/adaptation-policy.md), and [acceptance test vectors](./outcome-responsive-repetition/test-vectors.json).

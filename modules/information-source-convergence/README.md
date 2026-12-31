# Information-Source Convergence, Cross-Observation, and Knowledge Parity

**Status:** Draft v1.0.0  
**Branch:** \`draft/information-source-convergence-parity-v1\`

## Purpose

Represent how information sources and their collections grow over time, increasingly observe one another's information, cross-check claims, and potentially converge in coverage, terminology, structured facts, references, and analytical conclusions.

The model covers large centralized collections and distributed sources alike: libraries, archives, government databases, research institutions, public registries, repositories, news organizations, standards bodies, and aggregators.

It treats convergence as an observable trend to measure—not a guaranteed law, not proof of truth, and not a reason to erase disagreement.

## Core entities

- **InformationSource:** an organization, system, repository, service, or maintained source.
- **InformationCollection:** a bounded collection maintained by a source.
- **InformationObject:** a document, dataset, record, publication, image, code artifact, or other information unit.
- **Claim:** a proposition about the world or about another information object.
- **CollectionSnapshot:** a dated, versioned observation of collection contents and coverage.
- **Observation:** a source's recorded observation, extraction, citation, or analysis of another source/object/claim.
- **CrossCheck:** a comparison of claims or records, including method, outcome, and evidence.
- **LineageRelation:** provenance, derivation, copying, syndication, shared dataset, or other dependency.
- **ParityAssessment:** a scoped, time-bounded comparison of source coverage or claim alignment.
- **TrendAssessment:** a longitudinal assessment of growth, cross-observation, parity, disagreement, or quality.

## Growth over time

Each snapshot should record:
- source and collection identifiers;
- observation timestamp and valid-time interval, if known;
- source version, commit, edition, or snapshot identifier;
- item counts by type and subject where available;
- coverage scope, known exclusions, language, geography, and temporal range;
- acquisition, retention, deletion, correction, and migration events;
- completeness estimate and method;
- provenance and reproducibility metadata.

Track both absolute collection growth and normalized growth. Raw counts can rise simply because a source ingests duplicates, fragments, or low-value records. Distinguish new unique information, new copies, new versions, corrected information, and newly linked references.

## Cross-observation and cross-checking

Record the direction and nature of each observation:
- citation/reference;
- data ingestion or replication;
- independent verification;
- claim comparison;
- correction or contradiction notice;
- shared analysis or joint publication;
- API/metadata synchronization;
- common upstream dependency;
- review of another source's methodology.

A cross-check must preserve the exact claim or record versions compared, method, time, result, evidence, and limitations. Outcomes include MATCH, PARTIAL_MATCH, CONFLICT, NOT_COMPARABLE, INSUFFICIENT_EVIDENCE, and SUPERSEDED.

## Parity is multidimensional

Measure separately:
1. **Collection coverage parity:** overlap in subjects, time ranges, geographies, languages, and record types.
2. **Metadata parity:** agreement in identifiers, dates, names, classifications, and schemas.
3. **Claim parity:** alignment of proposition wording, scope, units, conditions, and qualifiers.
4. **Evidence parity:** availability and quality of supporting evidence.
5. **Reference parity:** whether sources point to the same underlying primary materials and versions.
6. **Analytical parity:** whether methods, assumptions, and conclusions are comparable.
7. **Update parity:** how quickly corrections and new information propagate.
8. **Provenance parity:** whether lineage and source dependencies are recorded to comparable levels.

Never reduce these dimensions to one undifferentiated score by default. A source can have broad collection overlap but low evidence quality, or aligned conclusions but weak source independence.

## Independence, copying, and common-mode error

Agreement among sources is stronger evidence when the sources are genuinely independent in the relevant respect. Model source lineage and dependence:
- copied or syndicated content;
- shared upstream datasets;
- common ownership or editorial control;
- shared authors, instruments, methods, or vendors;
- shared standards or definitions;
- independent collection and verification.

Ten websites repeating one wire report are not ten independent confirmations. A large central repository may aggregate many sources but still inherit their errors. Track both source count and independent evidence-family count.

## Trend interpretation

For each metric, store observations at repeated time points, denominator, scope, method, uncertainty, missingness, and revision history. A trend may be increasing, decreasing, stable, mixed, or indeterminate. Use comparable snapshots and account for changing scope, source entry/exit, schema migration, and revised definitions.

The hypothesis that major collections become more mutually aligned over time is testable. It may hold in some domains and periods but not others. New discoveries, language differences, changing classifications, corrections, political or institutional incentives, and source specialization can increase disagreement while improving accuracy.

## Quality and integrity safeguards

- Agreement is not proof of truth; disagreement is not proof that one source is defective.
- Preserve minority findings, uncertainty, unresolved conflicts, and historical versions.
- Never silently overwrite earlier claims or collection snapshots.
- Separate direct observation, quotation, extraction, inference, and editorial interpretation.
- Distinguish source independence from source reputation, size, popularity, or institutional prestige.
- Detect circular citations and shared upstream dependencies.
- Track correction latency and whether corrections reach derivative collections.
- Avoid equating missing information with negative evidence.
- Report coverage and sampling limitations.
- Keep provenance, licenses, privacy, access controls, and lawful retention constraints.
- Do not infer coordinated deception merely from convergence or divergence.

## Suggested metrics

For comparable source sets A and B, collection overlap can be measured with Jaccard similarity:
\`|A ∩ B| / |A ∪ B|\`.

For claim alignment, use a defined, domain-appropriate comparison that checks entity identity, predicate, object, units, time, geography, qualifiers, and evidence—not just text similarity.

For independent corroboration, group observations by lineage/dependency cluster before counting confirmations.

For update parity, measure the distribution of time between a verified source correction and its appearance in dependent collections.

Every metric must publish its denominator, sampling frame, exclusions, time window, and known uncertainty.

## Integration and outputs

- \`ontology.ttl\`: RDF/OWL vocabulary.
- \`shapes.ttl\`: SHACL data quality constraints.
- \`metrics-and-trends.md\`: operational definitions and trend rules.
- \`test-vectors.json\`: scenarios for convergence, dependency, drift, and correction.
- \`example-graph.ttl\`: small illustrative graph with independent and dependent sources.

Integrate with the repository inventory, records-search engine, provenance/versioning, causal-inference, fact-checking, and knowledge-graph modules. Use append-only snapshots and explicit source/version identifiers.

# Grain-Size Specificity and Fit-for-Purpose Requirements

## Purpose

Define how an OWL/Turtle knowledge graph expresses whether information is specific or granular enough for a particular use: when it is "close enough", when it is "not close enough", and when no valid comparison can yet be made.

The central rule is:

> Granularity adequacy is a scoped relationship between a represented resource, a requirement, a purpose, and a tolerance policy. It is not an intrinsic property of the resource and not a universal similarity score.

The same representation may be adequate for a broad overview and inadequate for a fine-grained decision. A more detailed representation is not automatically more accurate, more trustworthy, or more appropriate.

## What must be distinguished

- **Granularity / grain size:** the size or level of the units represented (e.g. city vs. street; year vs. day; family vs. species).
- **Specificity:** how narrowly or precisely a statement identifies a value, category, entity, interval, or condition.
- **Resolution:** the smallest difference the source or representation can distinguish.
- **Precision:** repeatability or numerical detail; extra decimal places do not prove accuracy.
- **Accuracy:** closeness to the true or reference value, requiring independent evidence.
- **Coverage/completeness:** which members, intervals, regions, cases, or attributes are included.
- **Uncertainty:** known limits, error bounds, ambiguity, and missing information.
- **Aggregation loss:** detail irretrievably discarded by summarization, rounding, grouping, or roll-up.
- **Purpose/tolerance:** what level of detail is needed for the decision and what deviations are acceptable.

Never substitute one of these for another. In particular, a highly precise but inaccurate value is not fit merely because it has many digits.

## Granularity dimensions

Assess each applicable dimension independently. Examples include:

- Spatial: country, region, city, street, parcel, coordinates, measurement footprint.
- Temporal: century, year, month, day, instant, interval, event sequence.
- Numeric: order of magnitude, integer, decimal resolution, significant figures, measurement range.
- Taxonomic/conceptual: broad domain, category, family, genus, species, specific subtype.
- Categorical: broad class, subcategory, enumerated state, exact code.
- Textual: topic, section, paragraph, sentence, exact span or token.
- Identity: class of entity, candidate identity, uniquely resolved identifier, versioned identity assertion.
- Causal: broad contributing factor, mechanism, individual causal step, quantified effect.
- Provenance: source family, document, version, page, paragraph, exact record/field.
- Functional/process: system, subsystem, stage, operation, parameter, executable step.
- Organizational: sector, organization, unit, role, individual authorized actor.

Do not assume a universal ordering between dimensions or vocabularies. "More specific" in one dimension may be irrelevant or misleading in another.

## Requirement model

For every comparison, record:
1. The resource/profile being assessed and its version.
2. The dimension(s) relevant to the task.
3. The target and/or minimum/maximum acceptable granularity for each dimension.
4. Units, coordinate/time reference systems, category scheme, and vocabulary version where applicable.
5. Required coverage and acceptable uncertainty.
6. The purpose and consequence of the intended decision.
7. The tolerance policy, including boundary behavior.
8. Evidence and exact locators supporting the represented profile.
9. Assessor, assessment time, rationale, and known limitations.

Requirements should be stated before looking at the candidate whenever practical, to reduce moving the goalposts. If requirements change, version them and reassess; do not overwrite the prior assessment.

## Fit outcomes

Use the following controlled outcomes, always scoped to a purpose and relevant dimension:

- `exact_match`: representation meets the target resolution and scope exactly.
- `within_tolerance`: difference is inside a declared, justified tolerance and does not change the task-relevant conclusion.
- `coarser_but_adequate`: representation is less detailed than the target but demonstrably preserves everything needed for the declared decision.
- `too_coarse`: aggregation or resolution hides distinctions needed by the task.
- `over_specific_or_false_precision`: detail exceeds what the evidence supports, creates misleading precision, or introduces unsupported specificity.
- `incomparable`: dimensions, units, schemes, scopes, or reference systems cannot be validly compared.
- `conflicting`: sources or profiles disagree in a way that cannot be resolved by tolerance or scope alignment.
- `indeterminate`: evidence or metadata is insufficient to decide.
- `not_fit_for_purpose`: an overall task-level result when one or more mandatory dimensions fail.

"Close enough" is not a synonym for exact, true, or interchangeable. It means the declared deviation is acceptable for the specific task, and the evidence shows that the decision remains stable within the permitted boundary.

## Decision procedure

1. Identify the actual decision or question. Do not start from a generic demand for maximum detail.
2. Declare required dimensions and granularity before comparing candidates.
3. Normalize units, coordinate reference systems, temporal zones/calendars, category schemes, and versioned vocabularies.
4. Compare represented resolution, coverage, uncertainty, and aggregation loss against each requirement.
5. Test boundary cases: values at, just inside, and just outside the tolerance.
6. Check whether plausible values hidden by rounding or aggregation could change the decision.
7. Evaluate each dimension independently; do not average a failed mandatory dimension away with strong performance elsewhere.
8. Record a dimension-level result and an overall task result, with evidence and rationale.
9. Preserve the source representation and prior assessment. Reassess when evidence, requirements, purpose, or policy changes.

## Critical safeguards

- A coarser value can be adequate for a broad task but inadequate for a fine task.
- A finer-grained value is not necessarily more accurate or better evidenced.
- Missing detail is not permission to invent a narrower value.
- Do not infer exact dates from years, street addresses from city names, species from family membership, or exact identities from category matches.
- Do not treat category hierarchy as equivalence. A parent category is not the same as any child category.
- Do not use average/mean values where distribution, outliers, or boundary cases matter.
- Do not compare numeric values without units, scale, and uncertainty.
- Do not treat a rounded interval as a point value.
- Do not use a single numeric tolerance across dimensions or domains.
- "Unknown", "not applicable", and "not measured" are distinct states.
- Tolerance must not be widened merely to make a candidate pass.
- If a required dimension is missing or incomparable, fail closed or explicitly return indeterminate according to the task's risk.
- A SHACL-conforming profile is structurally valid; SHACL does not prove its source accuracy or fitness for a real-world purpose.

## OWL / Turtle / SHACL mapping

The shared ontology introduces:
- `GranularityProfile`: versioned representation profile.
- `GranularityDimension`: declared dimension such as temporal or spatial.
- `SpecificityRequirement`: purpose-specific target/minimum/maximum.
- `TolerancePolicy`: boundary and acceptable-deviation rules.
- `GranularityAssessment`: evidence-linked fit outcome.

SHACL checks required dimensions, profile versions, declared requirements, tolerance scope, controlled outcomes, evidence, and rationale. Domain-specific ordering and numeric interval arithmetic remain explicit policy or application logic; SHACL Core is not treated as a universal reasoning engine.

See [discovery and evaluation guidance](./assessment-policy.md) and [acceptance test vectors](./test-vectors.json). The shared [Turtle example graph](../owl-turtle-shacl-kg-linkage/example-graph.ttl) demonstrates one rounded representation that is adequate for rough inventory but too coarse for precision calibration.


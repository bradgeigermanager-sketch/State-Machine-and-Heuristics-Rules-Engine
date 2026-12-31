# Granularity Assessment Policy

## Default assessment record

Every assessment should identify a resource version, a granularity profile per applicable dimension, the task requirement, tolerance policy, source evidence, and a time-bounded rationale. Requirements and tolerance policies must be versioned and approved by the relevant domain authority.

## Dimension-specific comparison

| Dimension | Required normalization | Common failure |
|---|---|---|
| Spatial | Units, coordinate reference system, geocoding precision, footprint | Treating city centroid as an exact address |
| Temporal | Calendar, time zone, precision, interval semantics | Treating a year as an exact date |
| Numeric | Units, scale, rounding mode, significant figures, uncertainty | Treating rounded value as exact |
| Taxonomic | Named taxonomy and version, parent/child relations | Treating a parent class as one specific child |
| Categorical | Code system/version and mapping status | Equating similar labels from different schemes |
| Textual | Source version and exact span | Treating topic similarity as sentence-level support |
| Identity | Identifier authority, scope, validity, evidence | Treating matching attributes as identity |
| Causal | Mechanism, direction, time, effect size, alternatives | Treating broad correlation as a specific mechanism |
| Provenance | Source/version and exact locator | Treating same-document presence as exact support |
| Functional | System boundary, stage, operation, parameter | Treating system-level description as step-level procedure |

## Boundary testing

For every numeric or ordered tolerance, test at least:
- exactly on the acceptance boundary;
- just inside the boundary;
- just outside the boundary;
- unknown or missing measurement;
- unit conversion and rounding edge cases;
- a case where the permitted interval crosses a task decision boundary.

For categorical or hierarchical granularity, test:
- exact same category and scheme version;
- valid parent/child relation;
- sibling categories;
- unrelated categories;
- deprecated or unmapped terms;
- a category mapping that is many-to-one or one-to-many.

For temporal and spatial data, test interval overlap, coordinate reference conversion, uncertainty footprints, and cases where coarse geographies/times overlap multiple candidate answers.

## Aggregation and roll-up

An aggregate is adequate only if the task's required properties survive aggregation. Record the aggregation operator, source population, coverage, missingness, weighting, and known information loss. Mean, median, sum, range, and category roll-up are not interchangeable. Preserve source distributions and raw observations when the downstream task may need them.

## Task-level outcome

A task may declare mandatory and optional dimensions:
- Any mandatory dimension with `too_coarse`, `incomparable`, `conflicting`, or `indeterminate` blocks a positive fit conclusion unless an explicit exception is authorized.
- Optional dimensions may be reported as unknown/not applicable without blocking, provided this was declared in advance.
- `coarser_but_adequate` requires a rationale showing that relevant distinctions are preserved for the actual decision.
- `within_tolerance` requires a defined tolerance and evidence that the decision is stable inside it.
- `over_specific_or_false_precision` blocks reliance on unsupported detail even if the displayed value looks precise.

Do not average outcomes across dimensions. Report the vector of dimension-level results plus the task-level decision.

## Reassessment triggers

Reassess when:
- the task or consequence changes;
- a new source reveals finer/coarser resolution;
- measurement uncertainty changes;
- a vocabulary, taxonomy, unit, or coordinate system is revised;
- aggregation or transformation logic changes;
- a boundary case reveals the result is not stable;
- an error/correction affects a profile or evidence item.

Keep historical profiles and assessments append-only. A new result supersedes or qualifies an earlier one; it does not rewrite what was known at the earlier time.

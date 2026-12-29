# Initial cross-domain review benchmark catalog

## Scope

This catalog is a deliberately small, synthetic smoke-test and curation seed set. It is not a representative evaluation dataset, an externally validated gold standard, a performance ranking, or a personnel assessment. It now contains one introductory seed case and one additional challenge case per domain (14 total across seven domains). This is enough to exercise multiple case records, difficulty metadata, candidate/reference separation, criterion coverage, and lifecycle governance; it is not enough to estimate stable reviewer performance.

## Domain inventory

| Domain | Rubric | Benchmark case | Main evaluation focus |
|---|---|---|---|
| Research evaluation | `research-evaluation.rubric.json` | `research-evaluation.case.json` | Question fit, evidence support, generalizability and limitations |
| Source verification | `source-verification.rubric.json` | `source-verification.case.json` | Provenance, passage-level support, date/version/context |
| Factual accuracy | `factual-accuracy.rubric.json` | `factual-accuracy.case.json` | Proposition scope, corroboration, temporal accuracy |
| Logical reasoning | `logical-reasoning.rubric.json` | `logical-reasoning.case.json` | Inference validity, premise support, alternatives |
| Mathematical reasoning | `mathematical-reasoning.rubric.json` | `mathematical-reasoning.case.json` | Method selection, calculation, units and assumptions |
| Workflow compliance | `workflow-compliance.rubric.json` | `workflow-compliance.case.json` | Required-step evidence, authority/scope, exception states |
| Uncertainty handling | `uncertainty-handling.rubric.json` | `uncertainty-handling.case.json` | Epistemic labels, absence versus negative, conflict preservation |

## Loading the catalog

From the repository root:

```bash
PYTHONPATH=modules/workflow-registry/python python -m review_benchmark_catalog \
  --database ./review-benchmarks.sqlite \
  --examples-dir modules/workflow-registry/examples/review-benchmarks \
  --actor-ref catalog-loader \
  --created-at 2026-12-28T12:00:00Z
```

The loader registers all rubric and case files as DRAFT records. It does not approve, retire, publish, or score them. Use a fresh database for a clean seed run; duplicate immutable references are rejected rather than overwritten. A distinct authorized human governance process must approve each record. The example actor reference is an identifier supplied by the caller, not an authenticated identity.

## Candidate and evaluator separation

Candidate packets contain only the task prompt and supplied synthetic materials. Reference positions and rationale references are removed by the registry's default benchmark read. The explicit reference read is intended for an evaluator-controlled environment only. This behavior is a data-shaping convenience, not a security boundary: production deployments must enforce access controls outside this library and must not expose the SQLite database or evaluator APIs to candidates.

## Interpretation requirements

- Reference positions are scoped to the exact case version, criterion, rubric version, domain, and supplied materials.
- Reference rationales explain the position and its limits. They are not a universal answer key for materially different contexts.
- Alternative interpretations should be recorded with evidence and reasoning, not automatically marked wrong because they differ from a reference label.
- A missing source, unperformed test, unavailable record, or absent measurement is not a negative finding.
- A correct arithmetic result does not validate an unsupported premise; soundness and calculation should remain distinct.
- A procedural record that says unavailable, skipped, or not assessed cannot silently become completed.
- Cases are intentionally simple. Continue expanding each domain with balanced introductory, intermediate, and advanced cases, including unknown, conflicting, unavailable, not assessed, not applicable, and inconclusive states. The current challenge matrix includes explicit examples of several of these states, but not every state in every domain.
- Do not compare reviewers on one case or use these cases to infer competence. Calibration needs a broader, balanced, independently adjudicated sample and domain-specific interpretation.

## Future expansion gates

Before treating any domain collection as operational, add:
1. balanced multiple cases across difficulty levels and subskills in every domain;
2. edge cases for unknown, conflicting, unavailable, not assessed, not applicable, and inconclusive states;
3. source provenance and reproducible evidence packages;
4. independent adjudication by qualified domain reviewers;
5. documented acceptable alternatives and dissent;
6. review of rubric clarity, applicability, and construct coverage;
7. sample-size and selection rationale for any agreement statistic;
8. privacy, licensing, access, retention, and benchmark-contamination controls;
9. explicit human approval of every rubric and benchmark version.

The initial catalog is a registry integration fixture and a starting point for governed curation—not a claim that these domains have been comprehensively benchmarked.

## Challenge matrix v1.0.0

The file `examples/review-benchmarks/cross-domain-challenge-matrix.case-matrix.json` adds one case for each of the seven domains. Matrix cases carry evaluator-only `benchmark_metadata`:
- `difficulty`: INTRODUCTORY, INTERMEDIATE, or ADVANCED;
- `challenge_tags`: explicit dimensions under test;
- `acceptable_alternatives`: examples of defensible interpretations;
- `adjudication_notes`: boundaries against overclaiming;
- `dissent_policy`: preserve reasoned disagreement rather than forcing a single answer.

The loader accepts individual `*.case.json` files and `*.case-matrix.json` bundles. Evaluator metadata is removed from default candidate reads together with reference positions and rationales. This is still data shaping, not an access-control boundary. The current expansion is intentionally uneven (two advanced cases and five intermediate cases); it does not yet provide a balanced difficulty distribution or full state coverage across all domains.

## Coverage matrix v1.0.0

`examples/review-benchmarks/coverage-matrix.json` declares the seven domain rubrics, required criterion references, and six evidence states: UNKNOWN, CONFLICTING, UNAVAILABLE, NOT_ASSESSED, NOT_APPLICABLE, and INCONCLUSIVE.

Generate a descriptive report from the repository root:

```bash
PYTHONPATH=modules/workflow-registry/python python -m review_benchmark_coverage \
  --examples-dir modules/workflow-registry/examples/review-benchmarks
```

The report:
- counts cases by difficulty;
- checks each domain criterion against case reference-answer mappings;
- counts evidence-state scenarios only when an individual case explicitly carries a mapped challenge tag;
- reports `SEED_COVERED`, `PARTIAL`, and `NOT_COVERED` dimensions and lists gaps individually;
- explicitly marks itself as neither validation nor a competence measure.

Important: a generic `states_to_test` list in evaluator metadata does not count as scenario coverage. For example, merely saying a case could test NOT_APPLICABLE does not mean the candidate packet actually exercises that state. Two cases are only a minimum seed threshold for reporting; they do not establish representativeness, independent adjudication, or construct validity.

Current state coverage is intentionally incomplete: UNKNOWN, UNAVAILABLE, and NOT_ASSESSED have one tagged case each; CONFLICTING has three; NOT_APPLICABLE and INCONCLUSIVE have none. These are concrete next-case priorities, not a quality score.

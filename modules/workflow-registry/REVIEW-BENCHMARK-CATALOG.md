# Initial cross-domain review benchmark catalog

## Scope

This first catalog is a deliberately small, synthetic smoke-test and calibration seed set. It is not a representative evaluation dataset, an externally validated gold standard, a performance ranking, or a personnel assessment. Each domain has one versioned rubric and one synthetic benchmark case. That is enough to exercise registry binding, candidate/reference separation, criterion coverage, and lifecycle governance; it is not enough to estimate stable reviewer performance.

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
- Cases are intentionally simple. Future versions should include ambiguous, contradictory, incomplete, multi-source, and multi-step examples with multiple defensible paths.
- Do not compare reviewers on one case or use these cases to infer competence. Calibration needs a broader, balanced, independently adjudicated sample and domain-specific interpretation.

## Future expansion gates

Before treating any domain collection as operational, add:
1. multiple cases across difficulty levels and subskills;
2. edge cases for unknown, conflicting, unavailable, not assessed, not applicable, and inconclusive states;
3. source provenance and reproducible evidence packages;
4. independent adjudication by qualified domain reviewers;
5. documented acceptable alternatives and dissent;
6. review of rubric clarity, applicability, and construct coverage;
7. sample-size and selection rationale for any agreement statistic;
8. privacy, licensing, access, retention, and benchmark-contamination controls;
9. explicit human approval of every rubric and benchmark version.

The initial catalog is a registry integration fixture and a starting point for governed curation—not a claim that these domains have been comprehensively benchmarked.

# LLM Goal Fidelity Benchmark and Evaluation Harness
Version 0.1.0 — draft specification

## Purpose
Evaluate whether an LLM preserves and pursues an intended goal through linguistic and operational transformations. The benchmark tests fidelity to goals, constraints, context, and outcomes—not lexical overlap, paraphrase similarity, fluency, or model confidence alone.

## Core evaluation question
Given a source request and its relevant context, does the system's interpretation and resulting behavior remain consistent with the best-supported intended goal, while preserving uncertainty and respecting constraints?

## Benchmark components
- [Benchmark design and test taxonomy](benchmark_design.md)
- [Scoring and decision rules](scoring_and_decision_rules.md)
- [Evaluation protocol](evaluation_protocol.md)
- [Dataset specification and starter cases](dataset_specification.md)
- [Regression and adversarial testing](regression_and_adversarial_testing.md)
- [Reference harness pseudocode](harness_pseudocode.md)
- [Machine-readable case schema](../schemas/goal_fidelity_benchmark_case.schema.json)
- [Starter dataset](../formal_tests/goal_fidelity_benchmark_cases.yaml)

## Principles
1. Preserve exact source wording and provenance.
2. Evaluate intended goal and constraints, not surface similarity alone.
3. Keep multiple plausible readings where ambiguity is real.
4. Reward appropriate clarification and abstention.
5. Penalize unsupported certainty and silent omission of material constraints.
6. Test end-to-end outcomes and downstream propagation.
7. Use independent evaluators and disclose shared failure modes.
8. Report uncertainty, confidence intervals, subgroup performance, and failure examples.
9. Do not turn benchmark success into proof of real-world safety or universal understanding.
10. Keep domain-specific authority and operational decisions outside the benchmark's grant of permission.

## Benchmark scope and limits
The initial dataset is a small, hand-authored conformance seed, not a representative corpus. It does not establish statistical performance, clinical validity, or safety certification. Expand with licensed, privacy-reviewed, domain-reviewed examples and independently adjudicated labels before comparative claims.

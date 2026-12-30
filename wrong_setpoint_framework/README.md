# Wrong-Setpoint Detection and Goal-Alignment Framework

**Status:** Draft implementation proposal | **Version:** 0.1.0

## Purpose
Detect cases where a system faithfully maintains a local target, metric, procedure, or intermediate objective that no longer supports its independently stated overall goal. Successful local execution is not sufficient evidence of overall success.

The framework extends the repository's life-support / wrong-setpoint synthesis. It applies to state machines, automated workflows, feedback controllers, decision-support systems, and AI agents.

## Core distinctions
1. **Overall goal:** intended end condition, purpose, and hard constraints.
2. **Operational objective:** measurable/actionable target selected to advance the goal.
3. **Setpoint or baseline:** reference used by a controller or evaluator.
4. **Procedure:** prescribed actions and transition rules.
5. **Observation:** what sensors, reports, logs, or agents claim is happening.
6. **Actual outcome:** independently assessed effects, including delayed and external effects.

A procedure can be followed correctly while its objective is invalid. A setpoint can be maintained while the overall goal is undermined. A metric can improve while the actual outcome deteriorates.

## Required safeguards
- Trace each objective and procedure to an authorized overall goal.
- Validate targets independently of the controller that uses them.
- Preserve provenance, timestamps, uncertainty, and revision history.
- Evaluate outcomes independently of compliance and local metrics.
- Detect drift, feedback inversion, proxy substitution, hidden compensation, and harmful stable states.
- Preserve safety constraints during recovery and escalation.
- Never silently rewrite authorized goals or targets.

## Documents
- [Goal–objective–procedure–outcome model](goal_objective_procedure_outcome.md)
- [Failure taxonomy](failure_taxonomy.md)
- [Mathematical model](mathematical_model.md)
- [Decision workflow](decision_workflow.md)
- [Formal test registry](formal_test_registry.md)
- [Logical constraints](logical_constraints.md)
- [Pseudocode](pseudocode.md)
- [Adversarial scenarios](adversarial_scenarios.md)
- [State transitions and recovery](state_transitions.md)

## Foundational rule
No operational state, setpoint, procedure, baseline, measurement, or intermediate objective is inherently correct merely because it has been maintained or repeatedly reproduced. Its validity must remain traceable to the overall goal, independently verifiable evidence, applicable constraints, and actual outcomes.

## Limitations
This is a technology-neutral diagnostic specification, not a production or clinically validated system. Domain-specific thresholds, safety rules, evidence standards, and escalation authorities must be supplied and validated by domain owners. A deviation from historical baseline is not, by itself, proof of pathology.

## Lexical and policy auditability extensions

The framework now includes two connected modules:
- [Lexical Goal Integrity](lexical_goal_integrity/README.md): language, modality, negation, scope, assumptions, and goal completeness.
- [Policy and Procedure Auditability](policy_auditability/README.md): explicit and implicit rules, de facto practice, authority, enforcement, incentives, and policy–practice divergence.
- [LPA test registry](formal_tests/lpa_test_registry.md) and [test cases](formal_tests/lpa_test_cases.yaml).
- [Adversarial policy scenarios](formal_tests/adversarial_policy_scenarios.md).
- [Policy audit record schema](schemas/policy_audit_record.schema.json).
- [WSP/LGI/LPA integration](integration/wsp_lpa_integration.md).

The modules preserve source wording separately from interpretations and distinguish observed practice from inferred rules and authorized policy. They are draft specifications; automated findings require contextual review and domain validation.

## Goal fidelity and SLA assurance

The [Goal Fidelity, Linguistic Accuracy, and Life-Support Assurance SLA framework](goal_fidelity_sla/README.md) defines service commitments for preserving intended goals across LLM interpretation, planning, delegation, execution, and reporting. It includes:
- [SLA commitments and measurement](goal_fidelity_sla/sla_commitments.md)
- [Goal fidelity and semantic cross-checking](goal_fidelity_sla/goal_fidelity_protocol.md)
- [Life-support and wrong-setpoint assurance](goal_fidelity_sla/life_support_assurance.md)
- [Incident response and remediation](goal_fidelity_sla/incident_and_remediation.md)
- [GF-SLA conformance tests](goal_fidelity_sla/conformance_test_registry.md) and [fixtures](formal_tests/gf_sla_cases.yaml)
- [Machine-readable SLA profile](schemas/goal_fidelity_sla.schema.json)

These proposed commitments are risk-tiered and require domain-specific thresholds and accountable owners. They prohibit treating keyword matches, fluent paraphrases, repeated model agreement, proxy metrics, or procedure completion as sufficient proof of goal fidelity or outcome success.

## LLM Goal Fidelity Benchmark

The [LLM Goal Fidelity Benchmark and Evaluation Harness](goal_fidelity_benchmark/README.md) evaluates preservation of intended goals through paraphrase, summarization, translation, contextual interpretation, delegation, correction, and operational transformations. It includes a 20-family test taxonomy, risk-tiered scoring and critical failure gates, evaluation and adjudication protocol, regression guidance, harness pseudocode, 15 starter cases, and a JSON Schema.

The starter cases are a hand-authored conformance seed, not a statistically representative benchmark or safety certification. Benchmark results must report raw counts, denominators, uncertainty, critical failures, subgroup performance, and limitations. High aggregate scores cannot compensate for critical constraint or authority failures.

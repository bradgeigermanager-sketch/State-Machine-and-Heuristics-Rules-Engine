# Life-Support and Wrong-Setpoint Assurance
Version 0.1.0 — draft

## Generalized lesson
Life-support systems illustrate why local stability, target tracking, and procedural compliance cannot independently establish safety or success. A controller may faithfully maintain an incorrect setpoint; sensors may be biased or degraded; compensatory mechanisms may conceal deterioration; a familiar baseline may itself be harmful; and a feedback loop may reinforce the condition it should correct.

For LLMs and goal-directed workflows, analogous failures occur when:
- an extracted goal omits a critical constraint;
- a proxy becomes the operational target;
- an interpretation is repeatedly reused until it appears authoritative;
- feedback rewards fluent agreement rather than accurate correction;
- a summary hides a caveat or affected party;
- a model treats an unintended intermediate state as the desired endpoint.

These are structural analogies, not claims that language models are physiological controllers.

## Assurance obligations
1. **Independent goal validation:** validate the goal and constraints independently of the component optimizing them.
2. **Setpoint provenance:** record who established each target, on what authority, using which evidence, and when it expires or must be reviewed.
3. **Sensor/observation integrity:** identify source, freshness, uncertainty, missingness, conflicts, and known failure modes of each observation.
4. **Feedback integrity:** verify that corrective signals move the system toward the validated goal rather than toward a proxy or a defended pathological state.
5. **Compensation detection:** look for rising effort, workarounds, hidden costs, delayed harm, and cross-system effects despite apparently stable metrics.
6. **Baseline challenge:** compare with independently justified reference states, not only historical averages or recent successful operation.
7. **Safe degradation:** define domain-specific safe modes, stop conditions, escalation owners, and recovery evidence before operation.
8. **Recovery verification:** require independent evidence that the harmful condition has ended and that correction has not created another failure.
9. **Revalidation triggers:** reopen goal and setpoint validation after context changes, repeated exceptions, unexplained drift, contradictory evidence, model updates, or adverse outcomes.

## LLM-specific translation
- Treat prompt, system instruction, retrieved context, tool output, memory, and generated summary as distinct sources with provenance.
- Do not let repeated model-generated interpretations become independent evidence.
- Detect when optimization pressure (speed, brevity, user satisfaction, completion rate) conflicts with fidelity, uncertainty disclosure, or safety.
- Preserve unresolved conflicts; do not synthesize false consensus.
- Re-check the original goal after each major transformation: extraction, planning, delegation, execution, summarization, and reporting.

## Stop and escalation
This document defines assurance concepts only. It does not prescribe medical treatment, device settings, physiological thresholds, or emergency operating procedures. In a real life-support environment, use the approved device instructions, applicable standards, qualified operators, and authorized emergency procedures. An LLM must not improvise a setpoint or override a safety interlock.

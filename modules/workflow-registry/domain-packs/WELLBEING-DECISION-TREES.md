# Wellbeing and symptom-assessment decision-tree set

## Purpose and status

This domain pack contains five illustrative, non-diagnostic decision trees for structuring a conversation or human assessment about stress, pain, discomfort, sickness, and possible urgent warning signs. They are not diagnostic algorithms, treatment instructions, medical devices, or substitutes for emergency services or qualified clinical judgment.

## Included trees

1. `acute-safety-screen.example.json` — first-pass emergency warning-sign and rapid-worsening screen.
2. `pain-assessment.example.json` — pain onset/change, severity in the person's own terms, and functional impact.
3. `stress-distress-assessment.example.json` — immediate safety, functional impact, persistence, support, and reassessment.
4. `sickness-systemic-symptoms.example.json` — emergency signs, worsening, hydration/function, and contextual vulnerability.
5. `discomfort-environmental-context.example.json` — injury/exposure/environmental context, persistence, and impact.

## Shared evaluation principles

- Begin with immediate safety. Do not make a person finish a questionnaire before seeking emergency help when immediate danger is apparent.
- Record whose report is being captured, whether information is self-reported or observed, when it was observed, and any limitations.
- Separate the symptom itself from its possible cause, diagnosis, severity interpretation, and the next action.
- Ask about onset, duration, pattern, change from baseline, location (where relevant), associated symptoms, triggers/exposures, and functional impact as applicable.
- Preserve the person's own description. Numeric scales may supplement but must not replace narrative or functional information.
- Ask what the person needs, what support or accommodations would help, and whether the current environment is contributing.
- Reassess when symptoms change. A prior low-concern assessment is not permanently valid.
- Treat unknown, conflicting, not assessed, unavailable, and inconclusive information as unresolved—not as a negative finding or evidence that the person is safe.
- Do not infer deception, exaggeration, diagnosis, intent, cause, or lack of need from demeanor, communication style, silence, disability, unfamiliarity, or missing records.
- Keep personal information limited to what is necessary, protect confidentiality, and record consent/authority for sharing where applicable.

## Safety and clinical governance

The emergency-warning examples are not exhaustive. Local emergency pathways and current clinical standards must be verified. If the person may be in immediate danger, seek local emergency assistance immediately. For stress/distress, immediate risk or inability to remain safe requires an appropriate crisis/emergency response, not an automated score.

Before operational use, each tree requires review by qualified clinicians and relevant safety, accessibility, privacy, and legal reviewers. Adaptation must account for age, communication needs, disability, pregnancy, chronic conditions, medication/substance exposure, cultural context, and local service availability without making assumptions about any individual.

The trees deliberately do not produce diagnoses, prescribe treatment, determine fitness, assess credibility, or automatically classify a person as low risk. A terminal route indicates a suggested human handoff or reassessment process, not a medical conclusion.

## Test coverage

`tests/test_wellbeing_decision_trees.py` validates every tree with the existing decision-tree compiler, checks that unresolved answers route to pause/escalation, and confirms that the examples do not claim diagnostic or automated treatment authority.


## Cross-cutting assessment trees

The companion `WELLBEING-CROSS-CUTTING-TREES.md` adds six further trees:

6. `contributing-context.example.json` — possible physical, psychological, environmental, social, medication-related, and situational contributors, without causal assumptions.
7. `severity-and-visibility.example.json` — reported experience and functional impact versus outward signs or measurements.
8. `cumulative-symptom-burden.example.json` — multiple symptoms and combined/interacting effects.
9. `delayed-onset-and-change.example.json` — delayed onset, recurrence, worsening, and stale prior assessments.
10. `evidence-type-and-findings.example.json` — self-report, direct observation, measurement, and other sourced findings kept distinct.
11. `intervention-response.example.json` — whether an intervention occurred and what response followed, without assuming causation or refusal.

These trees complement the initial five; they are not a required linear questionnaire. The acute safety screen remains the first safety gate where immediate danger may be present. All trees are illustrative and non-diagnostic, preserve uncertainty, and require qualified clinical review before operational use.

Tests: `tests/test_wellbeing_crosscutting_trees.py`.

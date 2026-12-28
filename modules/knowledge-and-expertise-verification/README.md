# Knowledge, Familiarity, Competence, and Expertise Verification

**Status:** Draft module, version 1.0.0  
**Branch:** `draft/knowledge-expertise-verification-v1`

## Purpose

Provide an evidence-aware model for deciding what a person, agent, or system is reasonably expected to know, what they have encountered, what they can explain or do, and whether they have demonstrated expertise in a defined domain and level.

The module prevents a common category error: treating a role-based expectation, exposure, familiarity, credentials, or prior discussion as proof of present competence or expertise.

## Separate the predicates

| Concept | Meaning | What it does not establish |
|---|---|---|
| Expected knowledge | A normative expectation attached to a role, task, or agreement | Actual knowledge or fault |
| Exposure | Encountered material or instruction | Understanding or retention |
| Familiarity | Can recognize, explain, navigate, or recall defined subject matter | Ability to perform to a standard |
| Competence | Can perform specified tasks to a defined standard | Broad expertise or authority |
| Expertise | Sustained, deep or broad competence with transfer and calibrated limits in a scoped domain | Permission to act |
| Authority | Explicit permission for an action, resource, and period | Knowledge or competence |

Expected knowledge is normative metadata, not a descriptive assessment. A missing assessment is **UNKNOWN**, not evidence of inability. Evidence may also be **CONFLICTED**; contradictory observations must not be silently averaged away.

## Formal non-entailments

The following implications are prohibited:

- `ExpectedKnowledge(subject, topic) ⇏ Familiar(subject, topic)`
- `Exposure(subject, topic) ⇏ Familiar(subject, topic)`
- `Familiar(subject, topic) ⇏ Competent(subject, task, level)`
- `Competent(subject, task, level) ⇏ Expert(subject, domain, level)`
- `Expert(subject, domain, level) ⇏ Authorized(subject, action)`
- `Credential(subject, credential) ⇏ Expert(subject, domain, level)`
- `PreviouslyDiscussed(subject, topic) ⇏ CurrentlyVerified(subject, topic)`

Evidence must match the claimed subject, domain, task, level, assessment method, and relevant time window. Evidence in one domain does not establish expertise in another.

## Decision semantics

The reference engine returns one of four evidence states:

- `SUPPORTED`: sufficient applicable, current, non-conflicting evidence meets the defined standard.
- `REFUTED`: applicable evidence directly fails the stated criterion.
- `UNKNOWN`: evidence is absent, insufficient, out of scope, or not current.
- `CONFLICTED`: materially applicable evidence supports incompatible conclusions.

These are evidence conclusions, not judgments about a person's worth or general ability. Implementations should preserve the underlying evidence and explain the reason for every decision.

## Fair expectation-setting

Before treating a knowledge expectation as enforceable, record:
1. the role, task, or agreement that creates the expectation;
2. the exact topic and required level;
3. why that level is relevant and proportionate;
4. the evidence standard and assessment method;
5. whether the subject had a reasonable opportunity to learn, access materials, and demonstrate the knowledge;
6. accommodations or contextual constraints relevant to a fair assessment.

An unsupported expectation must not be converted into a negative finding about actual knowledge, competence, intent, or fault.

## Evidence record

Evidence should include subject, topic/domain, task where relevant, level, evidence type, result, method, source/provenance, assessor or producing system, collection time, verification time, limitations, and freshness policy. Credentials may be supporting evidence but are not conclusive on their own.

## Formal artifacts

- `ontology.ttl`: OWL/RDF vocabulary. It deliberately does not assert that expectations imply knowledge.
- `shapes.ttl`: SHACL record-shape constraints.
- `inference-rules.ttl`: explicit rule catalogue and SPARQL patterns for evidence matching; no unsupported OWL entailments.
- `test-vectors.json`: machine-readable positive, negative, temporal, and conflict cases.
- `python/knowledge_expertise.py`: standard-library reference decision engine.
- `python/test_knowledge_expertise.py`: executable tests.
- `temporal-properties.md`: configurable currency and reassessment rules.

OWL is used for vocabulary and explicit relationships; SHACL validates data shape; executable code enforces policy decisions. OWL's open-world semantics are retained: absence of a statement does not mean false. The four-state result is an application-level decision model, not an OWL truth value.

## Run tests

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -v
```

## Integration with progressive authority

A supported competence or expertise assessment may satisfy a policy-defined qualification prerequisite. It never creates an authorization grant. The progressive-authority module must still independently verify approver authority, scope, purpose, validity interval, separation of duties, and operation-time permission checks.

## Limits

This module is a decision-support and system-design framework, not a universal credentialing standard, psychological diagnosis, legal determination, or substitute for domain-specific assessment. Thresholds, freshness windows, and required evidence must be configured for the actual risk and context.


## Converse reasoning

`converse-principles.md` classifies proposed reverse inferences as VALID, CONDITIONAL, INVALID, or ORTHOGONAL. The machine-readable catalogue is `converse-rules.ttl`; guarded cases are in `converse-test-vectors.json`.

The executable policy layer in `python/knowledge_expertise.py` deliberately treats missing guard conditions as UNKNOWN. It never promotes an invalid or orthogonal converse into a conclusion. A guarded failed assessment yields only a scoped REFUTED result; it is not a general judgment about the subject.

Run the complete suite:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -v
```


## Transition periods and time-dependent expectations

`transition-periods.md` defines onboarding, warm-up/ramp-up, acclimation, training, probation, grace/remediation, cooldown/recovery, cooling-off, suspension, re-entry, handover, and offboarding as distinct period types. `transition-period-rules.ttl` records their rule catalogue; `transition-period-test-vectors.json` provides scenarios; and `python/transition_periods.py` evaluates an explicit period and expectation-specific phase.

Period existence, basis, scope, start, duration or closure condition, milestones, communication, and review must be established. No period or duration is inferred merely because a role or environment changed. Safety baselines can remain immediately applicable while other expectations are deferred, staged, reduced, paused, restricted, or residual. Period status and expectation phase are separate outputs.



## Expectation governance and overlapping transitions

`expectation-governance.md` documents implied expectations, interruptions, resumption, extensions, scope changes, overlapping periods, precedence, and append-only timelines. The executable reference is `python/transition_governance.py`, with focused tests in `python/test_transition_governance.py`.

Implied expectations require multiple documented signals and cannot alone support adverse findings. Interruptions do not automatically pause clocks; extensions require explicit approval, reason, scope, notice, and a revised end. Overlapping rules resolve only through declared authority precedence and specificity; equal-rank conflicts remain CONFLICTED.


## Adverse-finding and decision-validity framework

`adverse-finding-framework.md` defines the separate gates for assessing alleged non-compliance. `python/adverse_findings.py` is the conservative reference evaluator, with regression tests in `python/test_adverse_findings.py`.

A breach result requires an explicit, established, applicable, communicated expectation; a defined criterion and effective interval; fair opportunity and access; a resolved transition phase; reliable in-scope evidence with provenance; and a valid, impartial process that considers the subject's response and material exceptions. Required causation must be separately supported.

The result `BREACH_SUPPORTED` is strictly limited to the defined criterion. It does not determine intent, negligence, culpability, sanction, or legal liability. Implied expectations cannot independently support adverse findings. Missing evidence is UNKNOWN, and material conflicts remain CONFLICTED.


## General decision-validity framework

`decision-validity-framework.md` defines reusable validity gates across authorization, eligibility, access, suspension, termination, exceptions, appeals, and reversals. The Python reference implementation is `python/decision_validity.py`; regression tests are in `python/test_decision_validity.py`. Procedural validity and substantive support are separate dimensions. Appeals and reversals append linked records rather than rewriting original decisions.


## Guarded state transitions

The [guarded transition module](transition-guard-README.md) connects decision validity and scoped authorization to state changes. Its evaluator does not execute operations; adapters must atomically re-check authority and revision before side effects.


## Formal transition taxonomy, invariants, and temporal verification

`transition-taxonomy-framework.md` defines permitted, prohibited, conditional, and reversible transitions; preconditions, postconditions, and continuously maintained invariants; graph reachability and dead-end analysis; and a bounded finite-trace temporal-property catalogue.

The executable reference is `python/transition_taxonomy.py`, with regression tests in `python/test_transition_taxonomy.py`. It preserves PASS, FAIL, UNKNOWN, and CONFLICTED observations. Missing prerequisites defer a transition; failed prerequisites block it; conflicts remain explicit. Reversible transitions must name a compensation transition, which is itself a separately guarded action.

The bounded temporal checker covers forbidden events, bounded response, precedence, mutual exclusion, and terminal-state absorption. An unfinished trace with an outstanding response obligation is UNKNOWN rather than a false success or premature failure. This is a finite-trace subset, not a full LTL/CTL model checker.

Machine-readable artifacts: `transition-taxonomy-rules.ttl`, `transition-taxonomy-shapes.ttl`, and `transition-taxonomy-test-vectors.json`. OWL describes the vocabulary, SHACL validates declared shapes, Python performs operational checks, and a production adapter remains responsible for atomic authorization/revision checks and state mutation.


## Compositional finite-state model checking

`compositional-model-checking-framework.md` introduces bounded exhaustive exploration over the product of control states and finite policy-variable valuations. It detects reachable invariant violations with counterexample traces, unreachable goals, deadlocks before goals, and cycles that permit executions to avoid a required goal indefinitely.

The standard-library reference checker is `python/compositional_model_checker.py`; regression tests are in `python/test_compositional_model_checker.py`. It validates finite variable domains and transition identifiers, enables a transition only when every declared precondition matches, and returns UNKNOWN when the configured state-space bound prevents exhaustive exploration.

The model is intentionally explicit and conservative: missing prerequisites do not enable transitions, conflicting authority values do not satisfy exact authority gates, and fairness is never assumed. This is a bounded reference checker, not a full LTL/CTL model checker and not a production authorization or execution engine.

Machine-readable artifacts: `compositional-model-checking-rules.ttl`, `compositional-model-checking-shapes.ttl`, and `compositional-model-checking-test-vectors.json`. CI runs the Python suite and validates the new RDF/SHACL declarations and test vectors.


## Association and presumed-connection tests

`association-inference-framework.md` and `python/association_inference.py` distinguish association from actual familiarity, competence, expertise, and normative expectations. Proximity, affiliation, shared roles/projects, access, communication, relationships, credentials linked to others, association with experts, and document ownership are non-entailing on their own.

A prospective expectation requires an explicit and communicated basis, defined scope and level, role relevance, reasonable access and opportunity, and proportionality. This supports an expectation only; actual familiarity remains unproven. Descriptive claims require direct, current, reliable, scope- and level-matched evidence. Task competence requires demonstrated performance; expertise requires repeated evidence against a declared standard.

The regression suite is `python/test_association_inference.py`; machine-readable artifacts are `association-inference-rules.ttl`, `association-inference-shapes.ttl`, and `association-inference-test-vectors.json`. Association is not presumed transitive, and conflicting evidence remains CONFLICTED.


## Absence of evidence, missing measurements, and non-applicability

`absence-evidence-framework.md` defines distinct states for not performed, not applicable, not required, unavailable, unrecorded, unknown, not detected, negative result, positive observation, and conflicted evidence. These states must not be collapsed into a generic false/failed value.

A test not performed because it did not apply is NOT_APPLICABLE, not a failed test. A missing record or measurement is UNKNOWN, not proof of zero, non-occurrence, or inability. A valid negative result can refute only the precise tested proposition within the method's scope, time window, sensitivity, and provenance limits. Non-detection is not automatically proof of absence.

The standard-library evaluator is `python/absence_evidence.py`; regression tests are in `python/test_absence_evidence.py`. RDF/OWL and SHACL artifacts are `absence-evidence-rules.ttl` and `absence-evidence-shapes.ttl`; machine-readable cases are in `absence-evidence-test-vectors.json`. The evaluator preserves UNKNOWN and CONFLICTED rather than coercing missing data into adverse findings.


## Guardrails against turning missingness into normative judgments

`missingness-normative-guardrails.md` separates epistemic status (not recorded, not available, unknown, etc.) from normative conclusions (lawful/unlawful, compliant/non-compliant, wrongful, bad, culpable). Missingness alone establishes neither an adverse conclusion nor exoneration. Normative claims require an independently identified applicable rule, defined elements, independent evidence, attribution, due procedure, and competent authority; required mental-state elements need their own evidence.

The Python guardrail is `python/missingness_normative_guardrails.py`, with regression tests in `python/test_missingness_normative_guardrails.py`. The OWL/RDF, SHACL, and JSON scenario files are `missingness-normative-guardrails-rules.ttl`, `missingness-normative-guardrails-shapes.ttl`, and `missingness-normative-guardrails-test-vectors.json`. A proven recordkeeping omission is kept separate from any conclusion about the underlying conduct.


## Causal attribution and reason verification

`causal-attribution-and-reason-verification.md` separates occurrence, description, cause, motivation, purpose, stated rationale, operative rationale, and responsibility. Evidence that an event occurred does not establish why it occurred; an outcome does not establish intent; a stated reason does not automatically establish the actual operative reason.

When the reason matters, the framework requires an affirmative, documented search for likely primary sources and fair clarification where practicable. It distinguishes NOT_SEEKED from NOT_DOCUMENTED and UNAVAILABLE, and limits negative search claims to the sources and scope actually searched. Plausible explanations and bounded inferences must not be presented as definitive reasons.

The standard-library evaluator is `python/causal_attribution.py`; regression tests are in `python/test_causal_attribution.py`. Machine-readable artifacts are `causal-attribution-rules.ttl` and `causal-attribution-test-vectors.json`. Causal responsibility, motive, fault, and culpability remain separate propositions with separate evidence requirements.


## Affirmative documentation and reason-basis verification

`documentation-basis-verification.md` and `python/documentation_basis.py` require an invoked or implicitly relied-upon source to be identified, located, inspected, and checked for identity, version, authority, applicability, and (where historical reliance is claimed) availability and consideration at decision time. A claimed previously obtained copy must have a traceable preserved location. Later explanations are not silently treated as contemporaneous reasons; bounded unsuccessful searches do not establish universal nonexistence. Regression tests are in `python/test_documentation_basis.py`; machine-readable artifacts are `documentation-basis-rules.ttl` and `documentation-basis-test-vectors.json`.


## Source acquisition, preservation, and reuse

`source-acquisition-and-reuse.md` defines a complete lifecycle for acquiring, verifying, preserving, extracting, indexing, cataloguing, and reusing source material. It requires checking approved holdings before duplicate retrieval, matching source identity and version, confirming purpose authorization and coverage, and retrieving only missing segments where possible. Original files remain distinct from OCR, extracted text, structured data, summaries, and annotations; derivatives retain precise source locators. Useful adjacent context is captured when proportionate and permitted, and version history is preserved additively.

The reference evaluator is `python/source_acquisition.py`; regression tests are in `python/test_source_acquisition.py`. Machine-readable artifacts are `source-acquisition-rules.ttl` and `source-acquisition-test-vectors.json`. Reuse of a source does not establish that a later decision-maker actually considered it.


## Planned-reference readiness and acquisition dependencies

`planned-reference-readiness.md` makes an anticipated citation, quotation, link, comparison, or source-dependent rationale an explicit planning dependency. Material references require an identified candidate, holdings check, acquisition/verification task, and required-by milestone before the earliest dependent activity. Candidate sources are not treated as verified. Unavailable sources trigger replanning, a verified alternative, scope reduction, delay, or an authorized exception—not fabricated citations.

The reference evaluator is `python/planned_references.py`; tests are in `python/test_planned_references.py`. Machine-readable artifacts are `planned-reference-rules.ttl` and `planned-reference-test-vectors.json`. A ready source still does not prove that a decision-maker actually relied on it.


## Anticipated value of planned source references

`planned-source-value.md` captures the instrumental-value implication of planning to obtain, verify, preserve, or refer to a source. Such planning may support a bounded inference that the source was expected to improve a linked work item—for accuracy, completeness, effectiveness, efficiency, consistency, traceability, reproducibility, or risk reduction. It does not prove source validity, successful acquisition, actual use, realized improvement, planner knowledge of its contents, or expertise.

The framework separates anticipated utility, verified fitness for purpose, demonstrated contribution, realized outcome, and actual reliance. It also asks planners to consider both acquisition costs and the costs of not acquiring the source. The reference evaluator is `python/planned_source_value.py`, with regression tests in `python/test_planned_source_value.py`; the ontology is `planned-source-value-rules.ttl`.


## Purpose and motivation behind planned source actions

`planned-source-purpose-and-motivation.md` extends planned-reference value by connecting a source action to the underlying purpose of the work. It separates the underlying purpose, the source-specific reason it may help, and the reason obtaining/copying/preserving/verifying it is useful. It further distinguishes recorded rationale from private motivation, and both from actual reliance, demonstrated contribution, and realized outcome.

The extended `python/planned_source_value.py` evaluator returns separate value, motivation, and reliance states. Purpose linkage and actual motivation require their own evidence and traceable locators; a planned action alone does not prove private motivation or actual use. Regression coverage is in `python/test_planned_source_value.py`.


## Purpose verification and support alignment

`purpose-verification-and-support-alignment.md` addresses how to respond when an activity, process, condition, or emerging effort is noticed. It requires proportionate verification of purpose before materially attributing intent, redirecting, duplicating, interrupting, or withdrawing support. It separates observed activity, stated purpose, demonstrated function, broader aims, motivation, existing work/dependencies, and intervention effects.

The goal is to avoid unnecessary repetition and disruption, preserve useful existing work, and direct effort toward verified needs and legitimate broader aims. Unknown or undocumented purpose does not establish bad intent; apparent usefulness does not establish good intent, legitimacy, or authority. Where material uncertainty remains, prefer clarification and reversible, minimally disruptive action where safe and practicable.

The executable reference evaluator is `python/purpose_verification.py`; regression tests are in `python/test_purpose_verification.py`; formal non-entailments and guardrails are in `purpose-verification-rules.ttl`.


## Non-intervention, silence, and non-endorsement

`non-intervention-and-non-endorsement.md` prevents silence, non-questioning, non-objection, non-intervention, non-prevention, or non-enforcement from being treated as affirmative support, endorsement, consent, agreement, authorization, awareness, capacity, opportunity, duty, or deliberate choice. It also prevents objections and interventions from being generalized into opposition to every related aim. Position and responsibility require independent, scoped evidence.

The executable evaluator is `python/non_intervention.py`; regression tests are in `python/test_non_intervention.py`; RDF non-entailments are in `non-intervention-rules.ttl`. A possible breach of a duty to intervene is evaluated separately from endorsement of the underlying conduct.


## Constructive challenge, reverification, and organizational support

`constructive-challenge-and-organizational-support.md` treats questioning, dissent, re-verification, correction, and proportionate intervention as potentially constructive contributions to legitimate group and organizational aims—not inherently aggression, disloyalty, obstruction, or suppression. It covers goal alignment, changed conditions, additional perspectives, error correction, learning, coordination, continuity, risk protection, and resource alignment. It also guards against using claimed support as a pretext for retaliation, intimidation, arbitrary delay, unauthorized interference, or suppression.

The framework distinguishes plural organizational aims and constraints, requires proportionate review and fair response, and reuses prior verification when still fit for purpose. The executable evaluator is `python/constructive_review.py`; regression tests are in `python/test_constructive_review.py`; RDF concepts and non-entailments are in `constructive-review-rules.ttl`.


## Advice integrity and misleading support

`advice-integrity-and-misleading-support.md` distinguishes factual error, reasoning error, material omission, misrepresentation, deceptive conduct, conflict of interest, competence/scope failure, staleness, reasonable disagreement, and good-faith uncertainty. Supportive tone, confidence, credentials, or claimed loyalty do not establish validity. Conversely, an error does not alone establish deception or bad faith. Advice is checked against traceable sources, reasoning, contrary evidence, omissions, uncertainty, competence, authority, conflicts, and changed conditions.

The executable evaluator is `python/advice_integrity.py`; regression tests are in `python/test_advice_integrity.py`; RDF non-entailments are in `advice-integrity-rules.ttl`. Advice quality, intent, evidence state, and actual reliance remain separate dimensions.


## Informed agency and non-coercive support

`informed-agency-and-non-coercive-support.md` develops the principle that assistance should improve informed understanding and decision capability, not merely secure agreement or compliance. It distinguishes information, advice, instruction, authorization, decision, persuasion, and coercion; sets expectations for explaining evidence, alternatives, risks, uncertainty, competence limits, conflicts, decision rights, and correction; and treats pressure indicators as prompts for inquiry rather than automatic proof of misconduct.

The reference evaluator is `python/informed_agency.py`, with regression tests in `python/test_informed_agency.py` and RDF non-entailments in `informed-agency-rules.ttl`. It keeps agency, pressure, authority, voluntariness, and evidence status separate. In particular, expertise does not create authority, acceptance does not prove understanding, refusal does not prove incompetence, and compliance does not prove agreement.


## Direction rationale, reproducibility, and utility

`direction-rationale-reproducibility-and-utility.md` defines safeguards for instructions that specify an action without adequately explaining its purpose, rationale, applicability, or expected utility. It distinguishes non-disclosure, uncertainty, justified restriction, unavailability, and misrepresentation; protects legitimate urgent and security-sensitive instructions while requiring bounded explanation and later clarification where practicable.

The reference evaluator is `python/direction_rationale.py`; regression tests are in `python/test_direction_rationale.py`; RDF non-entailments are in `direction-rationale-rules.ttl`; representative cases are in `direction-rationale-test-vectors.json`.

Run the added tests with:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_direction_rationale.py' -v
```



## Counterproductivity and unintended consequences

`counterproductivity-and-unintended-consequences.md` adds an evidence-aware check of whether an action advances its intended legitimate objectives in practice. It evaluates mechanisms, baselines and alternatives, direct and indirect effects, time horizons, opportunity costs, distribution of burdens, dependencies, displaced work, learning/capability effects, and feedback/stop conditions.

The evaluator is `python/counterproductivity.py`; regression tests are in `python/test_counterproductivity.py`; RDF non-entailments are in `counterproductivity-rules.ttl`; representative cases are in `counterproductivity-test-vectors.json`. Findings of counterproductivity require reliable evidence and scoped causal support; uncertain causation remains UNKNOWN, and counterproductivity does not imply deceptive intent or culpability.

Run the focused tests with:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_counterproductivity.py' -v
```


## Careless harm and preventable impact

`careless-harm-and-preventable-impact.md` defines a scoped assessment of reasonable care: what was knowable, foreseeable, preventable, proportionate, and within the actor's role and control at the time. It distinguishes unavoidable outcomes, reasonable mistakes, unavailable precautions, individual omissions, repeated failures after warning, and system-level contributors.

The evaluator is `python/care_assessment.py`; regression tests are in `python/test_care_assessment.py`; RDF guardrails are in `care-assessment-rules.ttl`; representative cases are in `care-assessment-test-vectors.json`. The model separates immediate mitigation, assessment, remediation, learning, and culpability; an adverse outcome alone does not establish carelessness or legal negligence.

Run focused tests with:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_care_assessment.py' -v
```


## Harm, conduct, risk, non-prevention, and liability

`harm-conduct-risk-and-liability.md` separates harm characterization, deliberate conduct, knowing risk-taking, carelessness, accident, unavoidable outcomes, duties to act, risk acceptance, prevention/remediation, and legal liability. It expressly prevents treating non-prevention as automatic consent, endorsement, risk acceptance, or liability, and prevents treating protective or remedial action as an automatic admission.

The evaluator is `python/harm_liability.py`; regression tests are in `python/test_harm_liability.py`; RDF non-entailments are in `harm-liability-rules.ttl`; representative cases are in `harm-liability-test-vectors.json`. Liability checks require an identified jurisdiction-specific regime and its elements; the evaluator supports structured review, not legal adjudication.

Run focused tests with:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_harm_liability.py' -v
```


## Hindrance imposed on others and created burdens

`hindrance-and-created-burdens.md` assesses obstacles, delay, duplicated work, resource costs, blocked access, disruption, lost opportunity, cumulative burdens, and unfair cost-shifting. It traces who creates, controls, benefits from, and bears each burden; tests purpose, authority, necessity, proportionality, alternatives, distribution, mitigation, notice, and review; and protects legitimate review, disagreement, reporting, and safety pauses from being mislabeled as obstruction.

The evaluator is `python/hindrance_assessment.py`; regression tests are in `python/test_hindrance_assessment.py`; RDF guardrails are in `hindrance-rules.ttl`; representative cases are in `hindrance-test-vectors.json`. Legal liability is assessed separately and requires an applicable jurisdiction-specific rule and its elements.

Run focused tests with:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_hindrance_assessment.py' -v
```


## Obstacle creation, maintenance, removal, and liability

`obstacle-creation-maintenance-and-liability.md` treats obstacles themselves as assessable conduct or maintained conditions. It distinguishes deliberate obstruction, knowing maintenance after notice, careless creation/maintenance, accidental interference, and systemic or distributed causes. It separately identifies creators, maintainers, controllers, beneficiaries, affected parties, and actors with authority/capacity to remove or mitigate.

The evaluator is `python/obstacle_liability.py`; regression tests are in `python/test_obstacle_liability.py`; RDF guardrails are in `obstacle-liability-rules.ttl`; representative cases are in `obstacle-liability-test-vectors.json`. Notice alone does not create a universal duty to remove; failure-to-remove analysis requires an independently established duty, control/capacity, reasonable opportunity, and applicable exceptions. Legal liability requires jurisdiction-specific elements and qualified review.

Run focused tests with:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_obstacle_liability.py' -v
```


## Drawbacks imposed on others and liability

`drawbacks-imposed-on-others-and-liability.md` broadens burden assessment beyond physical obstacles and delays to include costs, lost opportunities, reduced autonomy or capability, degraded quality, transferred risks, environmental and institutional effects, and cumulative or delayed disadvantages. It maps benefits and drawbacks separately by affected party so aggregate gains do not erase concentrated burdens.

The reference evaluator is `python/drawback_assessment.py`; regression tests are in `python/test_drawback_assessment.py`; RDF guardrails are in `drawback-assessment-rules.ttl`; representative cases are in `drawback-assessment-test-vectors.json`. It separates drawback identification, causal attribution, fairness and proportionality, mitigation, and legal liability. Liability requires a jurisdiction-specific rule and independently supported elements; the evaluator does not adjudicate.

Run focused tests:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_drawback_assessment.py' -v
```


## Distress imposed on others: responsibility and liability

`distress-imposed-on-others-and-liability.md` assesses emotional and psychological distress without reducing it to financial loss, physical obstruction, or a medical diagnosis. It separates reported distress, causal contribution, foreseeability, intent/knowledge, legitimate purpose, proportionality, safeguards, response after notice, organizational responsibility, and jurisdiction-specific legal liability.

The evaluator is `python/distress_assessment.py`; regression tests are in `python/test_distress_assessment.py`; RDF guardrails are in `distress-assessment-rules.ttl`; representative cases are in `distress-assessment-test-vectors.json`. A report is not treated as proof of cause or liability; absence of diagnosis is not treated as proof of absence. The model protects privacy and preserves conflicting or incomplete evidence.

Run focused tests:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_distress_assessment.py' -v
```


## Analysis integrity under interventions and changing conditions

`analysis-integrity-under-interventions-and-changing-conditions.md` addresses calculation and analysis errors caused by stale assumptions, modified inputs, diverted people or resources, changed circumstances, denominator shifts, confounding, feedback, spillovers, and failure to account for intervention effects. It requires changes to be identified, attributed, incorporated or shown irrelevant, and material outputs to be recalculated or qualified.

The evaluator is `python/analysis_integrity.py`; regression tests are in `python/test_analysis_integrity.py`; RDF guardrails are in `analysis-integrity-rules.ttl`; representative cases are in `analysis-integrity-test-vectors.json`. It preserves the distinction between analytical defect, causal attribution, responsibility, and legal liability.

Run focused tests:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_analysis_integrity.py' -v
```


## Information integrity, concealed modification, and downstream reliance

`information-integrity-concealed-modification-and-downstream-reliance.md` governs original and derivative artifacts, undisclosed changes, selective presentation, stale or superseded information, provenance, accuracy, status representation, recipient notice, downstream reliance, correction, and propagation. It distinguishes deliberate falsification from legitimate transformation, accidental corruption, careless maintenance, outdated information, and unresolved disagreement.

The evaluator is `python/information_integrity.py`; regression tests are in `python/test_information_integrity.py`; RDF guardrails are in `information-integrity-rules.ttl`; representative cases are in `information-integrity-test-vectors.json`. The evaluator separates artifact defects from actor knowledge, notice, control, reliance, and responsibility.

Run focused tests:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_information_integrity.py' -v
```


## Information change, substitution, and knowing retention of inaccuracy

`information-change-substitution-and-known-error-management.md` defines a general taxonomy of information operations, including addition, correction, update, substitution, transformation, normalization, aggregation, estimation/imputation, proxy replacement, redaction, reclassification, withdrawal, and retention with known error. It requires scoped equivalence assessments and preserves the distinction between audit retention and unqualified use.

The executable evaluator is `python/information_change.py`; regression tests are in `python/test_information_change.py`; RDF guardrails are in `information-change-rules.ttl`; representative cases are in `information-change-test-vectors.json`.

It separately assesses whether a material inaccuracy is established, whether an actor knew of it, whether the actor had control and a reasonable opportunity to correct or qualify it, whether an applicable duty exists, and whether inaccurate information continued in unqualified downstream use. It does not infer deceptive intent or legal liability from retention alone.

Run focused tests:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_information_change.py' -v
```


## Public-safety bulletins, wanted notices, and non-glorification

`public-safety-bulletins-and-non-glorification.md` distinguishes the operational purpose of wanted posters, BOLOs, and police bulletins from celebrity, prestige, or status-conferring publicity. It prevents publicity, rewards, repetition, or notoriety from being treated as proof of guilt, power, success, competence, or admiration. It also requires issuer/status verification, precise procedural language, correction and withdrawal controls, proportionate disclosure, and safe public reporting that discourages confrontation or vigilantism.

The reference evaluator is `python/public_safety_bulletins.py`; regression tests are in `python/test_public_safety_bulletins.py`. Machine-readable guardrails are `public-safety-bulletin-rules.ttl` and `public-safety-bulletin-test-vectors.json`. The framework is a decision-support safeguard, not a determination of guilt or legal validity.

Run focused tests:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_public_safety_bulletins.py' -v
```


## Public notoriety, media framing, and incentive effects

`public-notoriety-media-framing-and-incentive-effects.md` distinguishes visibility, recognition, approval, status conferral, material benefit, and causal incentive effects. It evaluates media framing, rankings, monetization, platform amplification, victim/community impact, and public-interest functions without treating attention as admiration or publisher revenue as a benefit to the subject.

The reference evaluator is `python/public_notoriety.py`; tests are in `python/test_public_notoriety.py`; RDF guardrails are in `public-notoriety-rules.ttl`; scenario vectors are in `public-notoriety-test-vectors.json`. Causal incentive claims require evidence of a pathway and are not inferred from visibility or later notoriety alone.

Run focused tests:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_public_notoriety.py' -v
```


## Third-party association, framing, and attribution

`third-party-association-framing-and-attribution.md` covers positive and negative associations created or amplified by third-party communications. It distinguishes the existence and scope of a relationship from the communicator's framing, the subject's authorship/authorization/endorsement/participation/knowledge, audience interpretation, and consequential effects. It applies symmetric standards to favorable halo effects and unfavorable guilt-by-association effects.

The reference evaluator is `python/third_party_association.py`; tests are in `python/test_third_party_association.py`; RDF guardrails are in `third-party-association-rules.ttl`; scenario vectors are in `third-party-association-test-vectors.json`.

Run focused tests:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_third_party_association.py' -v
```


## Third-party regime, domain, and implication associations

`third-party-regime-domain-and-implication-associations.md` extends association safeguards to political or administrative regimes, jurisdictions, institutions, sectors, disciplines, technologies, platforms, and other domains. It distinguishes geographic presence, legal subjection, employment, expertise, use, participation, authority, endorsement, and ideological alignment. It also examines implied connections created through juxtaposition, labels, imagery, chronology, rankings, and repeated insinuation.

The evaluator is `python/regime_domain_association.py`; regression tests are `python/test_regime_domain_association.py`; RDF guardrails are `regime-domain-association-rules.ttl`; scenario vectors are `regime-domain-association-test-vectors.json`.

Run focused tests:

```bash
python -m unittest discover -s modules/knowledge-and-expertise-verification/python -p 'test_regime_domain_association.py' -v
```

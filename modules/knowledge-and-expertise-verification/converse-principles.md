# Converse Principles for Knowledge, Competence, Expertise, and Authority

**Status:** Draft, version 1.0.0  
**Applies to:** Knowledge and Expertise Verification module

## Governing rule

A valid inference must never claim more than its evidence establishes. The converse of an implication is not presumed valid. Every proposed converse must be classified as **VALID**, **CONDITIONAL**, **INVALID**, or **ORTHOGONAL** and must state its scope and assumptions.

## Converse catalogue

| ID | Forward relationship | Converse assessment | Rule |
|---|---|---|---|
| CP-01 | An expectation does not prove familiarity. | CONDITIONAL | Demonstrated capability can support a future, proportionate expectation only within the demonstrated scope, level, and relevant time window. |
| CP-02 | Exposure does not prove familiarity. | INVALID as a universal inference | Familiarity may arise through independent study, practice, prior experience, or implicit acquisition. Do not infer a particular exposure record from familiarity alone. |
| CP-03 | Familiarity does not prove competence. | CONDITIONAL | Demonstrated task performance may support task-specific knowledge/familiarity when the task necessarily exercises that knowledge. It does not establish broad subject familiarity. |
| CP-04 | Competence does not prove expertise. | VALID only by definition/standard | A valid expertise determination entails the competence dimensions expressly required by its declared expertise standard. A bare competence assessment does not entail expertise. |
| CP-05 | Expertise does not prove authority. | ORTHOGONAL | An authority grant does not prove expertise. Permission and capability are separate dimensions. |
| CP-06 | Credentials do not prove expertise. | INVALID as a universal inference | Lack of credentials does not prove lack of expertise. Equivalent, independently validated evidence may support expertise. |
| CP-07 | Prior discussion does not prove current verification. | CONDITIONAL | Current verification supports a bounded present claim only when the evidence is applicable, sufficiently reliable, and within the configured freshness policy. |
| CP-08 | A failed assessment may refute a scoped criterion. | CONDITIONAL | A failure supports REFUTED only when the assessment is valid, relevant, fair, sufficiently reliable, and matched to the claim. One failure does not establish general inability. |
| CP-09 | An expectation creates a learning obligation. | CONDITIONAL | Where an institution imposes an expectation, it should provide reasonable access, opportunity, and a fair means to demonstrate the required capability; the exact duty depends on the governing context. |

## Operational safeguards

1. Preserve the distinction between normative expectations and descriptive evidence.
2. Match subject, domain/topic, task, level, method, standard, provenance, and time.
3. Do not infer a universal ability from one task or a universal inability from one failure.
4. Treat missing or inapplicable evidence as UNKNOWN, not REFUTED.
5. Preserve material contradictions as CONFLICTED until resolved under a documented process.
6. Never convert expertise, familiarity, credentials, or performance into an authority grant.
7. Record the assumptions that make a conditional inference applicable.
8. Do not use a conditional converse as a default rule when its guard conditions are absent.

## Evidence ceiling

The conclusion must be no broader, stronger, or longer-lived than the evidence and assessment standard justify. Scope expansion requires additional evidence; time extension requires a freshness policy or reassessment.

## Governance

The catalogue is a policy layer, not a claim that OWL's open-world semantics provide closed-world inference. The RDF vocabulary records rules and conditions. A consuming engine must enforce the guard conditions and test vectors explicitly.

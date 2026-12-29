# Versioned review rubric and benchmark registry

## Purpose
A domain-neutral, append-only reference registry for versioned review rubrics and synthetic benchmark cases. It supplies stable criteria and governed reference material to the review-accountability and review-quality systems.

## Registry records
- Rubric versions are immutable records identified by `rubric_ref@version`. A changed rubric requires a new version.
- Criteria have stable IDs, descriptions, response types, and explicit applicability rules. Not applicable, indeterminate, unavailable, and not assessed must not be collapsed into a negative answer.
- Benchmark cases have immutable case references, domain and rubric-version bindings, a candidate-facing packet, evaluator-only reference answers, rationale references, evidence references, and limitations.
- Candidate packet and reference answers are stored as separate fields. The default read omits reference answers and rationale references; this is not an access-control boundary. Production deployment must enforce separate permissions and prevent benchmark leakage.
- Approval and retirement are separate append-only governance events. Approvers must differ from the record author. The code checks reference inequality only; the host must authenticate identities and authorization.
- A new rubric or benchmark revision uses a new version/reference. Existing records are not overwritten.

## Approval lifecycle
Records begin as DRAFT. An independent approval event makes them APPROVED. A retirement event supersedes the active status without deleting historical records. This initial implementation permits one approval and one retirement event per target; re-approval/reinstatement requires a new version or a future explicit governance extension.

## Benchmark design requirements
A benchmark should document:
1. task domain, scope, intended skill, and rubric version;
2. synthetic or properly authorized candidate materials;
3. expected reference positions for applicable criteria;
4. rationale and evidence references with provenance;
5. known ambiguities, limitations, alternative defensible interpretations, and unresolved points;
6. applicability rules and acceptable uncertainty states;
7. version and review history.

Reference answers are not universal truth. They are governed, evidence-backed benchmark positions, subject to revision through new versions. Cases should include ambiguous, incomplete, conflicting, and not-applicable examples, not only clean textbook cases.

## Calibration statistics
The helper `calculate_pairwise_agreement` computes raw agreement and Cohen's kappa for two nominal-rating maps keyed by exact case-version/criterion pairs. It excludes `UNKNOWN`, `CONFLICTING`, `NOT_ASSESSED`, `UNAVAILABLE`, `INCONCLUSIVE`, and `NOT_APPLICABLE` rather than treating them as negative ratings.\n\nAgreement statistics should only compare reviewers who evaluated the same case versions, criterion, rubric version, and comparable conditions. Report sample size and missing/indeterminate cases. Raw agreement is descriptive. Cohen's kappa may be included for two reviewers and nominal categories, but can behave counterintuitively with highly imbalanced prevalence; it is not a competence score. Multi-rater or ordinal methods require a separately specified method and assumptions. Do not pool unlike cases or treat consensus as ground truth.

## Integrity and limitations
The implementation uses SQLite and SHA-256 hash chains for change detection. Hash chains do not protect against a privileged database administrator rewriting all records; use protected storage, signed exports, backups, access controls, and trusted timestamps for production. No authentication, authorization, encryption, hidden benchmark access, or automated personnel decisions are implemented.

# Planned Reference Readiness and Acquisition Dependencies

## Governing principle

A plan to refer to a source creates a prospective source-acquisition and verification dependency. If a future report, decision, workflow, publication, analysis, presentation, or state transition is expected to cite, quote, link, compare, rely on, or otherwise refer to a source, identify and schedule the necessary source work before the reference is needed.

Do not defer foreseeable retrieval, permission checks, verification, copying, or preservation until final drafting or execution. The plan should expose those tasks, their lead times, dependencies, owners, and fallback paths.

## What counts as a planned reference

A planned reference includes:
- an intended citation, footnote, bibliography entry, hyperlink, quotation, excerpt, or attachment;
- a planned reliance on a policy, standard, contract, decision, record, dataset, instruction, or authority;
- an anticipated comparison with another source or version;
- a source expected to support a claim, requirement, decision, test, or recommendation;
- a source expected to be reused by a downstream workflow;
- an implied source dependency where the planned action or explanation would presuppose a particular document, rule, record, or reason.

A tentative source lead is not yet a verified reference. Mark it as a candidate until its identity, availability, and suitability are checked.

## Planning workflow

For each planned reference:

1. **Create a reference-intent record.** State the intended claim or use, source candidate, required pinpoint, audience, purpose, and planned artifact/decision.
2. **Assess necessity and value.** Determine whether the source is mandatory, materially useful, optional, or merely exploratory. Avoid acquiring irrelevant sources solely because they were mentioned.
3. **Check existing holdings.** Search the shared source registry and authorized repositories for the exact source/version and sufficient verified coverage.
4. **Define acquisition work.** Identify retrieval, access permission, licensing, verification, copying/preservation, extraction, indexing, and review tasks.
5. **Set a required-by milestone.** Source readiness must precede the first dependent drafting, review, approval, publication, or action milestone—not merely the final delivery date.
6. **Estimate lead time and uncertainty.** Include custodian response time, access requests, archive retrieval, legal/rights review, format conversion, translation/OCR, and independent verification as relevant.
7. **Assign responsibility and dependencies.** Identify the responsible actor, prerequisites, reviewer, and downstream tasks blocked by missing source readiness.
8. **Acquire early and reuse.** Reuse an adequate verified package; otherwise retrieve and verify the missing source or segments.
9. **Validate the reference at use time.** Confirm the source still resolves, the cited version is correct, the pinpoint supports the claim, and permissions remain valid.
10. **Close or revise the dependency.** If the source is unavailable, unsuitable, superseded, or unnecessary, revise the plan and explain the impact rather than retaining a fictitious or unsupported reference.

## Reference readiness states

- PLANNED: a reference is intended but no source candidate has been identified.
- CANDIDATE_IDENTIFIED: a possible source is named but not verified.
- HOLDINGS_CHECKED: approved holdings have been searched for a matching reusable package.
- ACQUISITION_REQUIRED: no adequate authorized package exists.
- REQUESTED: access or retrieval is pending.
- PARTIALLY_READY: some required material is verified; gaps remain.
- VERIFIED_READY: identity, version, required coverage, relevant content, permissions, and required verification checks are complete.
- BLOCKED: a required source or permission is unavailable or delayed.
- ALTERNATIVE_REQUIRED: the planned source cannot support the intended use; a substitute or revised claim is needed.
- SUPERSEDED: a newer or controlling version changes the planned reference.
- NO_LONGER_NEEDED: the dependent task or claim was removed with its rationale recorded.

A candidate must never be represented as VERIFIED_READY merely because it appears in a bibliography draft, a search result, a link list, or an earlier plan.

## Dependency and scheduling rules

- Every material planned reference has a readiness milestone and a required-by date/event.
- Required-by is tied to the earliest dependent activity, including drafting if accurate quotation or analysis is needed then.
- Acquisition tasks are placed on the critical path when dependent work cannot responsibly proceed without them.
- A plan should include reasonable lead-time buffers and escalation points for external custodians or restricted material.
- If a source is a hard prerequisite, downstream work must be blocked, deferred, or explicitly re-scoped until readiness is achieved.
- If it is optional, downstream work may proceed only if the claim and deliverable do not imply that the source was verified.
- Parallelize independent retrieval and verification tasks where practical.
- A missed acquisition milestone triggers replanning; it does not justify fabricating a citation or silently lowering the evidence standard.
- If a source changes after verification, assess affected claims and deliverables before release.

## Scope and efficient capture

When a source is obtained for a planned reference, consider the complete anticipated use and low-cost foreseeable reuse. Capture relevant neighboring context, definitions, exceptions, footnotes, tables, appendices, cited authorities, metadata, and version information when permitted and proportionate. This avoids repeated retrieval and prevents isolated quotations from losing their qualifications.

The acquisition scope should be bounded by the planned use and reasonably foreseeable adjacent uses. Mark unreviewed material as unreviewed; do not imply that the whole source was validated because one passage was checked.

## Reference integrity at publication or execution

Before a dependent artifact is finalized or action taken:
- resolve the stable source ID and exact version;
- verify the cited page/section/record locator;
- confirm the source supports the exact proposition attached to it;
- distinguish quotation, paraphrase, background context, and inference;
- confirm any required permissions and access conditions;
- preserve the version actually used;
- identify superseding or contrary sources;
- ensure the reference is accessible to the intended reviewers under applicable restrictions.

For a source not obtained or verified, use an explicit placeholder or limitation statement during drafting, not a fabricated citation. Do not release a source-dependent claim as verified until its required source gate passes.

## Exceptions and contingencies

A source may legitimately be unavailable, restricted, destroyed under a lawful retention schedule, or impossible to retrieve within the schedule. Record the reason only to the extent established. Then choose among:
- a verified alternative source;
- narrowing or qualifying the claim;
- removing the source-dependent claim;
- delaying the dependent milestone;
- proceeding under an explicitly documented exception with appropriate authority and residual uncertainty.

An exception changes the plan; it does not convert an unverified reference into a verified one.

## Machine-enforceable invariants

- Planned reference => explicit acquisition/readiness assessment.
- Material source dependency => required-by milestone before earliest dependent activity.
- Candidate/search result => not a verified reference.
- No adequate existing package => acquisition task created.
- Reusable package => identity/version/coverage/authorization rechecked for this use.
- Unavailable source => documented block, alternative, scope change, or approved exception.
- No fabricated citation, pinpoint, source identity, or claimed prior retrieval.
- Finalization gate => all mandatory references VERIFIED_READY or explicitly removed/re-scoped under an authorized decision.
- Source readiness and actual decision-maker reliance remain separate propositions.

## Implementation

Reference evaluator: `python/planned_references.py`; tests: `python/test_planned_references.py`; ontology: `planned-reference-rules.ttl`; vectors: `planned-reference-test-vectors.json`.

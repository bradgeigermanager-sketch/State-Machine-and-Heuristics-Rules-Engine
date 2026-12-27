# Causal Attribution and Reason Verification

## Purpose

Prevent an unknown activity, condition, event, decision, or state from being assigned an assumed cause, motive, purpose, rationale, or responsibility. Require affirmative retrieval of authoritative or contemporaneous reasons when those reasons materially matter.

This module complements:
- absence-of-evidence handling;
- missingness normative guardrails;
- association-inference controls;
- decision validity and adverse-finding safeguards.

## Distinct questions that must not be collapsed

For every material event or state, distinguish:

1. **Occurrence:** Did the activity, event, condition, or state exist?
2. **Description:** What precisely happened or was observed?
3. **Cause:** What produced it?
4. **Motivation or intent:** What, if anything, motivated an actor?
5. **Purpose:** What objective was intended?
6. **Rationale:** What reasons were actually considered or relied upon?
7. **Responsibility:** Who had the relevant duty, capacity, control, and causal contribution?
8. **Documentation:** What records support each answer, and were authoritative records sought?

Evidence for one question does not automatically answer the others. A documented event does not establish its cause. A documented outcome does not establish the decision-maker's actual rationale. A person's role or association does not establish motive or responsibility.

## Epistemic statuses

Use separate statuses for each proposition:
- ESTABLISHED: supported by identified, sufficiently reliable evidence.
- SUPPORTED_INFERENCE: inferentially supported, with premises and limits stated.
- PLAUSIBLE: possible explanation, not established.
- UNKNOWN: insufficient evidence or no adequate inquiry.
- NOT_DOCUMENTED: no relevant record located in the sources actually searched.
- NOT_SEEKED: relevant records or explanations have not yet been sought.
- UNAVAILABLE: identified evidence cannot presently be obtained.
- DISPUTED: material competing accounts or evidence exist.
- CONFLICTED: material evidence is mutually inconsistent and unresolved.
- NOT_APPLICABLE: the causal/reason question does not apply.

Do not collapse NOT_SEEKED, NOT_DOCUMENTED, UNAVAILABLE, UNKNOWN, DISPUTED, and CONFLICTED into one generic absence label.

## Required inquiry before assigning a definitive reason

When cause, motivation, purpose, or rationale materially affects a conclusion or action:
1. Identify the exact proposition whose reason is being asserted.
2. Identify the relevant time, actor, activity/state, and scope.
3. Identify likely primary sources: contemporaneous records, decision documents, system logs, policies, communications, direct participants, or the designated record custodian.
4. Seek the sources reasonably available and document what was searched, by whom, when, and with what result.
5. Seek clarification from an appropriate participant or decision-maker when records are absent, ambiguous, or incomplete and such inquiry is fair and practicable.
6. Assess provenance, authority, contemporaneity, completeness, independence, and contrary evidence.
7. State whether the result is established, inferential, plausible, unknown, unavailable, disputed, or conflicted.
8. Preserve alternative explanations where the evidence does not distinguish among them.

A search that has not occurred cannot be described as a search that found no record. A search of one source cannot support a universal claim that no documentation exists.

## Causal attribution safeguards

Do not infer that a person caused an event or condition merely because they:
- were nearby, affiliated, assigned, copied, informed, or associated;
- had access, opportunity, or a relevant role;
- benefited from the outcome;
- were the last known person to interact with a system or record;
- cannot presently explain the event;
- are unable to produce a record;
- are connected to another person who may have caused it.

Causal attribution requires a defined causal proposition, evidence of the relevant conduct or mechanism, temporal and factual fit, consideration of alternative causes, and an appropriate causal standard. Distinguish factual contribution from legal responsibility, fault, intent, and culpability.

## Motivation and rationale safeguards

Do not infer intent, motive, purpose, or subjective rationale solely from:
- an outcome or consequence;
- a person's identity, role, affiliation, interests, or presumed incentives;
- a customary or stereotypical explanation;
- a later explanation presented as contemporaneous;
- silence, missing documentation, inability to recall, or lack of cooperation;
- an assumed organizational practice.

A rationale may be documented without being the actual or exclusive motivation. A stated reason is evidence of what was stated; corroboration may be needed to establish whether it was the actual operative reason. Preserve that distinction.

## Documentation-seeking and reporting

Record:
- proposition for which a reason is sought;
- sources expected or reasonably likely to contain it;
- sources actually searched;
- search scope, date, and responsible searcher;
- requests made and responses received;
- sources not searched and why;
- evidence found, including negative search results;
- unresolved gaps, conflicts, and alternative explanations.

Use precise language:
- "The cause has not been established."
- "No explanation was located in the records searched: [identify sources]."
- "The relevant records have not yet been requested."
- "The stated rationale is [X]; whether it was the actual operative reason remains unverified."
- "Several explanations remain possible; available evidence does not distinguish among them."

Avoid:
- "This happened because..." when cause is unknown.
- "They intended to..." without adequate intent evidence.
- "The reason was..." when only a plausible explanation exists.
- "No documentation exists" when only a limited search occurred.

## Relationship to adverse findings

An unexplained event is not, by itself, misconduct, negligence, concealment, obstruction, bad faith, or non-compliance. Equally, an unexplained event is not proof that conduct was proper. Any adverse or exculpatory conclusion must satisfy its own independently defined evidentiary and procedural requirements.

## Machine-enforceable invariants

- Event occurrence does not entail cause.
- Outcome does not entail motivation or rationale.
- Role, access, proximity, association, or opportunity does not entail causal responsibility.
- NOT_SEEKED does not entail NOT_DOCUMENTED.
- A limited search does not entail universal absence of records.
- A stated reason does not automatically entail actual operative reason.
- Missing explanation does not entail intent, concealment, obstruction, fault, or exoneration.
- Unknown cause remains unknown unless new evidence changes its status.
- Every inferential conclusion must identify premises, alternatives considered, and scope limits.

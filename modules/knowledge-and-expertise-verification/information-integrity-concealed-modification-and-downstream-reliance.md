# Information Integrity, Concealed Modification, and Downstream Reliance

## Governing principle

Information must be assessed according to what it is, where it came from, what has happened to it, what it currently supports, and how it is represented to later users. Information that has been altered, selectively presented, corrupted, superseded, rendered stale, or otherwise made inaccurate must not be treated as unchanged, original, verified, current, or reliable merely because its changed status was not disclosed or recorded.

The same protection applies downstream: recipients, analysts, systems, and decision-makers must not silently convert an unverified or modified representation into an authoritative fact. At the same time, discrepancy, omission, or inaccurate presentation alone does not establish who caused it, what they knew, or whether it was deliberate.

## 1. Preserve distinct information states

Record separately:
- ORIGINAL_AS_RECEIVED: preserved source as obtained, with provenance and integrity metadata;
- MODIFIED_DISCLOSED: transformation or alteration identified and documented;
- MODIFIED_UNDISCLOSED: evidence indicates alteration, but disclosure or change history is absent or inadequate;
- SELECTIVELY_PRESENTED: excerpt, subset, ordering, framing, or context omitted in a way that may affect interpretation;
- CORRUPTED_OR_DAMAGED: content or structure changed unintentionally or through technical failure;
- STALE_OR_SUPERSEDED: once-valid information no longer current for the asserted purpose;
- UNVERIFIED: identity, provenance, integrity, accuracy, or authority not established;
- DISPUTED_OR_CONFLICTED: material sources or interpretations conflict;
- CORRECTED: a new, traceable correction exists;
- WITHDRAWN_OR_REVOKED: source or claim is no longer authorized for use;
- UNKNOWN: available evidence does not establish the relevant state.

These labels are not moral or legal findings. One item may have several applicable attributes, such as modified, stale, disputed, and partially verified. Preserve the original and represent each derivative as a distinct, linked artifact.

## 2. Distinguish how inaccuracies arise

Investigate possible mechanisms without prematurely assigning intent:
- deliberate fabrication, falsification, deceptive alteration, or concealment;
- knowing use or continued circulation after learning of a material inaccuracy;
- selective omission, decontextualization, misleading aggregation, or distorted presentation;
- careless creation, transcription, calculation, review, maintenance, or version control;
- accidental error, corruption, transmission loss, software defect, or mistaken substitution;
- outdated information that was once accurate;
- reasonable disagreement, uncertain measurement, ambiguous definitions, or evolving evidence;
- unknown or mixed causes.

An intentional edit is not necessarily deceptive: authorized corrections, redactions, normalization, translations, and transformations can be legitimate when their nature, purpose, scope, and effect are disclosed and traceable. Conversely, a representation can mislead through omission or framing without changing the underlying source bytes.

## 3. Record modification and transformation history

For each source and derivative, capture where proportionate and permitted:
- stable artifact identifier, source identity, issuer or custodian, version, date, and retrieval time;
- original file or faithful authorized preservation, content hash or integrity evidence;
- exact transformation, changed fields or passages, omitted context, normalization, extraction, translation, redaction, or calculation;
- author or system, time, reason, authority, tool or method, and review;
- whether changes were disclosed, to whom, when, and in what form;
- known limitations, uncertainty, OCR/extraction errors, missing attachments, and unresolved discrepancies;
- links from every derivative and claim back to exact source versions and locators;
- supersession, correction, withdrawal, and downstream notification history.

Do not overwrite the original with a derivative. Do not let a summary, transcription, extracted field, screenshot, or transformed dataset silently inherit the source's verification status.

## 4. Detect misleading presentation and status laundering

Check whether information is:
- described as original when it is edited, reconstructed, summarized, or generated;
- described as complete when it is partial or selectively excerpted;
- described as current when its effective date or currency is unknown or expired;
- described as verified when only identity, format, or receipt was checked;
- attributed to a source that does not support the asserted proposition;
- presented without material qualifications, exceptions, contrary evidence, uncertainty, or surrounding context;
- combined with other data in a way that changes meaning, population, denominator, or comparability;
- copied forward after a correction, retraction, revocation, or superseding version;
- stripped of metadata, provenance, caveats, or change history;
- treated as reliable because multiple downstream copies repeat the same originating error.

Repetition is not independent corroboration when copies share a common source or transformation chain.

## 5. Downstream recipient and analyst safeguards

A later user should establish, in proportion to the decision's stakes:
- what exact artifact and version was received;
- whether it is original, derivative, partial, transformed, or generated;
- whether integrity, provenance, authority, currency, and substantive accuracy were separately checked;
- whether the claimed proposition is actually supported by the cited passage, field, or data;
- whether known changes, limitations, omissions, and conflicts were carried forward;
- whether independent corroboration is genuinely independent;
- whether the recipient knew of, was notified of, or had reason to investigate a material discrepancy;
- whether the recipient represented the information's status accurately to others.

A recipient's failure to recognize an undisclosed modification does not prove knowing participation. Nor does lack of actual knowledge automatically establish that reliance was reasonable; that requires context-specific assessment of notice, role, stakes, warning signs, access, and feasible verification.

## 6. Separate accuracy, representation, knowledge, reliance, and effect

Assess these as distinct propositions:
1. **Content accuracy:** Is the information true or accurate within a defined scope and time?
2. **Integrity:** Has it remained unchanged, or are changes fully accounted for?
3. **Provenance and authority:** Where did it originate, and is the source authoritative for this purpose?
4. **Representation:** How was it described to recipients?
5. **Knowledge and notice:** Who knew, was told, or had a justified reason to investigate?
6. **Reliance:** Who actually used it, for what purpose, and on what basis?
7. **Causal effect:** Did the information or its representation materially affect a decision or outcome?
8. **Responsibility and remedy:** Who had relevant control, duty, opportunity, and role in correction or notification?

A correct source may be misrepresented. A faithfully copied source may be inaccurate. An accurate excerpt may be misleading without context. An inaccurate item may not have been relied upon. Reliance does not prove the recipient knew of an error.

## 7. Correction, containment, and propagation control

When a material inaccuracy or concealed change is discovered:
- preserve the original and the inaccurate version as evidence, subject to lawful retention and privacy controls;
- identify the earliest known point of divergence and the affected version lineage;
- stop or qualify further circulation where proportionate and authorized;
- issue a correction that identifies what was wrong, what changed, what remains uncertain, and the correct version or interpretation;
- identify downstream copies, reports, models, decisions, recipients, and dependent analyses;
- notify affected recipients when material reliance or risk is reasonably possible and notification is authorized or required;
- reassess decisions and calculations that used the affected information;
- retain correction, withdrawal, and supersession links so old versions are not silently mistaken for current ones;
- protect legitimate confidentiality, privilege, security, privacy, and lawful redaction without falsely describing restricted information as nonexistent or verified.

A correction should not erase the audit trail. A later correction does not by itself prove earlier deception; failure to correct after notice may create a distinct prospective issue.

## 8. Proportionality and verification depth

Verification should reflect materiality, source risk, change indicators, intended use, reversibility, and consequences. High-impact decisions require stronger source authentication, independent checks, version pinning, and explicit review of contrary evidence. Low-impact exploratory use may proceed with clear uncertainty labels.

Do not demand impossible certainty or repeat checks that add no value. Do not treat urgency, convenience, institutional status, confidence, polished formatting, or repeated circulation as substitutes for evidence. If verification cannot be completed, narrow the claim, qualify it, seek an authoritative source, defer the dependent decision, or record an authorized exception.

## 9. Non-entailments

- Missing change disclosure does not prove no change occurred.
- A changed artifact does not by itself prove deception or misconduct.
- A discrepancy does not identify its author or cause.
- An intentional modification does not automatically establish deceptive purpose.
- An inaccurate statement does not automatically establish knowledge, recklessness, or fraud.
- A once-accurate source does not remain current indefinitely.
- A hash match establishes byte identity relative to a reference hash, not truth or authority.
- A source's authenticity does not establish every claim made about it.
- Repeated copies are not independent corroboration when they share a source.
- An accurate excerpt can still mislead through omitted context.
- A recipient's use does not prove knowledge of an inaccuracy.
- A recipient's lack of knowledge does not automatically establish reasonable reliance.
- A correction does not automatically establish prior culpability.
- Failure to correct after notice is a separate question from the original creation of the error.
- Unavailable or restricted information does not prove concealment, falsity, or nonexistence.
- Absence of a recorded alteration does not establish an unchanged artifact.

## Minimum information-integrity record

Record artifact and version identity; original-source location; provenance and integrity checks; content and effective dates; transformation and omission history; actor/system and authority where known; disclosure and notice history; accuracy and currency scope; limitations and conflicting sources; recipients and downstream uses; reliance and decision links; correction, notification, and supersession events; and unresolved unknowns.

## Governing test

What exact information was created or received; what changed, was omitted, became stale, or was inaccurately represented; who changed, maintained, transmitted, or relied on it; what did each person know or have reason to verify at the relevant time; was the change disclosed and traceable; did downstream users preserve its true status; and were affected claims, calculations, and decisions corrected without erasing provenance?

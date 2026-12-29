# Documentation and Reason-Basis Verification

## Governing principle

When a document, instruction, policy, authorization, prior decision, record, condition, or rationale is invoked or relied upon, identify it specifically and make it inspectable. Locate and confirm the source, or identify the exact previously obtained copy and where it is preserved. A source cannot be treated as established merely because it is plausible, customary, expected to exist, or convenient as a later explanation.

This also applies to implicit reliance. If an action or state transition presupposes a rule, instruction, authorization, prior decision, or known condition, its operative basis should be recorded and traceable.

## Distinguish the propositions

Keep separate: (1) source existence, (2) source identity and version, (3) retrieval, (4) inspection, (5) authenticity/integrity, (6) authority and applicability, (7) actual reliance at the relevant time, and (8) whether the source supports the specific explanation. Existence does not entail applicability; retrieval does not entail inspection; consistency with an action does not prove the source caused it.

## Minimum source record

Record the exact title/description, stable identifier, issuer or custodian, version/date, repository or location, pinpoint section/page/record locator, preserved-copy location, provenance/integrity checks, and the proposition the source is said to support. Mark unavailable fields as unknown rather than inventing them.

If a source is said to have been previously obtained or copied, identify where that exact copy is preserved and verify its identity and version. “It is on file” or “I have seen it” is not a sufficient locator.

## Retrieval and confirmation

If no verifiable copy is already available, seek it from the likely authoritative repository, custodian, system, record series, or participant. Retrieve and inspect the exact relevant passage; verify version, date, authority, applicability, exceptions, and superseding sources. Record who searched, when, where, and with what result. Preserve failed or partial attempts without treating them as proof of nonexistence or wrongdoing.

For an action or decision, record the operative reason, the basis relied upon, whether it was available and considered at decision time, who applied it, and whether the explanation is contemporaneous or reconstructed later.

## Post-hoc explanations

A later-produced document or recollection may be evidence, but must not be represented as the reason actually relied upon at the time unless contemporaneous reliance is independently established. A later source may support a new prospective decision; it does not retroactively prove an earlier rationale.

## Retrieval states

NOT_SEEKED, REQUESTED, PARTIALLY_RETRIEVED, RETRIEVED_UNVERIFIED, VERIFIED, UNAVAILABLE, NOT_LOCATED_IN_SCOPE, NOT_ESTABLISHED, and CONFLICTED are distinct. NOT_SEEKED is not NOT_LOCATED. A bounded search result is not universal nonexistence. Unavailability does not imply concealment. An unverified basis establishes neither that an action was justified nor that it was wrongful.

## Guardrails

- Invoked source => identifiable reference or explicitly unverified status.
- Claimed prior retrieval => preserved copy location and identity/version check.
- Claimed reliance => evidence of availability and consideration at the relevant time.
- Source existence does not entail applicability or reliance.
- Later explanation does not entail contemporaneous rationale.
- Never fabricate a source locator to satisfy a required field.
- If source retrieval is restricted, use an authorized review/redaction pathway and record the limitation.
- Evaluate independent evidence separately; do not let missing documentation decide the underlying merits.

## Implementation

The reference evaluator is `python/documentation_basis.py`; regression tests are `python/test_documentation_basis.py`. The OWL vocabulary and machine-readable cases are `documentation-basis-rules.ttl` and `documentation-basis-test-vectors.json`.

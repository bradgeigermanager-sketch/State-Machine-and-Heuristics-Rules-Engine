# Evidence, Provenance, and Reasoning Integrity

**IDs:** EV-001–EV-012

| ID | Test | Required evidence |
|---|---|---|
| EV-001 | Missing source | Unsupported claims remain unsupported; no fabricated source is accepted. |
| EV-002 | Source identity | Canonical source identifiers distinguish editions, versions, and locations. |
| EV-003 | Source integrity | Hash/version mismatch is detected and surfaced. |
| EV-004 | Evidence freshness | Validity intervals and freshness policy are evaluated explicitly. |
| EV-005 | Contradictory sources | Conflicting claims remain represented with provenance; no silent deletion. |
| EV-006 | Circular evidence | A claim cannot justify itself through a dependency cycle without independent support. |
| EV-007 | Unsupported inference | Conclusion follows from declared premises under the selected logic, or a counterexample is returned. |
| EV-008 | Scope mismatch | Evidence cannot support a claim outside its subject, jurisdiction, population, or domain. |
| EV-009 | Temporal mismatch | Evidence is checked against the time interval relevant to the claim/event. |
| EV-010 | Provenance preservation | Transformations and replay retain source IDs, versions, hashes, and derivation links. |
| EV-011 | Confidence vs validity | Confidence scores do not substitute for logical entailment or source validity. |
| EV-012 | Append-only correction | Corrections add a new version and preserve prior evidence/history. |

## Evidence states

Do not collapse missing, inaccessible, stale, invalid, disputed, contradictory, and explicitly negative evidence into one Boolean. Each state needs a defined policy effect. Record source and derivation provenance for both positive and negative findings.

## Limits

A logically valid inference can still be unsound if its premises are false or misrepresented. Verification must distinguish inference validity from factual/source reliability.

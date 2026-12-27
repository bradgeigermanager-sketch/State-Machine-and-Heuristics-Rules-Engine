# Cross-System Integration and Adapter Conformance

**IDs:** IX-001–IX-012

| ID | Test | Required evidence |
|---|---|---|
| IX-001 | Rules engine to state machine | Typed, versioned rule outcomes map to transitions without semantic loss. |
| IX-002 | State machine to action executor | Action category, authorization, idempotency, and failure policy are honored. |
| IX-003 | Policy registry | Exact immutable policy version and provenance are retained. |
| IX-004 | Evidence registry | Evidence IDs resolve to immutable versions and integrity metadata. |
| IX-005 | Procedure-template compilation | Requirements compile into validated, traceable workflow definitions. |
| IX-006 | Workflow serialization | Encode/decode round trip preserves identifiers and semantics. |
| IX-007 | PostgreSQL rollback | Failed transaction leaves no partial durable mutation. |
| IX-008 | Journal reconstruction | Replay reconstructs state/context from trusted, validated events. |
| IX-009 | Adapter conformance | Each persistence/runtime adapter passes the same portable behavioral vectors. |
| IX-010 | Version migration | Migration preserves declared semantics or emits explicit incompatibility. |
| IX-011 | External side-effect failure | Outbox, compensation, or reconciliation is explicit; database rollback is not claimed to undo external effects. |
| IX-012 | Registry consistency | Machine, policy, evidence, and report references resolve to pinned versions. |

## Adapter test contract

Run the same fixture and expected-result vectors against each adapter. Record adapter name/version, database/runtime version, transaction isolation, retry policy, and any unsupported capability. Differences must be declared rather than normalized away.

## External effects

For irreversible or remote actions, test the failure windows before dispatch, after dispatch/before acknowledgment, after acknowledgment/before journal commit, and during retry/replay. Exactly-once claims require a protocol and idempotency boundary; they cannot be inferred from a local transaction.

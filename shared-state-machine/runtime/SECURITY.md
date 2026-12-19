# Runtime Security and Trust Boundaries

- Machine definitions and event payloads are untrusted data.
- Guard and action implementations are registered by trusted application code; definitions cannot embed executable code.
- Guards receive a deep-copied context and must be side-effect free.
- Runtime 0.1 permits only registered pure/context-write actions. External and irreversible effects are rejected until the saga/reconciliation layer is implemented.
- Never place credentials or secrets in event payloads or execution journals.
- The in-memory event deduplication set is not durable and does not protect against replay after restart.
- The JSONL journal is a local development adapter, not a substitute for transactional persistence, access control, encryption, or tamper-evident storage.

# Workflow Framework and Immutable Registry

**Status:** Initial reference implementation  
**Version:** 0.2.0

## Framework facade

`WorkflowFramework` composes the design-time capabilities behind one API:

- `generate(requirements_register, **options)`
- `validate(definition)`
- `simulate(definition, max_paths, max_depth)`
- `tracker(definition)`
- `register(definition, approval)`
- `registered(workflow_id=None)`
- `retrieve(workflow_id, version=None)`

It is a facade over existing modules, not a separate execution engine.

## Registry invariants

1. Only definitions with `metadata.status = approved` can be registered.
2. Registration requires an external approval record with approver, timestamp, reference, and exact canonical definition digest.
3. A definition must pass the validator and remain inactive. Registration is not activation.
4. A workflow ID + version identifies one immutable definition. Different content at that version is rejected.
5. New versions must be strictly greater under numeric semantic-version ordering.
6. Stored objects are content-addressed by SHA-256. The registry event log is append-only.
7. Every registration event records the object digest, approver, approval reference, timestamp, and previous version.
8. Retrieval re-computes and verifies the digest. The verify command checks every event/object pair.
9. Identical registration requests are idempotent.
10. Registry state is separate from workflow run state. No executions are created by registration.

## Storage layout

```text
registry-root/
  registry.jsonl
  objects/
    <workflow-id-hash>/
      <semantic-version>/
        <sha256>.json
```

Each immutable object envelope contains the exact workflow definition, approval evidence, and digest. The JSONL event log is the catalog; no mutable search index is authoritative. Search indexes and user interfaces can be rebuilt from it.

## CLI

```bash
# Definition must already be reviewed and marked approved.
workflow-generator registry register approved-definition.json \
  --approval approval-record.json --registry ./workflow-registry

workflow-generator registry list --registry ./workflow-registry
workflow-generator registry list --workflow-id generated.example --registry ./workflow-registry
workflow-generator registry get generated.example --version 1.0.0 --registry ./workflow-registry
workflow-generator registry verify --registry ./workflow-registry
```

The approval record must match `schemas/approval-record.schema.json`. Its `definition_digest` is the SHA-256 digest of canonical JSON (sorted keys, compact separators, UTF-8). Approval evidence is external input; this package does not authenticate approvers or cryptographically verify signatures.

## Security and operational boundaries

- The reference store assumes a trusted local filesystem and one registry root.
- A short exclusive lock serializes writers in this implementation; stale-lock recovery and multi-host coordination are not implemented.
- Filesystem permissions, backups, encryption at rest, access control, retention, and audit-log export are deployment responsibilities.
- The event log is append-only by application convention, not tamper-proof against an administrator who can rewrite the filesystem.
- No activation, scheduling, queueing, execution, or live tracker synchronization occurs.
- Production deployment should replace or wrap this adapter with a transactional database/object store, authenticated authorization service, signed approval evidence, and a durable audit system.

## Extension points

The next registry layer should add typed catalogs for reusable workflow templates, subprocesses, processing operators, data contracts, policies, and generated view definitions. These should share stable identity, immutable versions, content digests, provenance, compatibility declarations, and explicit lifecycle states. The initial registry deliberately implements workflow definitions first so the core immutability and approval rules can be tested before expanding the artifact types.

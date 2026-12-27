# USMS Formal Verification Framework

**Status:** Draft, additive to USMS 1.0.0-draft.1. The verification catalogue, gate policy, report schema, and authority interfaces are versioned independently.

## Representation and enforcement layers

This framework combines complementary standards:

1. RDF/Turtle represents verification concepts and relationships as a graph.
2. OWL 2 RL axioms define class/property semantics, subclassing, domains, ranges, and disjointness. The validator invokes OWL RL inference, not complete OWL DL reasoning.
3. SHACL validates catalogue, profile, execution, evidence metadata, and report graph constraints.
4. A fail-closed application gate enforces operational requirements and cryptographically checks evidence files.
5. The Verification Authority authenticates signed reports, constrains evidence paths, checks freshness and replay, and issues machine-bound signed attestations.

The JSON catalogue remains the canonical authored registry. Executable logic coverage includes a bounded finite-domain first-order fragment and a propositional evaluator. Predicate evaluation uses explicit finite structures and a closed-world interpretation; it is not an OWL open-world entailment result.

## Operational guardrails

- `guardrails/verification-gate.json` declares mandatory test sets.
- `guardrails/test-bindings.json` maps stable catalogue IDs to actual pytest node IDs.
- `guardrails/verification_gate.py` checks implementation status, bindings, exactly-one PASS execution, version pins, and evidence integrity.
- The runner records a SHA-256 digest and byte count for every evidence file. The gate re-reads the file and verifies both values.
- `../validation/validate_verification_graph.py` validates the catalogue/profile graph.
- `../validation/validate_verification_report.py` validates a captured report as RDF/SHACL before the fail-closed gate is evaluated.
- `guardrails/verification_authority.py` authenticates a trusted issuer signature, pins machine identity/version/digest and profile, constrains report and evidence references to separate trusted roots, enforces report freshness, consumes replay identifiers, and signs the resulting attestation.
- `guardrails/postgres_replay_store.py` implements durable cross-process replay consumption and writes the full machine-bound ALLOW decision (profile, machine ID/version/digest, audience, report/issue timestamps, and attestation digest) to an append-only ledger.
- `guardrails/postgres_authorization_audit.py` records both ALLOW and BLOCK attempts in a separate append-only audit table. The authority fails closed if a configured audit sink cannot persist the decision.
- Both tables are created by migration `persistence/postgresql/002_verification_authorizations.sql`.
- `runtime/usms/verification.py` provides a runtime-side signed-attestation verifier; protected machines require this independent verifier as well as the authority callback.
- Protected machine definitions must pin `verification_profile_id`, `verification_audience`, and `verification_report_envelope`.
- `../validation/test_verification_authority.py` exercises signature tampering, stale reports, machine digest mismatch, report/evidence path traversal, and replay.
- `../validation/test_postgres_replay_store.py` checks SQL and input contracts; `../validation/test_postgres_replay_store_integration.py` verifies one-time consumption against a live PostgreSQL service. The authorization audit has corresponding contract and live PostgreSQL tests.

Missing, modified, unreadable, unsupported, non-PASS, or version-mismatched evidence blocks. NOT_APPLICABLE is not accepted by this baseline; future waivers must be explicit, authorized, scoped, versioned, and audited.

## Intended pipeline

1. Machine/profile declares which verification gate applies to an operation.
2. Pipeline resolves mandatory test IDs from the versioned gate policy.
3. CI executes bound tests and records a machine-readable report.
4. SHACL validates the report graph and its execution/evidence metadata.
5. The application gate verifies exact catalogue, machine, and evaluator versions and evidence bytes.
6. The replay store atomically consumes the issuer/report-run pair.
7. The authority issues a signed attestation; operation proceeds only after the runtime validates the exact machine-bound authorization result.

CI executes the invariant-protected-commit profile against a formal logic/invariant fixture and uploads the report plus per-test output. This enforces the declared baseline in CI. It does not yet automatically intercept every runtime dispatch or external action. Runtime adapters must call the authority with a report for the actual machine version before protected operations.

## Trust and deployment boundaries

- The current report and attestation signing implementation uses HMAC as a pluggable reference mechanism. It requires securely provisioned keys and does not provide public-key signatures, key rotation, revocation, or hardware-backed key custody.
- `InMemoryReplayStore` is test-only. Production deployments must use a durable shared store such as `PostgresReplayStore`, and must apply migration 002.
- CI fixture keys and fixture reports are test material only; they must never authorize production machines.
- The runtime requires a separate attestation-verifier callback and checks signature, expiry, audience, profile, machine identity/version, and definition digest before protected dispatch. The HMAC runtime verifier is a reference mechanism; production key custody and asymmetric verification remain deployment responsibilities.
- A durable replay record prevents reuse of a report run ID across processes. Operational retention, backup, and database permissions remain deployment responsibilities.

## Standards boundaries

- Turtle is a serialization syntax, not a logic system by itself.
- OWL derives logical consequences; it is not a substitute for SHACL or application authorization.
- SHACL validates graph structure; it does not prove arbitrary Python behavior.
- The gate evaluates recorded test evidence; it does not itself execute pytest.
- PASS applies only to the exact model, versions, assumptions, evidence, and explored bounds recorded in the report.

## Run validation

    python shared-state-machine/validation/validate_verification_graph.py
    python shared-state-machine/validation/validate_verification_report.py --report /path/to/report.json
    python -m pytest -q shared-state-machine/validation/test_verification_gate.py
    python -m pytest -q shared-state-machine/validation/test_verification_authority.py
    python -m pytest -q shared-state-machine/validation/test_postgres_replay_store.py
    python -m pytest -q shared-state-machine/validation/test_postgres_replay_store_integration.py
    python -m pytest -q shared-state-machine/runtime/tests/test_predicate_logic.py

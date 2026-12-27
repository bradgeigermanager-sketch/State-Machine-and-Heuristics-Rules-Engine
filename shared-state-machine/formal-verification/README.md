# USMS Formal Verification Framework

**Status:** Draft, additive to USMS 1.0.0-draft.1; formal verification catalogue 1.0.0-draft.3 and gate policy 1.0.0-draft.3.

## Representation and enforcement layers

This framework combines complementary standards:

1. RDF/Turtle represents verification concepts and relationships as a graph.
2. OWL 2 RL axioms define class/property semantics, subclassing, domains, ranges, and disjointness. The validator invokes OWL RL inference, not complete OWL DL reasoning.
3. SHACL validates catalogue, profile, execution, evidence metadata, and report graph constraints.
4. A fail-closed application gate enforces operational requirements and cryptographically checks evidence files.
5. The Verification Authority authenticates signed reports, constrains evidence paths, checks freshness and replay, and issues machine-bound signed attestations.

The JSON catalogue remains the canonical authored registry. Executable logic coverage includes a bounded finite-domain first-order fragment and a propositional evaluator. Predicate evaluation uses explicit finite structures and a closed-world interpretation; it is not an OWL open-world entailment result.

## Operational guardrails

- guardrails/verification-gate.json declares mandatory test sets.
- guardrails/test-bindings.json maps stable catalogue IDs to actual pytest node IDs.
- guardrails/verification_gate.py checks implementation status, bindings, exactly-one PASS execution, version pins, and evidence integrity.
- The runner records a SHA-256 digest and byte count for every evidence file. The gate re-reads the file and verifies both values.
- ../validation/validate_verification_graph.py validates the catalogue/profile graph.
- ../validation/validate_verification_report.py validates a captured report as RDF/SHACL before the fail-closed gate is evaluated.
- guardrails/verification_authority.py authenticates a trusted issuer signature, pins machine identity/version/digest and profile, constrains evidence references to a trusted root, enforces report freshness, consumes replay identifiers, and signs the resulting attestation.
- ../validation/test_verification_authority.py exercises signature tampering, stale reports, machine digest mismatch, path traversal, and replay.

Missing, modified, unreadable, unsupported, non-PASS, or version-mismatched evidence blocks. NOT_APPLICABLE is not accepted by this baseline; future waivers must be explicit, authorized, scoped, versioned, and audited.

## Intended pipeline

1. Machine/profile declares which verification gate applies to an operation.
2. Pipeline resolves mandatory test IDs from the versioned gate policy.
3. CI executes bound tests and records a machine-readable report.
4. SHACL validates the report graph and its execution/evidence metadata.
5. The application gate verifies exact catalogue, machine, and evaluator versions and evidence bytes.
6. Operation proceeds only after ALLOW.

CI executes the invariant-protected-commit profile against a formal logic/invariant fixture and uploads the report plus per-test output. This enforces the declared baseline in CI. It does not yet automatically intercept every runtime dispatch or external action. Runtime adapters must call the gate with a report for the actual machine version before protected operations.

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
    python -m pytest -q shared-state-machine/runtime/tests/test_predicate_logic.py

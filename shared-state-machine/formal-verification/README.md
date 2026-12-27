# USMS Formal Verification Framework

**Status:** Draft, additive to USMS 1.0.0-draft.1; formal verification catalogue 1.0.0-draft.3 and gate policy 1.0.0-draft.3.

## Representation and enforcement layers

This framework deliberately combines three complementary standards:

1. RDF/Turtle represents verification concepts and relationships as a graph.
2. OWL 2 RL axioms in ontology/usms-verification.ttl define class/property semantics, subclassing, domains, ranges, and disjointness. The validator invokes OWL RL inference; it does not claim complete OWL DL reasoning. OWL is not treated as an operational policy engine.
3. SHACL shapes in shapes/verification-shapes.ttl validate catalogue and execution graph constraints.

The JSON catalogue remains the canonical authored registry for this first iteration. Executable logic coverage includes a bounded finite-domain first-order fragment and a propositional evaluator. Predicate evaluation uses explicit finite structures and a closed-world interpretation; it is not an OWL open-world entailment result.

## Operational guardrails

- guardrails/verification-gate.json declares mandatory test sets for logic evaluation and protected commits.
- guardrails/test-bindings.json maps stable catalogue IDs to actual pytest node IDs.
- guardrails/verification_gate.py checks implementation status, executable bindings, exactly-one PASS execution, version pins, and evidence integrity.
- Evidence files are SHA-256 hashed at capture time. The gate re-reads each referenced file and verifies both its digest and byte count; a missing, modified, or unreadable artifact blocks the gate.
- ../validation/validate_verification_graph.py projects the canonical catalogue and profiles into RDF and runs SHACL validation.

A missing test, absent binding, unsupported test, non-PASS result, missing or modified evidence, or version mismatch blocks the gate. NOT_APPLICABLE is not accepted by this baseline; future waivers must be explicit, authorized, scoped, versioned, and audited.

## Intended pipeline

1. Machine/profile declares which verification gate applies to an operation.
2. Pipeline resolves mandatory test IDs from the versioned gate policy.
3. CI executes bound tests and records a machine-readable report.
4. Gate validates the report against exact catalogue and machine versions and verifies evidence bytes against recorded SHA-256 digests.
5. Operation proceeds only after ALLOW; all other outcomes block or require explicit review.

The CI pipeline executes the invariant-protected-commit profile against a formal logic/invariant fixture and uploads the report plus per-test output as an artifact. This enforces the declared baseline in CI. It does not yet automatically intercept every runtime dispatch or external action. Runtime adapters must call the gate with a report for the actual machine version before protected operations; do not claim universal runtime enforcement until those call sites are wired and tested.

## Standards boundaries

- Turtle is a serialization syntax, not a logic system by itself.
- OWL derives logical consequences from ontology axioms; it is not a substitute for SHACL or application authorization.
- SHACL validates graph shapes; it does not prove arbitrary Python behavior.
- The gate evaluates recorded test evidence; it does not itself execute pytest.
- PASS applies only to the exact model, versions, assumptions, evidence, and explored bounds recorded in the report.

## Run validation

Install rdflib, pyshacl, owlrl, and pytest, then run from repository root:

    python shared-state-machine/validation/validate_verification_graph.py
    python -m pytest -q shared-state-machine/validation/test_verification_gate.py
    python -m pytest -q shared-state-machine/runtime/tests/test_predicate_logic.py

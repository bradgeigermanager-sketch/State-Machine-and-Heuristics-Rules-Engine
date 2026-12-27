# USMS Validation

Install jsonschema, rdflib, pyshacl, pytest, and psycopg as needed. Run:

    python shared-state-machine/validation/validate_usms.py
    python shared-state-machine/validation/validate_formal_catalogue.py
    python shared-state-machine/validation/validate_verification_graph.py
    python -m pytest -q shared-state-machine/validation

The validators check schemas, machine examples and semantic references; formal catalogue IDs and category documents; RDF vocabulary and SHACL constraints; and fail-closed gate behavior for missing tests, unsupported tests, non-PASS results, missing evidence, and version mismatches.

Definition validation is not proof of runtime conformance. CI execution and operation-level gate invocation are separate requirements.

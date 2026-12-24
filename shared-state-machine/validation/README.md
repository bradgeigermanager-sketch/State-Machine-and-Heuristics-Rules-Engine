# USMS Validation

Run locally:

    python -m pip install "jsonschema[format]>=4.23,<5"
    python shared-state-machine/validation/validate_usms.py

The validator checks:
- every schema against the Draft 2020-12 meta-schema;
- machine examples against the machine schema and its local references;
- unique state and transition IDs;
- initial-state, parent, and compound-child references;
- transition source/target references;
- guard and action declarations;
- branching and unknown-guard policy requirements;
- state-hierarchy cycles.

The GitHub Actions workflow runs the same checks on relevant pushes and pull requests.

This is definition validation, not proof of runtime conformance. Runtime behavior still requires execution tests for transition selection, action effects, event ordering, recovery, persistence, and concurrency.

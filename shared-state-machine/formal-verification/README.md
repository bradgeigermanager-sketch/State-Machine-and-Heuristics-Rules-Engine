# USMS Formal Verification and Test Catalogue

**Catalogue:** `USMS-FORMAL-TEST-CATALOGUE`  
**Version:** 1.0.0-draft.1  
**Status:** Draft

## Purpose

This is the reusable verification catalogue for the Universal State-Machine Specification (USMS). It covers logic and inference, uncertainty, quantified rules, machine structure, invariants, transition selection, policy consistency, evidence provenance, temporal behavior, adversarial robustness and cross-system integration.

The catalogue is machine-readable in [test-catalogue.json](test-catalogue.json), with a JSON Schema at [schemas/formal-test-catalogue.schema.json](schemas/formal-test-catalogue.schema.json). Human-readable category specifications are in [test-catalogue/](test-catalogue/).

## Catalogue inventory

| Category | Prefix | Test count | Scope |
|---|---:|---:|---|
| Propositional logic and inference | `PL` | 12 | [Specification](test-catalogue/propositional-logic.md) |
| Three-valued logic and uncertainty | `TV` | 10 | [Specification](test-catalogue/three-valued-logic.md) |
| Predicate logic and quantified rules | `FO` | 10 | [Specification](test-catalogue/predicate-logic.md) |
| State-machine structural properties | `SM` | 12 | [Specification](test-catalogue/state-machine-structure.md) |
| Invariants and constraints | `IN` | 12 | [Specification](test-catalogue/invariants.md) |
| Transition selection and determinism | `TR` | 12 | [Specification](test-catalogue/transition-selection.md) |
| Policy, authorization and precedence | `PO` | 12 | [Specification](test-catalogue/policy-consistency.md) |
| Evidence, provenance and reasoning | `EV` | 12 | [Specification](test-catalogue/evidence-and-provenance.md) |
| Temporal logic and workflow progression | `TL` | 12 | [Specification](test-catalogue/temporal-logic.md) |
| Adversarial and robustness tests | `AD` | 12 | [Specification](test-catalogue/adversarial-robustness.md) |
| Cross-system integration and conformance | `IX` | 12 | [Specification](test-catalogue/integration.md) |

**Total: 128 stable test definitions across 11 categories.**

## Test status is not test outcome

Each definition has an implementation status:

- `implemented`: a corresponding executable test or behavior exists in the current draft implementation.
- `partially_implemented`: only part of the stated behavior is currently covered.
- `catalogue`: the case is defined but not yet linked to a dedicated executable test.
- `planned`: future evaluator, model checker or integration work is required.

An implementation status does not mean a particular CI run passed. Execution outcomes are separate: `PASS`, `FAIL`, `UNKNOWN`, `NOT_APPLICABLE`, `ERROR`, or `INCONCLUSIVE`.

## Required execution record

Every formal test execution should capture:

- test ID and catalogue version;
- machine, rule-set and policy identifiers and versions;
- evaluator and semantics version;
- assumptions, input model and truth assignments;
- state-space or time bounds, where applicable;
- outcome and timestamp/run identifier;
- counterexample, witness, trace or diagnostic when available.

A PASS is limited to the assumptions and model actually evaluated. The current finite propositional evaluator is not a predicate-logic or temporal-logic model checker.

## Current implementation boundary

The existing runtime provides finite propositional evaluation, strong Kleene three-valued evaluation, counterexample generation and an invariant integration test. The formal logic vectors are in [the conformance directory](../conformance/formal-logic-vectors.json).

Predicate logic, exhaustive state-space analysis, temporal verification and broad policy/evidence integrations remain planned. The catalogue deliberately records these requirements without claiming that they are already implemented.

## Validation

From the repository root:

```bash
python shared-state-machine/validation/validate_formal_catalogue.py
python -m pytest -q shared-state-machine/validation/test_formal_catalogue.py
```

The catalogue validator checks schema conformance, stable ID uniqueness, category references, required fields and the presence of each human-readable category document.

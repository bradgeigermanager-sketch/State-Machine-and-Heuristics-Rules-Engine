import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource


ROOT = Path(__file__).resolve().parents[1]
ELEMENTS = ROOT / "schemas" / "elements"
ENVELOPE_PATH = ROOT / "ontology" / "element-envelope.schema.json"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def metadata():
    return {
        "id": "example.test",
        "name": "Example",
        "version": "1.0.0",
        "status": "draft",
        "provenance": {"source_refs": ["test://fixture"]},
    }


def base(kind, spec):
    return {
        "apiVersion": "framework-elements/v1alpha1",
        "kind": kind,
        "metadata": metadata(),
        "spec": spec,
    }


@pytest.fixture(scope="module")
def registry():
    envelope = load_json(ENVELOPE_PATH)
    return Registry().with_resource(
        envelope["$id"], Resource.from_contents(envelope)
    )


@pytest.mark.parametrize("path", sorted(ELEMENTS.glob("*.schema.json")))
def test_element_schema_is_valid_draft_2020_12(path):
    schema = load_json(path)
    Draft202012Validator.check_schema(schema)


@pytest.mark.parametrize(
    ("filename", "document"),
    [
        (
            "state-model.schema.json",
            base(
                "StateModel",
                {
                    "model_type": "finite_state_machine",
                    "initial_states": ["ready"],
                    "states": [
                        {"id": "ready", "kind": "atomic"},
                        {"id": "done", "kind": "final"},
                    ],
                    "transitions": [
                        {
                            "id": "finish",
                            "from": "ready",
                            "to": "done",
                            "trigger": {"type": "event", "ref": "complete"},
                        }
                    ],
                },
            ),
        ),
        (
            "rule.schema.json",
            base(
                "Rule",
                {
                    "rule_type": "production",
                    "condition": {"field": "approved", "equals": True},
                    "conclusion": {"decision": "continue"},
                },
            ),
        ),
        (
            "heuristic.schema.json",
            base(
                "Heuristic",
                {
                    "heuristic_type": "ranking",
                    "purpose": "Prefer lower-cost options.",
                    "method": {"description": "Rank candidates by estimated cost."},
                    "applicability": {"conditions": ["candidate_set_available"]},
                },
            ),
        ),
        (
            "policy.schema.json",
            base(
                "Policy",
                {
                    "policy_type": "prohibition",
                    "statement": "Do not execute without authorization.",
                    "scope": {"applies_to": ["external_side_effects"]},
                    "effect": "deny",
                },
            ),
        ),
        (
            "data-contract.schema.json",
            base(
                "DataContract",
                {
                    "contract_type": "input",
                    "schema_ref": "schema://example/input-v1",
                    "direction": "inbound",
                },
            ),
        ),
        (
            "processing-operator.schema.json",
            base(
                "ProcessingOperator",
                {
                    "operator_type": "transform",
                    "inputs": [{"name": "source", "schema_ref": "schema://source"}],
                    "outputs": [{"name": "result", "schema_ref": "schema://result"}],
                    "execution": {"mode": "sync", "effect_profile": "pure"},
                },
            ),
        ),
    ],
)
def test_specialized_element_examples_validate(filename, document, registry):
    schema = load_json(ELEMENTS / filename)
    validator = Draft202012Validator(schema, registry=registry)
    validator.validate(document)


def test_component_manifest_example_validates():
    schema = load_json(ELEMENTS / "component-manifest.schema.json")
    document = {
        "apiVersion": "framework-components/v1alpha1",
        "kind": "ComponentManifest",
        "metadata": {
            **metadata(),
            "component_kind": "state_model",
            "digest": "a" * 64,
        },
        "spec": {
            "artifact_ref": "artifacts/state/example.json",
            "interface": {"inputs": [], "outputs": []},
            "dependencies": [
                {
                    "id": "shared.contract",
                    "kind": "data_contract",
                    "version_range": ">=1.0.0 <2.0.0",
                }
            ],
        },
    }
    Draft202012Validator(schema).validate(document)


def test_rule_and_heuristic_are_distinct_kinds():
    rule_schema = load_json(ELEMENTS / "rule.schema.json")
    heuristic_schema = load_json(ELEMENTS / "heuristic.schema.json")
    assert rule_schema["allOf"][1]["properties"]["kind"]["const"] == "Rule"
    assert heuristic_schema["allOf"][1]["properties"]["kind"]["const"] == "Heuristic"

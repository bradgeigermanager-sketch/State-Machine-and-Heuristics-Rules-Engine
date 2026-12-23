import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas" / "elements"
ENVELOPE_PATH = ROOT / "ontology" / "element-envelope.schema.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def document(kind, spec):
    return {
        "apiVersion": "framework-elements/v1alpha1",
        "kind": kind,
        "metadata": {
            "id": "fixture." + kind.lower(),
            "name": kind + " fixture",
            "version": "1.0.0",
            "status": "draft",
            "provenance": {"source_refs": ["test://advanced-elements"]},
        },
        "spec": spec,
    }


@pytest.fixture(scope="module")
def registry():
    envelope = load(ENVELOPE_PATH)
    return Registry().with_resource(envelope["$id"], Resource.from_contents(envelope))


@pytest.mark.parametrize("path", sorted(SCHEMAS.glob("*.schema.json")))
def test_all_element_schemas_are_valid_draft_2020_12(path):
    Draft202012Validator.check_schema(load(path))


@pytest.mark.parametrize(("filename", "kind", "spec"), [
    ("rule-set.schema.json", "RuleSet", {
        "evaluation_strategy": "priority_agenda",
        "rule_refs": ["rules.approval", "rules.fallback"],
        "conflict_resolution": "reject_ambiguous",
        "execution_mode": "first_match",
        "termination": {"max_firings": 100, "repeat_firing": "prevent_same_rule_same_facts"},
    }),
    ("rule-evaluation-profile.schema.json", "RuleEvaluationProfile", {
        "input_contract_ref": "contracts.input",
        "output_contract_ref": "contracts.output",
        "matching": "unification",
        "agenda": "priority",
        "determinism": "deterministic",
        "error_behavior": "fail_closed",
    }),
    ("statechart-profile.schema.json", "StatechartProfile", {
        "state_model_ref": "models.order",
        "hierarchy": {"enabled": True, "parent_child_semantics": "parallel_regions", "max_depth": 8},
        "transition_semantics": "explicit_per_transition",
        "event_propagation": "bubble",
    }),
    ("petri-net.schema.json", "PetriNet", {
        "net_type": "place_transition",
        "places": [{"id": "available", "initial_tokens": 1}, {"id": "complete", "initial_tokens": 0}],
        "transitions": [{"id": "process"}],
        "arcs": [
            {"id": "consume", "from": "available", "to": "process", "kind": "input", "weight": 1},
            {"id": "produce", "from": "process", "to": "complete", "kind": "output", "weight": 1},
        ],
        "firing_policy": "interleaving",
    }),
    ("event-contract.schema.json", "EventContract", {
        "event_type": "order.completed",
        "event_version": "1.0.0",
        "payload_schema_ref": "schemas/order-completed",
        "producer_ref": "services.order",
        "identity": {"id_field": "event_id", "uniqueness_scope": "global"},
        "delivery": "at_least_once",
        "idempotency": "required",
    }),
])
def test_advanced_element_fixtures_validate(filename, kind, spec, registry):
    schema = load(SCHEMAS / filename)
    Draft202012Validator(schema, registry=registry).validate(document(kind, spec))


def test_rule_set_rejects_unbounded_evaluation():
    schema = load(SCHEMAS / "rule-set.schema.json")
    fixture = document("RuleSet", {
        "evaluation_strategy": "forward_chaining",
        "rule_refs": ["rules.one"],
        "conflict_resolution": "priority",
        "execution_mode": "all_matches",
        "termination": {},
    })
    errors = list(Draft202012Validator(schema, registry=registry_for_schema()).iter_errors(fixture))
    assert any(error.json_path.endswith("termination") for error in errors)


def registry_for_schema():
    envelope = load(ENVELOPE_PATH)
    return Registry().with_resource(envelope["$id"], Resource.from_contents(envelope))

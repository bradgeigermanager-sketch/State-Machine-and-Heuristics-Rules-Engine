import json
from pathlib import Path

from workflow_generator.generator import build_definition
from workflow_generator.requirements import normalize_requirements
from workflow_generator.simulator import enumerate_paths
from workflow_generator.tracker import tracker_projection
from workflow_generator.validator import validate_definition


def make_definition():
    register = normalize_requirements(
        "The process shall retain source provenance.\nThe process shall require human review.",
        source_ref="test.md",
        generation_id="GEN-TEST",
    )
    return build_definition(register, name="Test Process")


def test_normalization_preserves_source_and_marks_requirements_proposed():
    register = normalize_requirements("# Purpose\n- Keep source lineage.\n\nSecond requirement.")
    assert register["source"]["preserved_text"].startswith("# Purpose")
    assert len(register["requirements"]) == 2
    assert register["requirements"][0]["status"] == "proposed"
    assert register["requirements"][0]["source_refs"] == ["inline#L2"]


def test_generator_creates_inactive_draft_with_traceability():
    definition = make_definition()
    assert definition["metadata"]["status"] == "draft"
    assert definition["spec"]["activation"]["enabled"] is False
    assert len(definition["spec"]["requirements"]) == 2
    assert validate_definition(definition)["overall"] == "PASS"
    edges = definition["spec"]["graph"]["edges"]
    assert any(e["from"] == "node.capture" and e["to"] == "node.validate" for e in edges)
    assert any(e["from"] == "node.validate" and e["to"] == "node.review" for e in edges)


def test_validator_detects_dangling_edge_and_unknown_requirement():
    definition = make_definition()
    definition["spec"]["graph"]["edges"].append(
        {"id": "bad", "type": "control", "from": "node.start", "to": "missing"}
    )
    definition["spec"]["graph"]["nodes"][1]["requirement_refs"].append("REQ-DOES-NOT-EXIST")
    result = validate_definition(definition)
    assert result["overall"] == "FAIL"
    codes = {f["check_id"] for f in result["findings"]}
    assert "graph.edge-endpoints" in codes
    assert "traceability.requirement-ref" in codes


def test_validator_rejects_activation_flag():
    definition = make_definition()
    definition["spec"]["activation"]["enabled"] = True
    assert validate_definition(definition)["overall"] == "FAIL"


def test_simulator_enumerates_terminal_path_without_executing():
    definition = make_definition()
    result = enumerate_paths(definition)
    assert result["mode"] == "topology-only"
    assert result["paths"][0]["outcome"] == "terminal-reached"
    assert result["warning"]


def test_tracker_is_projection_not_runtime_state():
    projection = tracker_projection(make_definition())
    assert projection["projection_only"] is True
    assert projection["tasks"]
    assert "status" not in projection["tasks"][0]


def test_generated_definition_conforms_to_published_json_schema():
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        return
    schema_path = Path(__file__).resolve().parents[1] / "schemas" / "workflow-definition.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    errors = list(Draft202012Validator(schema).iter_errors(make_definition()))
    assert not errors, [error.message for error in errors]


def test_structured_process_model_preserves_parallel_steps_and_operator_contracts():
    register = normalize_requirements("Retain provenance.", source_ref="spec.md")
    register["process"] = {
        "name": "Parallel Review",
        "purpose": "Review two independent evidence sets.",
        "steps": [
            {"id": "review-a", "name": "Review evidence A", "type": "HUMAN_REVIEW", "role": "Reviewer A"},
            {"id": "review-b", "name": "Review evidence B", "type": "HUMAN_REVIEW", "role": "Reviewer B"},
        ],
        "processing": {
            "mode": "batch",
            "operators": [{
                "id": "op-validate", "type": "VALIDATE", "version": "1.0.0",
                "inputs": [{"id": "input", "contract_ref": "contract.input"}],
                "outputs": [{"id": "output", "contract_ref": "contract.output"}],
                "execution": {"deterministic": True, "side_effects": "none", "idempotent": True},
            }],
            "delivery_semantics": "at_least_once",
            "lineage_required": True,
        },
    }
    definition = build_definition(register)
    graph = definition["spec"]["graph"]
    assert {e["to"] for e in graph["edges"] if e["from"] == "node.start"} == {"node.review-a", "node.review-b"}
    assert {e["from"] for e in graph["edges"] if e["to"] == "node.end"} == {"node.review-a", "node.review-b"}
    assert definition["spec"]["processing"]["operators"][0]["id"] == "op-validate"
    assert validate_definition(definition)["overall"] == "PASS"


def test_structured_decision_requires_explicit_conditional_routes():
    register = normalize_requirements("Route according to validation.")
    register["process"] = {
        "name": "Conditional Route",
        "steps": [{"id": "decision", "name": "Choose route", "type": "DECISION"}],
        "edges": [
            {"id": "start-decision", "from": "$start", "to": "decision"},
            {"id": "decision-pass", "type": "conditional", "from": "decision", "to": "$end", "condition": "passed"},
            {"id": "decision-fail", "type": "conditional", "from": "decision", "to": "$end", "condition": "failed"},
        ],
    }
    definition = build_definition(register)
    assert validate_definition(definition)["overall"] == "PASS"


def test_published_structured_process_example_generates_valid_definition():
    example_path = Path(__file__).resolve().parents[1] / "examples" / "structured-process-register.json"
    register = json.loads(example_path.read_text(encoding="utf-8"))
    definition = build_definition(register)
    assert definition["metadata"]["name"] == "Evidence Intake and Review"
    assert validate_definition(definition)["overall"] == "PASS"

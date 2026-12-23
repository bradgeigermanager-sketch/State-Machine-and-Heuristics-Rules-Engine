import pytest
from workflow_generator.procedure_engine import ProcedureError, add_evidence, complete_step, create_run, finish_run, record_check, start_step, validate_procedure, verify_run_history

def sample():
    return {"apiVersion":"framework-procedures/v1alpha1","kind":"ProcedureDefinition",
            "metadata":{"id":"procedure.release","name":"Release","version":"1.0.0","status":"approved"},
            "spec":{"purpose":"Validate and release an artifact.","steps":[
                {"id":"validate","title":"Validate","order":1,"required":True,"required_checks":["schema","semantic"],"required_evidence":["report"],"gate":"all_required_checks_pass"},
                {"id":"approve","title":"Approve","order":2,"required":True,"depends_on":["validate"],"required_checks":["authority"],"required_evidence":["approval"],"gate":"all_required_checks_pass"},
                {"id":"notify","title":"Notify","order":3,"required":False}]}}
def test_definition_rejects_dangling_dependency():
    definition=sample(); definition["spec"]["steps"][1]["depends_on"]=["missing"]
    assert "procedure.dangling_dependency" in {x["code"] for x in validate_procedure(definition)}
def test_order_and_gate_enforcement():
    definition=sample(); run=create_run(definition,initiated_by="reviewer")
    with pytest.raises(ProcedureError,match="Dependency validate is not complete"): start_step(definition,run,"approve")
    start_step(definition,run,"validate")
    with pytest.raises(ProcedureError,match="Gate blocked"): complete_step(definition,run,"validate")
    record_check(definition,run,"validate","schema","PASS"); record_check(definition,run,"validate","semantic","UNKNOWN"); add_evidence(definition,run,"validate","report")
    with pytest.raises(ProcedureError,match="Gate blocked"): complete_step(definition,run,"validate")
def test_happy_path_and_event_sequence():
    definition=sample(); run=create_run(definition,initiated_by="reviewer")
    start_step(definition,run,"validate"); record_check(definition,run,"validate","schema","PASS"); record_check(definition,run,"validate","semantic","PASS"); add_evidence(definition,run,"validate","report"); complete_step(definition,run,"validate")
    start_step(definition,run,"approve"); record_check(definition,run,"approve","authority","PASS"); add_evidence(definition,run,"approve","approval"); complete_step(definition,run,"approve"); finish_run(definition,run)
    assert run["status"]=="COMPLETED" and verify_run_history(run)==[]
    assert [e["sequence"] for e in run["events"]]==list(range(1,len(run["events"])+1))
def test_not_applicable_is_not_pass():
    definition=sample(); run=create_run(definition,initiated_by="reviewer"); start_step(definition,run,"validate")
    record_check(definition,run,"validate","schema","PASS"); record_check(definition,run,"validate","semantic","NOT_APPLICABLE"); add_evidence(definition,run,"validate","report")
    with pytest.raises(ProcedureError,match="Gate blocked"): complete_step(definition,run,"validate")
def test_finished_run_rejects_more_steps():
    definition=sample(); run=create_run(definition,initiated_by="reviewer"); start_step(definition,run,"validate")
    record_check(definition,run,"validate","schema","PASS"); record_check(definition,run,"validate","semantic","PASS"); add_evidence(definition,run,"validate","report"); complete_step(definition,run,"validate")
    start_step(definition,run,"approve"); record_check(definition,run,"approve","authority","PASS"); add_evidence(definition,run,"approve","approval"); complete_step(definition,run,"approve"); finish_run(definition,run)
    with pytest.raises(ProcedureError,match="not in progress"): start_step(definition,run,"notify")


def test_only_one_step_can_be_active_at_a_time():
    definition=sample(); run=create_run(definition,initiated_by="reviewer")
    start_step(definition,run,"validate")
    with pytest.raises(ProcedureError,match="already in progress"):
        start_step(definition,run,"notify")


def test_procedure_definition_schema_is_valid_and_accepts_fixture():
    import json
    from pathlib import Path
    from jsonschema import Draft202012Validator
    root=Path(__file__).resolve().parents[1]
    schema=json.loads((root/"schemas"/"procedure-definition.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(sample())

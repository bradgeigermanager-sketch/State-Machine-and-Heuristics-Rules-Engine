import json
from pathlib import Path

import pytest

from usms import Event, GuardResult, InMemoryJournal, MachineEngine
from usms.errors import DefinitionError


ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "examples"


def simple_machine(mode="priority", unknown="block"):
    return {
        "machine_id": "test.machine", "machine_version": "1.0.0",
        "initial_state_ids": ["start"],
        "states": [{"state_id": "start", "state_type": "atomic"},
                   {"state_id": "done", "state_type": "final"},
                   {"state_id": "other", "state_type": "final"}],
        "execution_policy": {"selection_mode": mode, "unknown_guard_policy": unknown,
                             "event_ordering": "instance_fifo"},
        "guard_ids": ["go"], "action_ids": [],
        "transitions": [
            {"transition_id": "finish", "source_state_ids": ["start"],
             "target_state_ids": ["done"], "trigger": {"kind": "event", "event_type": "go"},
             "guard_id": "go", "action_ids": [], "priority": 10},
            {"transition_id": "alternate", "source_state_ids": ["start"],
             "target_state_ids": ["other"], "trigger": {"kind": "event", "event_type": "go"},
             "action_ids": [], "priority": 1}
        ]
    }


def test_priority_selects_highest():
    engine = MachineEngine(simple_machine(), guards={"go": lambda c, e: True})
    result = engine.dispatch(Event("e1", "go"))
    assert result.outcome == "committed"
    assert engine.configuration == {"done"}


def test_unknown_is_not_true():
    engine = MachineEngine(simple_machine(unknown="block"),
                           guards={"go": lambda c, e: GuardResult.unknown("missing fact")})
    result = engine.dispatch(Event("e2", "go"))
    assert result.outcome == "committed"
    # The unguarded alternative is still eligible; the unknown guard is not.
    assert engine.configuration == {"other"}


def test_deterministic_conflict():
    machine = simple_machine(mode="deterministic")
    machine["transitions"][1]["guard_id"] = "go"
    engine = MachineEngine(machine, guards={"go": lambda c, e: True})
    result = engine.dispatch(Event("e3", "go"))
    assert result.outcome == "rejected"
    assert result.failure_category == "conflict"


def test_branching_preserves_alternatives_without_actions():
    machine = simple_machine(mode="branching", unknown="branch")
    engine = MachineEngine(machine, guards={"go": lambda c, e: GuardResult.unknown()})
    result = engine.dispatch(Event("e4", "go"))
    assert result.outcome == "branched"
    assert len(result.branches) == 3
    assert {branch["assumption"] for branch in result.branches} == {
        "guard_true", "guard_unknown_assumed_true", "all_unknown_guards_false"
    }
    assert engine.configuration == {"start"}


def test_duplicate_event_is_ignored():
    engine = MachineEngine(simple_machine(), guards={"go": lambda c, e: True})
    first = engine.dispatch(Event("e5", "go"))
    duplicate = engine.dispatch(Event("e5", "go"))
    assert first.outcome == "committed"
    assert duplicate.outcome == "duplicate"


def test_context_action_is_staged_and_committed():
    machine = simple_machine()
    machine["action_ids"] = ["set_flag"]
    machine["transitions"][0]["action_ids"] = ["set_flag"]
    machine["actions"] = [{"action_id": "set_flag", "handler_id": "set_flag.handler", "handler_version": "1.0.0", "category": "internal", "effect_class": "context_write", "failure_policy": "abort"}]
    engine = MachineEngine(machine, guards={"go": lambda c, e: True},
                           actions={"set_flag": lambda c, e: {"approved": True}})
    result = engine.dispatch(Event("e6", "go"))
    assert result.outcome == "committed"
    assert engine.context["approved"] is True
    assert engine.context_version == 1


def test_rejects_unimplemented_hierarchy_explicitly():
    machine = simple_machine()
    machine["states"][0]["parent_state_id"] = "parent"
    with pytest.raises(DefinitionError):
        MachineEngine(machine, guards={"go": lambda c, e: True})


def test_journal_is_append_only():
    journal = InMemoryJournal()
    engine = MachineEngine(simple_machine(), guards={"go": lambda c, e: True}, journal=journal)
    engine.dispatch(Event("e7", "go"))
    assert len(journal.records()) == 1


def test_action_failure_does_not_commit_state_or_context():
    machine = simple_machine()
    machine["action_ids"] = ["explode"]
    machine["transitions"][0]["action_ids"] = ["explode"]
    machine["actions"] = [{
        "action_id": "explode", "handler_id": "explode.handler",
        "handler_version": "1.0.0", "category": "internal",
        "effect_class": "context_write", "failure_policy": "abort"
    }]
    def explode(context, event):
        raise RuntimeError("simulated failure")
    engine = MachineEngine(machine, guards={"go": lambda c, e: True},
                           actions={"explode": explode}, initial_context={"keep": 1})
    result = engine.dispatch(Event("e8", "go"))
    assert result.outcome == "failed"
    assert result.failure_category == "action"
    assert engine.configuration == {"start"}
    assert engine.context == {"keep": 1}


def test_decision_profile_example_runs_through_review():
    definition = json.loads((EXAMPLES / "decision-review.machine.json").read_text())
    guards = {
        "evidence_sufficient": lambda c, e: True,
        "evidence_insufficient": lambda c, e: False,
        "authorized_reviewer": lambda c, e: True,
    }
    engine = MachineEngine(definition, guards=guards)
    assert engine.dispatch(Event("d1", "review_requested")).outcome == "committed"
    assert engine.configuration == {"evidence_review"}
    assert engine.dispatch(Event("d2", "evidence_review_completed")).outcome == "committed"
    assert engine.configuration == {"analysis"}


def test_linguistic_profile_preserves_unresolved_branch():
    definition = json.loads((EXAMPLES / "linguistic-ambiguity.machine.json").read_text())
    guards = {
        "resolution_evidence_sufficient": lambda c, e: GuardResult.unknown("context insufficient"),
        "ambiguity_unresolved": lambda c, e: GuardResult.unknown("not yet established"),
        "translation_ir_valid": lambda c, e: True,
    }
    engine = MachineEngine(definition, guards=guards)
    assert engine.dispatch(Event("l1", "input_accepted")).outcome == "branched"
    assert engine.configuration == {"input_received"}
    # The linguistic profile's branching mode emits hypotheses, not a silent winner.
    assert len(engine.journal.records()[-1]["branches"]) == 1


def test_branching_mode_retains_multiple_true_successors():
    machine = simple_machine(mode="branching", unknown="block")
    machine["transitions"][1]["guard_id"] = "go"
    engine = MachineEngine(machine, guards={"go": lambda c, e: True})
    result = engine.dispatch(Event("e9", "go"))
    assert result.outcome == "branched"
    assert {tuple(branch["target_configuration"]) for branch in result.branches} == {
        ("done",), ("other",)
    }
    assert engine.configuration == {"start"}


def test_branch_limit_rejects_without_silent_pruning():
    machine = simple_machine(mode="branching", unknown="branch")
    machine["execution_policy"]["max_branches"] = 2
    engine = MachineEngine(machine, guards={"go": lambda c, e: GuardResult.unknown()})
    result = engine.dispatch(Event("e10", "go"))
    assert result.outcome == "rejected"
    assert result.failure_category == "conflict"
    assert result.branches == []
    assert engine.configuration == {"start"}


def test_branch_proposals_do_not_execute_actions():
    machine = simple_machine(mode="branching", unknown="block")
    machine["action_ids"] = ["must_not_run"]
    machine["transitions"][0]["action_ids"] = ["must_not_run"]
    machine["actions"] = [{
        "action_id": "must_not_run", "handler_id": "test.handler",
        "handler_version": "1.0.0", "category": "internal",
        "effect_class": "context_write", "failure_policy": "abort"
    }]
    def forbidden_action(context, event):
        raise AssertionError("branch proposal executed an action")
    engine = MachineEngine(machine, guards={"go": lambda c, e: True},
                           actions={"must_not_run": forbidden_action})
    result = engine.dispatch(Event("e11", "go"))
    assert result.outcome == "branched"
    assert result.action_results == []
    assert result.branches[0]["actions_deferred"] is True
    assert engine.configuration == {"start"}


def test_branching_with_no_eligible_transition_is_rejected():
    machine = simple_machine(mode="branching")
    machine["transitions"][1]["guard_id"] = "go"
    engine = MachineEngine(machine, guards={"go": lambda c, e: False})
    result = engine.dispatch(Event("e12", "go"))
    assert result.outcome == "rejected"
    assert result.branches == []


def test_guard_result_rejects_non_boolean_values():
    engine = MachineEngine(simple_machine(), guards={"go": lambda c, e: GuardResult(1)})
    result = engine.dispatch(Event("e13", "go"))
    assert result.outcome == "failed"
    assert result.failure_category == "guard"


def test_invariant_must_return_boolean():
    machine = simple_machine()
    machine["invariant_ids"] = ["strict_invariant"]
    with pytest.raises(DefinitionError):
        MachineEngine(machine, guards={"go": lambda c, e: True},
                      invariants={"strict_invariant": lambda states, context: 1})


def test_referenced_action_requires_effect_contract():
    machine = simple_machine()
    machine["action_ids"] = ["untyped_action"]
    machine["transitions"][0]["action_ids"] = ["untyped_action"]
    with pytest.raises(DefinitionError):
        MachineEngine(machine, guards={"go": lambda c, e: True},
                      actions={"untyped_action": lambda c, e: None})


def test_pure_action_cannot_write_context():
    machine = simple_machine()
    machine["action_ids"] = ["pure_action"]
    machine["transitions"][0]["action_ids"] = ["pure_action"]
    machine["actions"] = [{
        "action_id": "pure_action", "handler_id": "pure.handler",
        "handler_version": "1.0.0", "category": "internal",
        "effect_class": "pure", "failure_policy": "abort"
    }]
    engine = MachineEngine(machine, guards={"go": lambda c, e: True},
                           actions={"pure_action": lambda c, e: {"unauthorized_write": True}})
    result = engine.dispatch(Event("e14", "go"))
    assert result.outcome == "failed"
    assert result.failure_category == "action"
    assert engine.configuration == {"start"}
    assert "unauthorized_write" not in engine.context

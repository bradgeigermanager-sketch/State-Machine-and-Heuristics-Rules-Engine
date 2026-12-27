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



def compound_machine():
    return {
        "machine_id": "test.compound", "machine_version": "0.2.0",
        "initial_state_ids": ["root"],
        "states": [
            {"state_id": "root", "state_type": "compound", "initial_child_state_id": "work"},
            {"state_id": "work", "state_type": "compound", "parent_state_id": "root",
             "initial_child_state_id": "ready"},
            {"state_id": "ready", "state_type": "atomic", "parent_state_id": "work"},
            {"state_id": "done", "state_type": "atomic", "parent_state_id": "work"},
            {"state_id": "archived", "state_type": "final", "parent_state_id": "root"},
        ],
        "execution_policy": {"selection_mode": "deterministic", "unknown_guard_policy": "block",
                             "event_ordering": "instance_fifo"},
        "guard_ids": [], "action_ids": [],
        "transitions": [
            {"transition_id": "finish", "source_state_ids": ["ready"], "target_state_ids": ["done"],
             "trigger": {"kind": "event", "event_type": "finish"}, "action_ids": []},
            {"transition_id": "archive", "source_state_ids": ["ready"], "target_state_ids": ["archived"],
             "trigger": {"kind": "event", "event_type": "archive"}, "action_ids": []}
        ]
    }


def test_compound_initial_configuration_recurses_to_leaf():
    engine = MachineEngine(compound_machine())
    assert engine.configuration == {"root", "work", "ready"}


def test_compound_transition_preserves_ancestors_and_changes_leaf():
    engine = MachineEngine(compound_machine())
    result = engine.dispatch(Event("h1", "finish"))
    assert result.outcome == "committed"
    assert engine.configuration == {"root", "work", "done"}
    assert result.source_configuration == ["ready", "root", "work"]
    assert result.target_configuration == ["done", "root", "work"]


def test_nested_exit_and_entry_actions_have_deterministic_order():
    machine = compound_machine()
    machine["states"][1]["exit_actions"] = ["leave_work"]
    machine["states"][2]["exit_actions"] = ["leave_ready"]
    machine["states"][4]["entry_actions"] = ["enter_archived"]
    machine["action_ids"] = ["leave_ready", "leave_work", "enter_archived"]
    machine["actions"] = [
        {"action_id": aid, "handler_id": aid + ".handler", "handler_version": "1.0.0",
         "category": "internal", "effect_class": "context_write", "failure_policy": "abort"}
        for aid in machine["action_ids"]
    ]
    engine = MachineEngine(machine, actions={
        aid: (lambda label: lambda c, e: {"order": c.get("order", []) + [label]})(aid)
        for aid in machine["action_ids"]
    })
    result = engine.dispatch(Event("h2", "archive"))
    assert result.outcome == "committed"
    assert engine.configuration == {"root", "archived"}
    assert engine.context["order"] == ["leave_ready", "leave_work", "enter_archived"]
    assert [item["phase"] for item in result.action_results] == [
        "exit:ready", "exit:work", "entry:archived"
    ]


def test_failed_nested_exit_action_preserves_prior_configuration_and_context():
    machine = compound_machine()
    machine["action_ids"] = ["leave_ready"]
    machine["states"][2]["exit_actions"] = ["leave_ready"]
    machine["actions"] = [{
        "action_id": "leave_ready", "handler_id": "leave.handler", "handler_version": "1.0.0",
        "category": "internal", "effect_class": "context_write", "failure_policy": "abort"
    }]
    engine = MachineEngine(machine, actions={"leave_ready": lambda c, e: (_ for _ in ()).throw(RuntimeError("nope"))},
                           initial_context={"unchanged": True})
    result = engine.dispatch(Event("h3", "finish"))
    assert result.outcome == "failed"
    assert result.failure_category == "action"
    assert engine.configuration == {"root", "work", "ready"}
    assert engine.context == {"unchanged": True}


def parallel_machine():
    return {
        "machine_id": "test.parallel", "machine_version": "0.2.1",
        "initial_state_ids": ["root"],
        "states": [
            {"state_id": "root", "state_type": "compound", "initial_child_state_id": "parallel"},
            {"state_id": "parallel", "state_type": "parallel", "parent_state_id": "root",
             "regions": [
                 {"region_id": "region-a", "initial_state_id": "a1", "state_ids": ["a1", "a2"]},
                 {"region_id": "region-b", "initial_state_id": "b1", "state_ids": ["b1", "b2"]}
             ]},
            {"state_id": "a1", "state_type": "atomic", "parent_state_id": "parallel"},
            {"state_id": "a2", "state_type": "atomic", "parent_state_id": "parallel"},
            {"state_id": "b1", "state_type": "atomic", "parent_state_id": "parallel"},
            {"state_id": "b2", "state_type": "atomic", "parent_state_id": "parallel"}
        ],
        "execution_policy": {"selection_mode": "priority", "unknown_guard_policy": "block",
                             "event_ordering": "instance_fifo"},
        "guard_ids": [], "action_ids": [],
        "transitions": [
            {"transition_id": "advance-a", "source_state_ids": ["a1"], "target_state_ids": ["a2"],
             "trigger": {"kind": "event", "event_type": "advance_a"}, "action_ids": [], "priority": 1},
            {"transition_id": "advance-b", "source_state_ids": ["b1"], "target_state_ids": ["b2"],
             "trigger": {"kind": "event", "event_type": "advance_b"}, "action_ids": [], "priority": 1},
            {"transition_id": "tick-a", "source_state_ids": ["a1"], "target_state_ids": ["a2"],
             "trigger": {"kind": "event", "event_type": "tick"}, "action_ids": [], "priority": 2},
            {"transition_id": "tick-b", "source_state_ids": ["b1"], "target_state_ids": ["b2"],
             "trigger": {"kind": "event", "event_type": "tick"}, "action_ids": [], "priority": 1}
        ]
    }


def test_parallel_state_initializes_every_orthogonal_region():
    engine = MachineEngine(parallel_machine())
    assert engine.configuration == {"root", "parallel", "a1", "b1"}


def test_parallel_region_transition_preserves_other_regions():
    engine = MachineEngine(parallel_machine())
    result = engine.dispatch(Event("p1", "advance_a"))
    assert result.outcome == "committed"
    assert engine.configuration == {"root", "parallel", "a2", "b1"}


def test_parallel_transitions_in_different_regions_commit_as_one_macrostep():
    engine = MachineEngine(parallel_machine())
    result = engine.dispatch(Event("p2", "tick"))
    assert result.outcome == "committed"
    assert result.selected_transition_ids == ["tick-a", "tick-b"]
    assert result.microstep_count == 1
    assert engine.configuration == {"root", "parallel", "a2", "b2"}



def test_parallel_joint_transitions_reject_conflicting_context_writes_atomically():
    machine = parallel_machine()
    machine["action_ids"] = ["write-a", "write-b"]
    machine["actions"] = [
        {"action_id": "write-a", "handler_id": "write.a", "handler_version": "1.0.0",
         "category": "internal", "effect_class": "context_write", "failure_policy": "abort"},
        {"action_id": "write-b", "handler_id": "write.b", "handler_version": "1.0.0",
         "category": "internal", "effect_class": "context_write", "failure_policy": "abort"}
    ]
    machine["transitions"][2]["action_ids"] = ["write-a"]
    machine["transitions"][3]["action_ids"] = ["write-b"]
    engine = MachineEngine(
        machine,
        actions={"write-a": lambda c, e: {"shared": "a"},
                 "write-b": lambda c, e: {"shared": "b"}},
        initial_context={"stable": True}
    )
    result = engine.dispatch(Event("p2-conflict", "tick"))
    assert result.outcome == "rejected"
    assert result.failure_category == "conflict"
    assert "both write context key 'shared'" in result.detail
    assert engine.configuration == {"root", "parallel", "a1", "b1"}
    assert engine.context == {"stable": True}
    assert engine.context_version == 0



def test_unknown_guard_in_one_region_prevents_partial_joint_commit():
    machine = parallel_machine()
    machine["guard_ids"] = ["identity_ready"]
    machine["transitions"][3]["guard_id"] = "identity_ready"
    engine = MachineEngine(machine, guards={"identity_ready": lambda c, e: None})
    result = engine.dispatch(Event("p2-unknown", "tick"))
    assert result.outcome == "rejected"
    assert result.failure_category == "guard_unknown"
    assert "prevents a partial multi-region commit" in result.detail
    assert engine.configuration == {"root", "parallel", "a1", "b1"}
    assert engine.context_version == 0


def test_joint_invariants_are_evaluated_against_combined_configuration():
    machine = parallel_machine()
    machine["invariant_ids"] = ["both_regions_advanced"]
    engine = MachineEngine(
        machine,
        invariants={
            "both_regions_advanced": lambda config, context:
                ({"a1", "b1"}.issubset(config) or {"a2", "b2"}.issubset(config))
        }
    )
    result = engine.dispatch(Event("p2-invariant", "tick"))
    assert result.outcome == "committed"
    assert engine.configuration == {"root", "parallel", "a2", "b2"}
    assert any(
        item["invariant_id"] == "both_regions_advanced" and item["phase"] == "pre_commit"
        for item in result.invariant_results
    )


def test_parallel_transition_cannot_cross_region_boundary():
    machine = parallel_machine()
    machine["transitions"].append({
        "transition_id": "cross-region", "source_state_ids": ["a1"], "target_state_ids": ["b2"],
        "trigger": {"kind": "event", "event_type": "cross_region"}, "action_ids": [], "priority": 1
    })
    engine = MachineEngine(machine)
    result = engine.dispatch(Event("p3", "cross_region"))
    assert result.outcome == "failed"
    assert result.failure_category == "invariant"
    assert "same orthogonal region" in result.detail
    assert engine.configuration == {"root", "parallel", "a1", "b1"}


def test_runtime_rejects_cyclic_compound_hierarchy():
    machine = compound_machine()
    machine["states"][0]["parent_state_id"] = "work"
    with pytest.raises(DefinitionError):
        MachineEngine(machine)


def test_compound_workflow_example_executes_end_to_end():
    definition = json.loads((EXAMPLES / "compound-workflow.machine.json").read_text())
    engine = MachineEngine(definition)
    assert engine.configuration == {"workflow", "work", "queued"}
    result = engine.dispatch(Event("h4", "work_completed"))
    assert result.outcome == "committed"
    assert engine.configuration == {"workflow", "completed"}


def test_parallel_regions_example_executes_region_local_transition():
    definition = json.loads((EXAMPLES / "parallel-regions.machine.json").read_text())
    engine = MachineEngine(definition)
    assert engine.configuration == {
        "workflow", "parallel", "document-received", "identity-pending"
    }
    result = engine.dispatch(Event("p4", "document_verified"))
    assert result.outcome == "committed"
    assert engine.configuration == {
        "workflow", "parallel", "document-verified", "identity-pending"
    }


def test_parallel_example_commits_two_disjoint_region_transitions_atomically():
    definition = json.loads((EXAMPLES / "parallel-regions.machine.json").read_text())
    engine = MachineEngine(definition)
    result = engine.dispatch(Event("p5", "both_verified"))
    assert result.outcome == "committed"
    assert result.microstep_count == 1
    assert len(result.selected_transition_ids) == 2
    assert engine.configuration == {
        "workflow", "parallel", "document-verified", "identity-verified"
    }


def completion_machine(max_microsteps=10, selection_mode="deterministic", unknown_policy="block"):
    return {
        "machine_id": "test.completion", "machine_version": "0.2.2",
        "initial_state_ids": ["start"],
        "states": [
            {"state_id": "start", "state_type": "atomic"},
            {"state_id": "processing", "state_type": "atomic"},
            {"state_id": "done", "state_type": "final"}
        ],
        "execution_policy": {
            "processing_mode": "run_to_completion", "selection_mode": selection_mode,
            "unknown_guard_policy": unknown_policy, "event_ordering": "instance_fifo",
            "max_microsteps": max_microsteps
        },
        "guard_ids": [], "action_ids": [],
        "transitions": [
            {"transition_id": "begin", "source_state_ids": ["start"], "target_state_ids": ["processing"],
             "trigger": {"kind": "event", "event_type": "begin"}, "action_ids": [], "priority": 1},
            {"transition_id": "complete", "source_state_ids": ["processing"], "target_state_ids": ["done"],
             "trigger": {"kind": "eventless"}, "action_ids": [], "priority": 1}
        ]
    }


def test_event_dispatch_runs_eventless_completion_to_stability():
    engine = MachineEngine(completion_machine())
    result = engine.dispatch(Event("c1", "begin"))
    assert result.outcome == "committed"
    assert result.selected_transition_ids == ["begin", "complete"]
    assert result.completion_transition_ids == ["complete"]
    assert result.microstep_count == 2
    assert engine.configuration == {"done"}
    assert engine.context_version == 1


def test_eventless_completion_can_run_without_an_event_transition():
    machine = completion_machine()
    machine["initial_state_ids"] = ["processing"]
    engine = MachineEngine(machine)
    result = engine.dispatch(Event("c2", "unrelated"))
    assert result.outcome == "committed"
    assert result.selected_transition_ids == ["complete"]
    assert result.microstep_count == 1
    assert engine.configuration == {"done"}


def test_completion_cycle_hits_microstep_limit_and_rolls_back_macrostep():
    machine = completion_machine(max_microsteps=2)
    machine["states"].append({"state_id": "middle", "state_type": "atomic"})
    machine["transitions"] = [
        {"transition_id": "to-middle", "source_state_ids": ["start"], "target_state_ids": ["middle"],
         "trigger": {"kind": "eventless"}, "action_ids": [], "priority": 1},
        {"transition_id": "to-start", "source_state_ids": ["middle"], "target_state_ids": ["start"],
         "trigger": {"kind": "eventless"}, "action_ids": [], "priority": 1}
    ]
    engine = MachineEngine(machine, initial_context={"stable": True})
    result = engine.dispatch(Event("c3", "unrelated"))
    assert result.outcome == "failed"
    assert result.failure_category == "microstep_limit"
    assert result.microstep_count == 2
    assert engine.configuration == {"start"}
    assert engine.context == {"stable": True}
    assert engine.context_version == 0


def test_unknown_completion_guard_rolls_back_entire_macrostep():
    machine = completion_machine(unknown_policy="defer")
    machine["guard_ids"] = ["completion_ready"]
    machine["transitions"][1]["guard_id"] = "completion_ready"
    engine = MachineEngine(machine, guards={"completion_ready": lambda c, e: None})
    result = engine.dispatch(Event("c4", "begin"))
    assert result.outcome == "deferred"
    assert result.failure_category == "guard_unknown"
    assert engine.configuration == {"start"}
    assert engine.context_version == 0


def test_eventless_transitions_are_rejected_in_branching_mode():
    machine = completion_machine(selection_mode="branching")
    with pytest.raises(DefinitionError, match="eventless completion"):
        MachineEngine(machine)


def test_eventless_action_failure_rolls_back_event_and_completion_steps():
    machine = completion_machine()
    machine["action_ids"] = ["fail_completion"]
    machine["transitions"][1]["action_ids"] = ["fail_completion"]
    machine["actions"] = [{
        "action_id": "fail_completion", "handler_id": "fail.handler", "handler_version": "1.0.0",
        "category": "internal", "effect_class": "context_write", "failure_policy": "abort"
    }]
    engine = MachineEngine(machine, actions={
        "fail_completion": lambda c, e: (_ for _ in ()).throw(RuntimeError("completion failed"))
    }, initial_context={"unchanged": 1})
    result = engine.dispatch(Event("c5", "begin"))
    assert result.outcome == "failed"
    assert result.failure_category == "action"
    assert engine.configuration == {"start"}
    assert engine.context == {"unchanged": 1}
    assert engine.context_version == 0


def test_parallel_completion_transitions_in_separate_regions_commit_together():
    machine = parallel_machine()
    machine["transitions"].extend([
        {"transition_id": "complete-a", "source_state_ids": ["a1"], "target_state_ids": ["a2"],
         "trigger": {"kind": "eventless"}, "action_ids": [], "priority": 1},
        {"transition_id": "complete-b", "source_state_ids": ["b1"], "target_state_ids": ["b2"],
         "trigger": {"kind": "eventless"}, "action_ids": [], "priority": 1}
    ])
    engine = MachineEngine(machine)
    result = engine.dispatch(Event("c6", "unrelated"))
    assert result.outcome == "committed"
    assert result.completion_transition_ids == ["complete-a", "complete-b"]
    assert result.microstep_count == 1
    assert engine.configuration == {"root", "parallel", "a2", "b2"}


def test_completion_workflow_example_executes_end_to_end():
    definition = json.loads((EXAMPLES / "completion-workflow.machine.json").read_text())
    engine = MachineEngine(definition)
    result = engine.dispatch(Event("c7", "begin"))
    assert result.outcome == "committed"
    assert result.selected_transition_ids == ["begin-processing", "complete-processing"]
    assert engine.configuration == {"done"}


def _attested_authorizer(definition, profile_id, definition_sha256):
    return {
        "decision": "ALLOW",
        "profile_id": profile_id,
        "machine_id": definition["machine_id"],
        "machine_version": definition["machine_version"],
        "machine_definition_sha256": definition_sha256,
        "audience": definition["verification_audience"],
        "attestation_signature": "test-signature",
    }


def _trusted_test_attestation_verifier(attestation, audience):
    return attestation.get("attestation_signature") == "test-signature" and attestation.get("audience") == audience


def _protected_machine():
    machine = simple_machine()
    machine["verification_profile_id"] = "invariant-protected-commit"
    machine["verification_audience"] = "usms-runtime:test"
    return machine


def test_protected_machine_requires_authorizer_and_attestation_verifier():
    machine = _protected_machine()
    with pytest.raises(DefinitionError, match="no verification_authorizer"):
        MachineEngine(machine)
    with pytest.raises(DefinitionError, match="attestation_verifier"):
        MachineEngine(machine, verification_authorizer=_attested_authorizer)


def test_protected_dispatch_requires_matching_verified_machine_attestation():
    machine = _protected_machine()
    engine = MachineEngine(
        machine, guards={"go": lambda c, e: True},
        verification_authorizer=_attested_authorizer,
        verification_attestation_verifier=_trusted_test_attestation_verifier,
    )
    result = engine.dispatch(Event("vg-1", "go"))
    assert result.outcome == "committed"
    assert engine.configuration == {"done"}


def test_protected_dispatch_blocks_machine_digest_mismatch():
    machine = _protected_machine()

    def stale_authorizer(definition, profile_id, digest):
        attestation = _attested_authorizer(definition, profile_id, digest)
        attestation["machine_definition_sha256"] = "0" * 64
        return attestation

    engine = MachineEngine(
        machine, guards={"go": lambda c, e: True},
        verification_authorizer=stale_authorizer,
        verification_attestation_verifier=_trusted_test_attestation_verifier,
    )
    result = engine.dispatch(Event("vg-2", "go"))
    assert result.outcome == "rejected"
    assert result.failure_category == "verification_gate"
    assert engine.configuration == {"start"}
    assert engine.context_version == 0


def test_protected_dispatch_blocks_invalid_signature_before_mutation():
    machine = _protected_machine()
    engine = MachineEngine(
        machine, guards={"go": lambda c, e: True},
        verification_authorizer=_attested_authorizer,
        verification_attestation_verifier=lambda attestation, audience: False,
    )
    result = engine.dispatch(Event("vg-2-invalid-signature", "go"))
    assert result.outcome == "rejected"
    assert result.failure_category == "verification_gate"
    assert engine.configuration == {"start"}
    assert engine.context_version == 0


def test_protected_dispatch_blocks_authorizer_exception_and_can_retry():
    machine = _protected_machine()
    calls = {"count": 0}

    def intermittent_authorizer(definition, profile_id, digest):
        calls["count"] += 1
        if calls["count"] == 1:
            raise RuntimeError("attestation unavailable")
        return _attested_authorizer(definition, profile_id, digest)

    engine = MachineEngine(
        machine, guards={"go": lambda c, e: True},
        verification_authorizer=intermittent_authorizer,
        verification_attestation_verifier=_trusted_test_attestation_verifier,
    )
    event = Event("vg-3", "go")
    blocked = engine.dispatch(event)
    assert blocked.failure_category == "verification_gate"
    assert engine.configuration == {"start"}
    committed = engine.dispatch(event)
    assert committed.outcome == "committed"
    assert calls["count"] == 2


def test_protected_engine_integrates_with_real_hmac_attestation_verifier():
    import hashlib
    import hmac
    import json
    from datetime import datetime, timedelta, timezone
    from usms.verification import HmacAttestationVerifier

    key = b"runtime-integration-key-material-32-bytes"
    machine = _protected_machine()

    def signed_authorizer(definition, profile_id, digest):
        attestation = {
            "decision": "ALLOW",
            "profile_id": profile_id,
            "machine_id": definition["machine_id"],
            "machine_version": definition["machine_version"],
            "machine_definition_sha256": digest,
            "audience": definition["verification_audience"],
            "attestation_key_id": "authority-test-key",
            "issued_at": datetime.now(timezone.utc).isoformat(),
            "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=2)).isoformat(),
        }
        canonical = json.dumps(
            attestation, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode("utf-8")
        attestation["attestation_signature"] = hmac.new(key, canonical, hashlib.sha256).hexdigest()
        return attestation

    engine = MachineEngine(
        machine, guards={"go": lambda c, e: True},
        verification_authorizer=signed_authorizer,
        verification_attestation_verifier=HmacAttestationVerifier({"authority-test-key": key}),
    )
    result = engine.dispatch(Event("vg-real-hmac", "go"))
    assert result.outcome == "committed"
    assert engine.configuration == {"done"}

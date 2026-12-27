import json
from pathlib import Path

import pytest

from usms.formal_logic import (
    atoms, counterexample, entails, equivalent, evaluate,
    evaluate_three_valued, is_contradiction, is_satisfiable, is_tautology,
)
from usms import Event, MachineEngine


def test_excluded_middle_is_a_tautology():
    assert is_tautology(["or", "p", ["not", "p"]])


def test_contradiction_is_unsatisfiable():
    assert is_contradiction(["and", "p", ["not", "p"]])


def test_satisfiable_formula_and_counterexample():
    formula = ["and", "p", ["or", "q", "r"]]
    assert is_satisfiable(formula)
    assert counterexample([ "p" ], "q") == {"p": True, "q": False}


def test_modus_ponens_is_valid():
    assert entails(["p", ["implies", "p", "q"]], "q")


def test_invalid_inference_returns_counterexample():
    witness = counterexample([["or", "p", "q"]], "p")
    assert witness == {"p": False, "q": True}
    assert not entails([["or", "p", "q"]], "p")


def test_demorgan_equivalence():
    assert equivalent(
        ["not", ["and", "p", "q"]],
        ["or", ["not", "p"], ["not", "q"]],
    )


def test_atom_discovery_is_stable_and_sorted():
    assert atoms(["and", "z", ["not", "a"]]) == ("a", "z")


@pytest.mark.parametrize("formula", [
    ["unknown", "p"],
    ["not", "p", "q"],
    ["implies", "p"],
    ["and", "p"],
    ["not", ["xor", "p", "q", "r"]],
    [],
])
def test_invalid_formula_grammar_is_rejected(formula):
    with pytest.raises(ValueError):
        is_satisfiable(formula)


def test_missing_or_non_boolean_valuation_is_rejected():
    with pytest.raises(ValueError, match="Missing truth assignments"):
        evaluate("p", {})
    with pytest.raises(ValueError, match="must be bool"):
        evaluate("p", {"p": None})


def test_three_valued_logic_preserves_unknown():
    assert evaluate_three_valued(["and", True, "p"], {"p": None}) is None
    assert evaluate_three_valued(["and", False, "p"], {"p": None}) is False
    assert evaluate_three_valued(["or", True, "p"], {"p": None}) is True
    assert evaluate_three_valued(["or", False, "p"], {"p": None}) is None
    assert evaluate_three_valued(["implies", "p", False], {"p": None}) is None


def test_three_valued_iff_and_xor_do_not_guess_unknown():
    assert evaluate_three_valued(["iff", "p", True], {"p": None}) is None
    assert evaluate_three_valued(["xor", "p", False], {"p": None}) is None


def test_machine_invariant_uses_logic_and_blocks_contradictory_outcomes():
    definition = {
        "machine_id": "formal.logic.case",
        "machine_version": "1.0.0",
        "initial_state_ids": ["review"],
        "states": [
            {"state_id": "review", "state_type": "atomic"},
            {"state_id": "decided", "state_type": "final"},
        ],
        "execution_policy": {
            "selection_mode": "deterministic",
            "unknown_guard_policy": "block",
            "event_ordering": "instance_fifo",
        },
        "guard_ids": [],
        "action_ids": ["set_conflicting_outcomes"],
        "invariant_ids": ["mutually_exclusive_outcomes"],
        "actions": [{
            "action_id": "set_conflicting_outcomes",
            "handler_id": "test.conflicting_outcomes",
            "handler_version": "1.0.0",
            "category": "internal",
            "effect_class": "context_write",
            "failure_policy": "abort",
        }],
        "transitions": [{
            "transition_id": "decide",
            "source_state_ids": ["review"],
            "target_state_ids": ["decided"],
            "trigger": {"kind": "event", "event_type": "decide"},
            "action_ids": ["set_conflicting_outcomes"],
            "priority": 1,
        }],
    }
    engine = MachineEngine(
        definition,
        actions={"set_conflicting_outcomes": lambda context, event: {
            "approved": True, "rejected": True
        }},
        invariants={
            "mutually_exclusive_outcomes": lambda configuration, context:
                not evaluate(["and", "approved", "rejected"], context)
        },
        initial_context={"approved": False, "rejected": False},
    )

    result = engine.dispatch(Event("logic-1", "decide"))

    assert result.outcome == "failed"
    assert result.failure_category == "invariant"
    assert engine.configuration == {"review"}
    assert engine.context == {"approved": False, "rejected": False}


CONFORMANCE_VECTORS = (
    Path(__file__).resolve().parents[2]
    / "conformance"
    / "formal-logic-vectors.json"
)


@pytest.mark.parametrize(
    "vector",
    json.loads(CONFORMANCE_VECTORS.read_text())["vectors"],
    ids=lambda vector: vector["id"],
)
def test_portable_formal_logic_conformance_vectors(vector):
    kind = vector["kind"]
    expected = vector["expected"]
    if kind == "tautology":
        actual = is_tautology(vector["formula"])
    elif kind == "contradiction":
        actual = is_contradiction(vector["formula"])
    elif kind == "satisfiable":
        actual = is_satisfiable(vector["formula"])
    elif kind == "entails":
        actual = entails(vector["premises"], vector["conclusion"])
    elif kind == "equivalent":
        actual = equivalent(vector["left"], vector["right"])
    elif kind == "counterexample":
        actual = counterexample(vector["premises"], vector["conclusion"])
    elif kind == "three_valued":
        actual = evaluate_three_valued(vector["formula"], vector["valuation"])
        if actual is None:
            actual = "unknown"
    else:
        pytest.fail(f"Unsupported conformance vector kind: {kind}")
    assert actual == expected

def test_modus_tollens_is_valid():
    assert entails([["not","q"],["implies","p","q"]],["not","p"])

def test_affirming_the_consequent_is_invalid():
    assert counterexample(["q",["implies","p","q"]],"p")=={"p":False,"q":True}

def test_denying_the_antecedent_is_invalid():
    assert counterexample([["not","p"],["implies","p","q"]],["not","q"])=={"p":False,"q":True}

def test_associativity_and_commutativity():
    assert equivalent(["and","p",["and","q","r"]],["and","r",["and","p","q"]])
    assert equivalent(["or","p",["or","q","r"]],["or","r",["or","p","q"]])

def test_contradictory_premises_have_no_model():
    assert is_contradiction(["and","p",["not","p"]])

def test_irrelevant_premise_preserves_entailment():
    assert entails(["p",["implies","p","q"],"independent"],"q")

def test_three_valued_negation_preserves_unknown():
    assert evaluate_three_valued(["not","p"],{"p":None}) is None

def test_propositional_atom_limit_is_enforced():
    formula=["and", *[f"p{i}" for i in range(17)]]
    with pytest.raises(ValueError,match="atom limit exceeded"):
        is_satisfiable(formula)

import pytest
from usms.predicate_logic import evaluate_finite, find_witness

STRUCTURE = {
    "domains": {"people": ["ada", "ben"], "empty": []},
    "predicates": {
        "Authorized": [["ada"]],
        "Knows": [["ada", "ben"]],
        "HasBadge": [["ada"], ["ben"]],
    },
}

def pred(name, *args):
    return {"op":"pred","name":name,"args":list(args)}

def var(name):
    return {"var":name}

def quant(op, variable, domain, body):
    return {"op":op,"var":variable,"domain":domain,"body":body}

def test_universal_quantification_requires_every_member():
    assert evaluate_finite(quant("forall","p","people",pred("HasBadge",var("p"))),STRUCTURE)
    assert not evaluate_finite(quant("forall","p","people",pred("Authorized",var("p"))),STRUCTURE)

def test_existential_quantification_returns_witness():
    formula=quant("exists","p","people",pred("Authorized",var("p")))
    assert evaluate_finite(formula,STRUCTURE)
    assert find_witness(formula,STRUCTURE)=={"p":"ada"}
    assert find_witness(quant("exists","p","people",pred("Knows",var("p"),"ada")),STRUCTURE) is None
    assert not evaluate_finite(quant("exists","p","people",pred("Missing",var("p"))),{**STRUCTURE,"predicates":{**STRUCTURE["predicates"],"Missing":[]}})

def test_universal_quantification_over_empty_domain_is_true():
    assert evaluate_finite(quant("forall","p","empty",pred("Authorized",var("p"))),STRUCTURE)

def test_existential_quantification_over_empty_domain_is_false():
    assert not evaluate_finite(quant("exists","p","empty",pred("Authorized",var("p"))),STRUCTURE)

def test_quantifier_negation_equivalence():
    left={"op":"not","arg":quant("forall","p","people",pred("Authorized",var("p")))}
    right=quant("exists","p","people",{"op":"not","arg":pred("Authorized",var("p"))})
    assert evaluate_finite(left,STRUCTURE)==evaluate_finite(right,STRUCTURE)

def test_entity_identity_uses_identifiers_not_attributes():
    assert not evaluate_finite({"op":"eq","left":"person-a","right":"person-b"},STRUCTURE)
    # Shared descriptive attributes do not appear in identity semantics.

def test_directed_relationship_is_not_symmetric():
    assert evaluate_finite(pred("Knows","ada","ben"),STRUCTURE)
    assert not evaluate_finite(pred("Knows","ben","ada"),STRUCTURE)

def test_quantifier_respects_declared_domain_scope():
    with pytest.raises(ValueError,match="undeclared domain"):
        evaluate_finite(quant("forall","p","employees",pred("Authorized",var("p"))),STRUCTURE)

@pytest.mark.parametrize("formula",[
    {"op":"pred","name":"Unknown","args":["ada"]},
    {"op":"pred","name":"Authorized","args":[{"var":"missing"}]},
    {"op":"forall","var":"x","domain":"absent","body":True},
    {"op":"nand","args":[True,False]},
    {"op":"eq","left":{"var":"x"},"right":"ada"},
])
def test_unsafe_or_ill_formed_logic_is_rejected(formula):
    with pytest.raises(ValueError):
        evaluate_finite(formula,STRUCTURE)

def test_evaluation_budget_is_enforced():
    formula=quant("forall","p","people",pred("HasBadge",var("p")))
    with pytest.raises(ValueError,match="budget exceeded"):
        evaluate_finite(formula,STRUCTURE,max_evaluations=1)

def test_domain_members_must_be_unique():
    bad={"domains":{"people":["ada","ada"]},"predicates":{"Authorized":[]}}
    with pytest.raises(ValueError,match="Duplicate member"):
        evaluate_finite(True,bad)

def test_formula_depth_limit_is_enforced():
    formula=True
    for _ in range(270):
        formula={"op":"not","arg":formula}
    with pytest.raises(ValueError,match="depth limit"):
        evaluate_finite(formula,STRUCTURE,max_depth=256)

def test_predicate_arity_is_checked():
    bad={"domains":{"people":["ada"]},"predicates":{"Knows":[["ada","ben"]]}}
    with pytest.raises(ValueError,match="expects arity"):
        evaluate_finite(pred("Knows","ada"),bad)

def test_inconsistent_predicate_fact_arity_is_rejected():
    bad={"domains":{"people":["ada"]},"predicates":{"Knows":[["ada","ben"],["ada"]]}}
    with pytest.raises(ValueError,match="inconsistent fact arity"):
        evaluate_finite(True,bad)

def test_domain_member_limit_is_enforced():
    large={"domains":{"people":[str(i) for i in range(10001)]},"predicates":{}}
    with pytest.raises(ValueError,match="member limit"):
        evaluate_finite(True,large)

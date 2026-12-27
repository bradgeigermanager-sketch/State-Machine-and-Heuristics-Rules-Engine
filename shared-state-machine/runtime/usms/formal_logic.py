"""Safe finite propositional-logic evaluation for rule analysis.

Formulas use a small data-only grammar; Python expressions, eval, and arbitrary
callables are never accepted. This module exhaustively evaluates finite
propositional valuations and is not a general theorem prover.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from itertools import product
from typing import Any

Formula = Any
MAX_PROPOSITIONAL_ATOMS = 16
_BINARY = {"implies", "iff", "xor"}
_NARY = {"and", "or"}
_UNARY = {"not"}
_OPERATORS = _BINARY | _NARY | _UNARY


def _validate(formula: Formula) -> None:
    if isinstance(formula, bool):
        return
    if isinstance(formula, str):
        if not formula.strip():
            raise ValueError("Atom names must be non-empty strings")
        return
    if not isinstance(formula, (list, tuple)) or not formula:
        raise ValueError(f"Invalid formula node: {formula!r}")
    op = formula[0]
    if not isinstance(op, str) or op not in _OPERATORS:
        raise ValueError(f"Unsupported logical operator: {op!r}")
    args = formula[1:]
    if op in _UNARY and len(args) != 1:
        raise ValueError("'not' requires exactly one operand")
    if op in _BINARY and len(args) != 2:
        raise ValueError(f"'{op}' requires exactly two operands")
    if op in _NARY and len(args) < 2:
        raise ValueError(f"'{op}' requires at least two operands")
    for arg in args:
        _validate(arg)


def atoms(formula: Formula) -> tuple[str, ...]:
    """Return the sorted set of propositional atoms used by formula."""
    _validate(formula)
    found: set[str] = set()

    def visit(node: Formula) -> None:
        if isinstance(node, str):
            found.add(node)
        elif isinstance(node, (list, tuple)):
            for child in node[1:]:
                visit(child)

    visit(formula)
    return tuple(sorted(found))


def _check_valuation(formulas: Sequence[Formula], valuation: Mapping[str, Any], allow_unknown: bool) -> None:
    required = set()
    for formula in formulas:
        required.update(atoms(formula))
    missing = required - set(valuation)
    if missing:
        raise ValueError(f"Missing truth assignments for: {', '.join(sorted(missing))}")
    for name in required:
        value = valuation[name]
        if value is None and allow_unknown:
            continue
        if not isinstance(value, bool):
            raise ValueError(f"Truth assignment for {name!r} must be bool" + (" or None" if allow_unknown else ""))


def _evaluate(formula: Formula, valuation: Mapping[str, Any], three_valued: bool) -> bool | None:
    if isinstance(formula, bool):
        return formula
    if isinstance(formula, str):
        return valuation[formula]
    op, *args = formula
    values = [_evaluate(arg, valuation, three_valued) for arg in args]
    if op == "not":
        return None if values[0] is None else not values[0]
    if op == "and":
        if False in values:
            return False
        return None if None in values else True
    if op == "or":
        if True in values:
            return True
        return None if None in values else False
    if op == "implies":
        left, right = values
        if left is False or right is True:
            return True
        if left is True and right is False:
            return False
        return None
    if op == "iff":
        left, right = values
        return None if None in values else left == right
    if op == "xor":
        left, right = values
        return None if None in values else left != right
    raise ValueError(f"Unsupported logical operator: {op!r}")


def evaluate(formula: Formula, valuation: Mapping[str, bool]) -> bool:
    """Evaluate a two-valued propositional formula."""
    _validate(formula)
    _check_valuation([formula], valuation, allow_unknown=False)
    return bool(_evaluate(formula, valuation, three_valued=False))


def evaluate_three_valued(formula: Formula, valuation: Mapping[str, bool | None]) -> bool | None:
    """Evaluate using strong Kleene three-valued logic (True/False/Unknown)."""
    _validate(formula)
    _check_valuation([formula], valuation, allow_unknown=True)
    return _evaluate(formula, valuation, three_valued=True)


def valuations(formulas: Sequence[Formula]):
    """Yield every two-valued assignment for the atoms in formulas."""
    names = sorted({name for formula in formulas for name in atoms(formula)})
    if len(names) > MAX_PROPOSITIONAL_ATOMS:
        raise ValueError(f"Propositional atom limit exceeded: {len(names)} > {MAX_PROPOSITIONAL_ATOMS}")
    for values in product((False, True), repeat=len(names)):
        yield dict(zip(names, values))


def is_satisfiable(formula: Formula) -> bool:
    return any(evaluate(formula, valuation) for valuation in valuations([formula]))


def is_tautology(formula: Formula) -> bool:
    return all(evaluate(formula, valuation) for valuation in valuations([formula]))


def is_contradiction(formula: Formula) -> bool:
    return not is_satisfiable(formula)


def counterexample(premises: Sequence[Formula], conclusion: Formula) -> dict[str, bool] | None:
    """Return a valuation where every premise holds and conclusion fails."""
    formulas = [*premises, conclusion]
    for valuation in valuations(formulas):
        if all(evaluate(premise, valuation) for premise in premises) and not evaluate(conclusion, valuation):
            return valuation
    return None


def entails(premises: Sequence[Formula], conclusion: Formula) -> bool:
    """Return whether the conclusion follows from all premises."""
    return counterexample(premises, conclusion) is None


def equivalent(left: Formula, right: Formula) -> bool:
    """Return whether two formulas have identical truth values in all models."""
    return entails([left], right) and entails([right], left)

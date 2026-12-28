"""Restricted arithmetic validation, dimensional analysis, and logical contracts.

This module intentionally does not execute arbitrary Python or prove general
mathematical theorems. Tests and finite truth tables are bounded evidence.
"""
import ast
import math
import operator
from dataclasses import dataclass
from typing import Callable, Mapping, Optional, Tuple

_ALLOWED_BINARY = {ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.Pow: operator.pow, ast.Mod: operator.mod}
_ALLOWED_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_ALLOWED_COMPARE = {ast.Eq: operator.eq, ast.NotEq: operator.ne,
    ast.Lt: operator.lt, ast.LtE: operator.le,
    ast.Gt: operator.gt, ast.GtE: operator.ge}
_ALLOWED_FUNCTIONS = {"sqrt": math.sqrt, "sin": math.sin, "cos": math.cos,
    "tan": math.tan, "exp": math.exp, "log": math.log, "abs": abs}


class ValidationError(ValueError):
    pass


def _validate_node(node: ast.AST, names: set) -> None:
    if isinstance(node, ast.Expression):
        _validate_node(node.body, names)
    elif isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValidationError("Only numeric constants are allowed.")
    elif isinstance(node, ast.Name):
        if node.id not in names and node.id not in _ALLOWED_FUNCTIONS:
            raise ValidationError(f"Unresolved symbol: {node.id}")
    elif isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINARY:
        _validate_node(node.left, names)
        _validate_node(node.right, names)
    elif isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
        _validate_node(node.operand, names)
    elif isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _ALLOWED_FUNCTIONS:
            raise ValidationError("Function is not on the allowlist.")
        if node.keywords:
            raise ValidationError("Keyword arguments are not supported.")
        for arg in node.args:
            _validate_node(arg, names)
    elif isinstance(node, ast.Compare):
        _validate_node(node.left, names)
        for op, comparator in zip(node.ops, node.comparators):
            if type(op) not in _ALLOWED_COMPARE:
                raise ValidationError("Comparison operator is not supported.")
            _validate_node(comparator, names)
    else:
        raise ValidationError(f"Unsupported expression syntax: {type(node).__name__}")


def _evaluate(node: ast.AST, values: Mapping[str, float]):
    if isinstance(node, ast.Expression):
        return _evaluate(node.body, values)
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        if node.id in values:
            return values[node.id]
        return _ALLOWED_FUNCTIONS[node.id]
    if isinstance(node, ast.BinOp):
        return _ALLOWED_BINARY[type(node.op)](_evaluate(node.left, values),
                                               _evaluate(node.right, values))
    if isinstance(node, ast.UnaryOp):
        return _ALLOWED_UNARY[type(node.op)](_evaluate(node.operand, values))
    if isinstance(node, ast.Call):
        return _ALLOWED_FUNCTIONS[node.func.id](*[_evaluate(a, values) for a in node.args])
    if isinstance(node, ast.Compare):
        left = _evaluate(node.left, values)
        for op, comp in zip(node.ops, node.comparators):
            right = _evaluate(comp, values)
            if not _ALLOWED_COMPARE[type(op)](left, right):
                return False
            left = right
        return True
    raise ValidationError("Unsupported expression.")


def evaluate_expression(expression: str, values: Mapping[str, float]):
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValidationError("Malformed expression.") from exc
    _validate_node(tree, set(values))
    result = _evaluate(tree, values)
    if isinstance(result, float) and not math.isfinite(result):
        raise ValidationError("Result is non-finite.")
    return result


@dataclass(frozen=True)
class Dimension:
    """Exponent vector in canonical base dimensions, e.g. (L, M, T)."""
    exponents: Tuple[int, ...]

    def __post_init__(self):
        if not self.exponents or any(not isinstance(x, int) for x in self.exponents):
            raise ValidationError("Dimension must be a non-empty integer exponent vector.")

    def __add__(self, other):
        self._same_basis(other)
        return Dimension(tuple(a + b for a, b in zip(self.exponents, other.exponents)))

    def __sub__(self, other):
        self._same_basis(other)
        return Dimension(tuple(a - b for a, b in zip(self.exponents, other.exponents)))

    def scale(self, power: int):
        if not isinstance(power, int):
            raise ValidationError("Dimension exponent must be an integer.")
        return Dimension(tuple(a * power for a in self.exponents))

    def _same_basis(self, other):
        if len(self.exponents) != len(other.exponents):
            raise ValidationError("Dimension bases have different lengths.")


DIMENSIONLESS = Dimension((0, 0, 0))
LENGTH = Dimension((1, 0, 0))
MASS = Dimension((0, 1, 0))
TIME = Dimension((0, 0, 1))


def require_same_dimension(left: Dimension, right: Dimension) -> Dimension:
    left._same_basis(right)
    if left != right:
        raise ValidationError("Addition/comparison requires matching dimensions.")
    return left


@dataclass(frozen=True)
class ContractResult:
    preconditions_passed: bool
    postconditions_passed: bool
    failures: Tuple[str, ...]

    @property
    def passed(self):
        return self.preconditions_passed and self.postconditions_passed


def check_contract(inputs: Mapping[str, object], output: object,
                   preconditions: Tuple[Callable, ...] = (),
                   postconditions: Tuple[Callable, ...] = ()) -> ContractResult:
    failures = []
    pre_ok = True
    for index, predicate in enumerate(preconditions):
        try:
            ok = bool(predicate(inputs))
        except Exception:
            ok = False
        if not ok:
            pre_ok = False
            failures.append(f"precondition[{index}] failed")
    post_ok = True
    if pre_ok:
        for index, predicate in enumerate(postconditions):
            try:
                ok = bool(predicate(inputs, output))
            except Exception:
                ok = False
            if not ok:
                post_ok = False
                failures.append(f"postcondition[{index}] failed")
    else:
        post_ok = False
    return ContractResult(pre_ok, post_ok, tuple(failures))


def truth_table_equivalent(left: Callable[[Mapping[str, bool]], bool],
                           right: Callable[[Mapping[str, bool]], bool],
                           variables: Tuple[str, ...]):
    """Exhaustively compare two Boolean expressions over a finite variable set."""
    if len(set(variables)) != len(variables) or len(variables) > 16:
        raise ValidationError("Variables must be unique; exhaustive table limited to 16.")
    counterexamples = []
    for mask in range(1 << len(variables)):
        assignment = {name: bool(mask & (1 << i)) for i, name in enumerate(variables)}
        if bool(left(assignment)) != bool(right(assignment)):
            counterexamples.append(assignment)
    return not counterexamples, tuple(counterexamples)

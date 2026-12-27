"""Bounded finite-domain first-order logic evaluator.

This is a data-only evaluator for finite structures, not a general theorem prover.
It uses closed-world predicate extensions within an explicitly supplied structure.
"""
from __future__ import annotations
from collections.abc import Mapping
from typing import Any

Formula = Any
DEFAULT_MAX_EVALUATIONS = 100_000
MAX_DOMAIN_MEMBERS = 10_000
MAX_PREDICATE_FACTS = 100_000


def _term(term: Any, env: Mapping[str, Any]) -> Any:
    if isinstance(term, dict):
        if set(term) != {"var"} or not isinstance(term["var"], str) or not term["var"]:
            raise ValueError("Variable terms must be exactly {'var': non-empty-name}")
        if term["var"] not in env:
            raise ValueError(f"Unbound variable: {term['var']}")
        return env[term["var"]]
    if isinstance(term, (str, int, float, bool)):
        return term
    raise ValueError(f"Unsupported term: {term!r}")


def _validate_structure(structure: Mapping[str, Any]) -> None:
    if not isinstance(structure, Mapping):
        raise ValueError("Structure must be a mapping")
    domains = structure.get("domains")
    predicates = structure.get("predicates")
    if not isinstance(domains, Mapping) or not isinstance(predicates, Mapping):
        raise ValueError("Structure requires domains and predicates mappings")
    for name, members in domains.items():
        if not isinstance(name, str) or not name or not isinstance(members, (list, tuple)):
            raise ValueError("Each domain must have a name and a finite list/tuple of members")
        if len(members) > MAX_DOMAIN_MEMBERS:
            raise ValueError(f"Domain {name!r} exceeds member limit")
        try:
            if len(set(members)) != len(members):
                raise ValueError(f"Duplicate member in domain {name!r}")
        except TypeError as exc:
            raise ValueError(f"Domain {name!r} members must be hashable scalars") from exc
        if any(x is None or not isinstance(x, (str, int, float, bool)) for x in members):
            raise ValueError(f"Domain {name!r} members must be non-null scalar values")
    for name, facts in predicates.items():
        if not isinstance(name, str) or not name or not isinstance(facts, (list, tuple, set, frozenset)):
            raise ValueError("Each predicate must have a name and a finite collection of tuples")
        if len(facts) > MAX_PREDICATE_FACTS:
            raise ValueError(f"Predicate {name!r} exceeds fact limit")
        for fact in facts:
            if not isinstance(fact, (list, tuple)):
                raise ValueError(f"Predicate fact for {name!r} must be a tuple/list")
            if any(x is None or not isinstance(x, (str, int, float, bool)) for x in fact):
                raise ValueError(f"Predicate fact for {name!r} contains an invalid term")


def evaluate_finite(formula: Formula, structure: Mapping[str, Any], *, max_evaluations: int = DEFAULT_MAX_EVALUATIONS, max_depth: int = 256, _bindings: Mapping[str, Any] | None = None) -> bool:
    """Evaluate a formula in a finite interpretation; raise on invalid or over-budget input."""
    _validate_structure(structure)
    if not isinstance(max_evaluations, int) or isinstance(max_evaluations, bool) or max_evaluations < 1:
        raise ValueError("max_evaluations must be a positive integer")
    if not isinstance(max_depth, int) or isinstance(max_depth, bool) or max_depth < 1:
        raise ValueError("max_depth must be a positive integer")
    counter = [0]
    predicate_sets = {name: {tuple(fact) for fact in facts} for name, facts in structure["predicates"].items()}
    arities = {name: len(next(iter(facts))) for name, facts in predicate_sets.items() if facts}
    for name, facts in predicate_sets.items():
        if name in arities and any(len(fact) != arities[name] for fact in facts):
            raise ValueError(f"Predicate {name!r} has inconsistent fact arity")

    def visit(node: Formula, env: dict[str, Any], depth: int = 1) -> bool:
        if depth > max_depth:
            raise ValueError("Formula depth limit exceeded")
        counter[0] += 1
        if counter[0] > max_evaluations:
            raise ValueError("Finite evaluation budget exceeded")
        if isinstance(node, bool):
            return node
        if not isinstance(node, dict) or not isinstance(node.get("op"), str):
            raise ValueError(f"Invalid predicate-logic expression: {node!r}")
        op = node["op"]
        if op == "pred":
            if set(node) != {"op", "name", "args"} or not isinstance(node["name"], str) or not node["name"]:
                raise ValueError("Predicate expression requires op, name, and args")
            if node["name"] not in structure["predicates"]:
                raise ValueError(f"Undeclared predicate: {node['name']}")
            args = node["args"]
            if not isinstance(args, list) or not args:
                raise ValueError("Predicate args must be a non-empty list")
            values = tuple(_term(arg, env) for arg in args)
            if node["name"] in arities and len(values) != arities[node["name"]]:
                raise ValueError(f"Predicate {node['name']!r} expects arity {arities[node['name']]}")
            return values in predicate_sets[node["name"]]
        if op == "eq":
            if set(node) != {"op", "left", "right"}:
                raise ValueError("Equality requires left and right")
            return _term(node["left"], env) == _term(node["right"], env)
        if op == "not":
            if set(node) != {"op", "arg"}:
                raise ValueError("not requires one arg")
            return not visit(node["arg"], env, depth + 1)
        if op in {"and", "or"}:
            args = node.get("args")
            if set(node) != {"op", "args"} or not isinstance(args, list) or len(args) < 2:
                raise ValueError(f"{op} requires at least two args")
            values = [visit(arg, env, depth + 1) for arg in args]
            return all(values) if op == "and" else any(values)
        if op in {"implies", "iff", "xor"}:
            if set(node) != {"op", "left", "right"}:
                raise ValueError(f"{op} requires left and right")
            left, right = visit(node["left"], env, depth + 1), visit(node["right"], env, depth + 1)
            return (not left or right) if op == "implies" else (left == right if op == "iff" else left != right)
        if op in {"forall", "exists"}:
            if set(node) != {"op", "var", "domain", "body"}:
                raise ValueError(f"{op} requires var, domain, and body")
            var, domain = node["var"], node["domain"]
            if not isinstance(var, str) or not var or not isinstance(domain, str) or domain not in structure["domains"]:
                raise ValueError("Quantifier has invalid variable or undeclared domain")
            members = structure["domains"][domain]
            outcomes = []
            for member in members:
                scoped = dict(env)
                scoped[var] = member
                outcomes.append(visit(node["body"], scoped, depth + 1))
                if op == "forall" and not outcomes[-1]:
                    return False
                if op == "exists" and outcomes[-1]:
                    return True
            return op == "forall"
        raise ValueError(f"Unsupported predicate-logic operator: {op!r}")

    initial = dict(_bindings or {})
    if any(value is None or not isinstance(value, (str, int, float, bool)) for value in initial.values()):
        raise ValueError("Initial variable bindings must be non-null scalar values")
    return visit(formula, initial)


def find_witness(formula: Formula, structure: Mapping[str, Any], *, max_evaluations: int = DEFAULT_MAX_EVALUATIONS, max_depth: int = 256) -> dict[str, Any] | None:
    """Return a concrete witness for a top-level existential formula, if one exists."""
    _validate_structure(structure)
    if not isinstance(formula, dict) or formula.get("op") != "exists" or set(formula) != {"op", "var", "domain", "body"}:
        raise ValueError("find_witness requires a top-level exists expression")
    variable, domain = formula["var"], formula["domain"]
    if not isinstance(variable, str) or not variable or not isinstance(domain, str) or domain not in structure["domains"]:
        raise ValueError("Existential expression has invalid variable or undeclared domain")
    for member in structure["domains"][domain]:
        if evaluate_finite(formula["body"], structure, max_evaluations=max_evaluations, max_depth=max_depth, _bindings={variable: member}):
            return {variable: member}
    return None


def satisfies_all(formula: Formula, structure: Mapping[str, Any], *, max_evaluations: int = DEFAULT_MAX_EVALUATIONS) -> bool:
    return evaluate_finite(formula, structure, max_evaluations=max_evaluations)

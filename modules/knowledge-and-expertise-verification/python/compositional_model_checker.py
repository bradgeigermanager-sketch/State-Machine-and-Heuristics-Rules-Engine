"""Bounded exhaustive checker for compositional finite-state workflow models.

This is a deterministic reference checker, not a production authorization engine.
It explores the product of control state and explicitly declared finite variables.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping, Sequence


class CheckStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True, order=True)
class ModelState:
    control: str
    values: tuple[tuple[str, str], ...] = ()

    @classmethod
    def build(cls, control: str, values: Mapping[str, str] | None = None) -> "ModelState":
        if not control.strip():
            raise ValueError("control state must be non-empty")
        return cls(control, tuple(sorted((values or {}).items())))

    def as_dict(self) -> dict[str, str]:
        return dict(self.values)


@dataclass(frozen=True)
class ModelTransition:
    transition_id: str
    source: str
    target: str
    requires: Mapping[str, str] = field(default_factory=dict)
    updates: Mapping[str, str] = field(default_factory=dict)
    emits: str = ""

    def __post_init__(self) -> None:
        if not self.transition_id.strip() or not self.source.strip() or not self.target.strip():
            raise ValueError("transition ID and endpoint states are required")


@dataclass(frozen=True)
class SafetyInvariant:
    invariant_id: str
    forbidden_when: Mapping[str, str]
    explanation: str

    def __post_init__(self) -> None:
        if not self.invariant_id.strip() or not self.forbidden_when:
            raise ValueError("invariant ID and forbidden condition are required")


@dataclass(frozen=True)
class FiniteModel:
    initial: ModelState
    transitions: tuple[ModelTransition, ...]
    variable_domains: Mapping[str, tuple[str, ...]]
    invariants: tuple[SafetyInvariant, ...] = ()
    max_states: int = 10000


@dataclass(frozen=True)
class Step:
    transition_id: str
    source: ModelState
    target: ModelState
    event: str


@dataclass(frozen=True)
class Violation:
    invariant_id: str
    state: ModelState
    trace: tuple[Step, ...]
    explanation: str


@dataclass(frozen=True)
class ModelCheckResult:
    status: CheckStatus
    explored_states: int
    reachable_states: tuple[ModelState, ...]
    violations: tuple[Violation, ...]
    deadlocks: tuple[ModelState, ...]
    state_limit_reached: bool
    transition_edges: tuple[Step, ...]


@dataclass(frozen=True)
class LivenessResult:
    status: CheckStatus
    explanation: str
    counterexample: tuple[Step, ...] = ()


def _validate_model(model: FiniteModel) -> None:
    if model.max_states < 1:
        raise ValueError("max_states must be positive")
    ids = [t.transition_id for t in model.transitions]
    if len(ids) != len(set(ids)):
        raise ValueError("transition IDs must be unique")
    inv_ids = [i.invariant_id for i in model.invariants]
    if len(inv_ids) != len(set(inv_ids)):
        raise ValueError("invariant IDs must be unique")
    for name, domain in model.variable_domains.items():
        if not domain or len(domain) != len(set(domain)):
            raise ValueError(f"variable {name} must have a non-empty unique finite domain")
    _validate_values(model, model.initial.as_dict())
    for transition in model.transitions:
        _validate_values(model, transition.requires)
        _validate_values(model, transition.updates)
        unknown = (set(transition.requires) | set(transition.updates)) - set(model.variable_domains)
        if unknown:
            raise ValueError(f"undeclared variables in {transition.transition_id}: {sorted(unknown)}")
    for invariant in model.invariants:
        _validate_values(model, invariant.forbidden_when)
        unknown = set(invariant.forbidden_when) - set(model.variable_domains)
        if unknown:
            raise ValueError(f"undeclared invariant variables: {sorted(unknown)}")


def _validate_values(model: FiniteModel, values: Mapping[str, str]) -> None:
    for name, value in values.items():
        if name not in model.variable_domains:
            raise ValueError(f"undeclared variable: {name}")
        if value not in model.variable_domains[name]:
            raise ValueError(f"invalid value {value!r} for {name}")


def _matches(actual: Mapping[str, str], required: Mapping[str, str]) -> bool:
    return all(actual.get(key) == value for key, value in required.items())


def _violations_at(model: FiniteModel, state: ModelState,
                   trace: tuple[Step, ...]) -> list[Violation]:
    values = state.as_dict()
    return [
        Violation(inv.invariant_id, state, trace, inv.explanation)
        for inv in model.invariants if _matches(values, inv.forbidden_when)
    ]


def explore(model: FiniteModel) -> ModelCheckResult:
    """Explore every reachable product state up to max_states.

    An edge is enabled only when its source control state and every exact
    precondition match. Missing variables never satisfy a precondition.
    """
    _validate_model(model)
    outgoing: dict[str, list[ModelTransition]] = {}
    for transition in model.transitions:
        outgoing.setdefault(transition.source, []).append(transition)

    queue = deque([model.initial])
    paths: dict[ModelState, tuple[Step, ...]] = {model.initial: ()}
    visited: set[ModelState] = set()
    edges: list[Step] = []
    violations: list[Violation] = []
    deadlocks: list[ModelState] = []
    limit = False

    while queue:
        current = queue.popleft()
        if current in visited:
            continue
        if len(visited) >= model.max_states:
            limit = True
            break
        visited.add(current)
        trace = paths[current]
        violations.extend(_violations_at(model, current, trace))
        values = current.as_dict()
        enabled = [t for t in outgoing.get(current.control, [])
                   if _matches(values, t.requires)]
        if not enabled:
            deadlocks.append(current)
        for transition in enabled:
            next_values = dict(values)
            next_values.update(transition.updates)
            _validate_values(model, next_values)
            target = ModelState.build(transition.target, next_values)
            step = Step(transition.transition_id, current, target,
                        transition.emits or transition.transition_id)
            edges.append(step)
            if target not in paths:
                paths[target] = trace + (step,)
            if target not in visited:
                queue.append(target)

    status = CheckStatus.UNKNOWN if limit else (CheckStatus.FAIL if violations else CheckStatus.PASS)
    return ModelCheckResult(status, len(visited), tuple(sorted(visited)),
                            tuple(violations), tuple(sorted(set(deadlocks))),
                            limit, tuple(edges))


def _find_cycle_without_goal(result: ModelCheckResult, goal_states: set[ModelState]) -> tuple[Step, ...] | None:
    """Return a reachable cycle that avoids all goal states, if one exists."""
    adjacency: dict[ModelState, list[Step]] = {}
    for edge in result.transition_edges:
        if edge.source not in goal_states and edge.target not in goal_states:
            adjacency.setdefault(edge.source, []).append(edge)

    visiting: set[ModelState] = set()
    visited: set[ModelState] = set()
    parent: dict[ModelState, Step] = {}

    def dfs(node: ModelState) -> tuple[Step, ...] | None:
        visiting.add(node)
        for edge in adjacency.get(node, []):
            nxt = edge.target
            if nxt in visiting:
                cycle = [edge]
                cursor = node
                while cursor != nxt:
                    previous = parent[cursor]
                    cycle.append(previous)
                    cursor = previous.source
                cycle.reverse()
                return tuple(cycle)
            if nxt not in visited:
                parent[nxt] = edge
                found = dfs(nxt)
                if found:
                    return found
        visiting.remove(node)
        visited.add(node)
        return None

    for state in result.reachable_states:
        if state not in goal_states and state not in visited:
            found = dfs(state)
            if found:
                return found
    return None


def check_eventual_goal(model: FiniteModel, goal_control: str,
                        goal_values: Mapping[str, str] | None = None) -> LivenessResult:
    """Check universal eventual reachability over all paths in the finite graph.

    A reachable cycle avoiding the goal is a counterexample infinite execution.
    A deadlock before the goal is also a counterexample. Fairness assumptions
    are intentionally not inferred; add explicit fairness constraints in a
    domain-specific model before claiming fair-path liveness.
    """
    result = explore(model)
    if result.state_limit_reached:
        return LivenessResult(CheckStatus.UNKNOWN, "state-space bound reached; liveness is unproven")
    goal_values = goal_values or {}
    goals = {state for state in result.reachable_states
             if state.control == goal_control and _matches(state.as_dict(), goal_values)}
    if not goals:
        return LivenessResult(CheckStatus.FAIL, f"goal {goal_control} is unreachable")
    cycle = _find_cycle_without_goal(result, goals)
    if cycle:
        return LivenessResult(CheckStatus.FAIL,
                              "reachable cycle permits an execution that avoids the goal forever",
                              cycle)
    deadlock = next((state for state in result.deadlocks if state not in goals), None)
    if deadlock:
        return LivenessResult(CheckStatus.FAIL,
                              f"execution can deadlock before reaching {goal_control}")
    return LivenessResult(CheckStatus.PASS,
                          f"every modeled maximal execution reaches {goal_control}")


def find_event_paths(result: ModelCheckResult, event: str) -> tuple[tuple[Step, ...], ...]:
    """Return distinct shortest discovered paths containing a named event."""
    found: dict[tuple[str, ...], tuple[Step, ...]] = {}
    for edge in result.transition_edges:
        if edge.event == event:
            path = ()
            # Recover a shortest path to the edge source from the discovered graph.
            queue = deque([(result.reachable_states[0], ())])
            seen = {result.reachable_states[0]}
            while queue:
                state, prefix = queue.popleft()
                if state == edge.source:
                    path = prefix
                    break
                for candidate in result.transition_edges:
                    if candidate.source == state and candidate.target not in seen:
                        seen.add(candidate.target)
                        queue.append((candidate.target, prefix + (candidate,)))
            full = path + (edge,)
            found[tuple(step.transition_id for step in full)] = full
    return tuple(found.values())

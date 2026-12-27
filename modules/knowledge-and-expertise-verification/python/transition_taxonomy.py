"""Formal transition taxonomy, graph analysis, and bounded temporal checks.

This module is a deterministic reference model. It does not execute side effects.
Missing observations remain UNKNOWN; contradictory observations remain CONFLICTED.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, Mapping, Sequence


class TransitionClass(str, Enum):
    PERMITTED = "PERMITTED"
    PROHIBITED = "PROHIBITED"
    CONDITIONAL = "CONDITIONAL"
    REVERSIBLE = "REVERSIBLE"


class Observation(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Evaluation(str, Enum):
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"
    DEFER = "DEFER"
    CONFLICT = "CONFLICT"


@dataclass(frozen=True)
class TransitionSpec:
    transition_id: str
    source: str
    target: str
    classification: TransitionClass
    prerequisites: tuple[str, ...] = ()
    invariants: tuple[str, ...] = ()
    postconditions: tuple[str, ...] = ()
    compensation_transition_id: str | None = None
    terminal_transition: bool = False

    def __post_init__(self) -> None:
        for value in (self.transition_id, self.source, self.target):
            if not value.strip():
                raise ValueError("transition identity and states must be non-empty")
        if self.source == self.target and not self.terminal_transition:
            raise ValueError("self-transitions require an explicit terminal/no-op designation")
        if self.classification is TransitionClass.REVERSIBLE and not self.compensation_transition_id:
            raise ValueError("reversible transitions require a declared compensation transition")
        if self.classification is not TransitionClass.REVERSIBLE and self.compensation_transition_id:
            raise ValueError("compensation links are reserved for REVERSIBLE transitions")


@dataclass(frozen=True)
class TransitionContext:
    prerequisite_results: Mapping[str, Observation] = field(default_factory=dict)
    invariant_results: Mapping[str, Observation] = field(default_factory=dict)


@dataclass(frozen=True)
class TransitionEvaluation:
    result: Evaluation
    reasons: tuple[str, ...]


def evaluate_transition(spec: TransitionSpec, context: TransitionContext) -> TransitionEvaluation:
    """Evaluate a transition declaration without mutating state."""
    if spec.classification is TransitionClass.PROHIBITED:
        return TransitionEvaluation(Evaluation.BLOCK, ("transition is explicitly prohibited",))

    required = [(name, context.prerequisite_results.get(name, Observation.UNKNOWN))
                for name in spec.prerequisites]
    required += [(name, context.invariant_results.get(name, Observation.UNKNOWN))
                 for name in spec.invariants]

    conflicted = [name for name, value in required if value is Observation.CONFLICTED]
    failed = [name for name, value in required if value is Observation.FAIL]
    unknown = [name for name, value in required if value is Observation.UNKNOWN]

    if conflicted:
        return TransitionEvaluation(Evaluation.CONFLICT,
                                    tuple(f"conflicting evidence: {name}" for name in conflicted))
    if failed:
        return TransitionEvaluation(Evaluation.BLOCK,
                                    tuple(f"failed mandatory condition: {name}" for name in failed))
    if unknown:
        return TransitionEvaluation(Evaluation.DEFER,
                                    tuple(f"unresolved mandatory condition: {name}" for name in unknown))
    return TransitionEvaluation(Evaluation.ALLOW, ("all declared gates passed",))


def verify_postconditions(spec: TransitionSpec,
                          results: Mapping[str, Observation]) -> TransitionEvaluation:
    """Verify observed outcomes after a state change; this is not execution."""
    conflicted = [name for name in spec.postconditions
                  if results.get(name, Observation.UNKNOWN) is Observation.CONFLICTED]
    failed = [name for name in spec.postconditions
              if results.get(name, Observation.UNKNOWN) is Observation.FAIL]
    unknown = [name for name in spec.postconditions
               if results.get(name, Observation.UNKNOWN) is Observation.UNKNOWN]
    if conflicted:
        return TransitionEvaluation(Evaluation.CONFLICT,
                                    tuple(f"conflicting postcondition: {x}" for x in conflicted))
    if failed:
        return TransitionEvaluation(Evaluation.BLOCK,
                                    tuple(f"postcondition failed: {x}" for x in failed))
    if unknown:
        return TransitionEvaluation(Evaluation.DEFER,
                                    tuple(f"postcondition not verified: {x}" for x in unknown))
    return TransitionEvaluation(Evaluation.ALLOW, ("postconditions verified",))


@dataclass(frozen=True)
class GraphAnalysis:
    reachable: frozenset[str]
    unreachable: frozenset[str]
    dead_ends: frozenset[str]
    terminal_states: frozenset[str]


def analyze_state_graph(states: Iterable[str], transitions: Sequence[TransitionSpec],
                        initial_states: Iterable[str],
                        terminal_states: Iterable[str] = ()) -> GraphAnalysis:
    """Explore permitted/conditional/reversible edges from declared initial states."""
    state_set = set(states)
    initial = set(initial_states)
    terminal = set(terminal_states)
    if not initial or not initial <= state_set or not terminal <= state_set:
        raise ValueError("initial and terminal states must be declared")
    for edge in transitions:
        if edge.source not in state_set or edge.target not in state_set:
            raise ValueError(f"undeclared state in transition {edge.transition_id}")

    outgoing: dict[str, set[str]] = {state: set() for state in state_set}
    for edge in transitions:
        if edge.classification is not TransitionClass.PROHIBITED:
            outgoing[edge.source].add(edge.target)

    reached = set(initial)
    frontier = list(initial)
    while frontier:
        current = frontier.pop()
        for nxt in outgoing[current] - reached:
            reached.add(nxt)
            frontier.append(nxt)

    dead = {state for state in reached
            if state not in terminal and not outgoing[state]}
    return GraphAnalysis(frozenset(reached), frozenset(state_set - reached),
                         frozenset(dead), frozenset(terminal))


class TemporalKind(str, Enum):
    ALWAYS_FORBID = "ALWAYS_FORBID"
    RESPONSE_WITHIN = "RESPONSE_WITHIN"
    PRECEDES = "PRECEDES"
    MUTEX = "MUTEX"
    TERMINAL_ABSORBING = "TERMINAL_ABSORBING"


class TemporalStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class TraceEvent:
    tick: int
    name: str
    request_id: str = ""
    state: str = ""


@dataclass(frozen=True)
class TemporalRule:
    rule_id: str
    kind: TemporalKind
    trigger: str
    related: str | None = None
    within: int | None = None


@dataclass(frozen=True)
class TemporalResult:
    status: TemporalStatus
    explanation: str


def check_temporal_rule(rule: TemporalRule, trace: Sequence[TraceEvent],
                        *, trace_complete: bool = False) -> TemporalResult:
    """Check a small, explicit set of finite-trace temporal properties.

    RESPONSE_WITHIN means each trigger must be followed by the related event
    within N ticks. An unfinished trace with an outstanding obligation is UNKNOWN,
    not PASS or FAIL. PRECEDES is evaluated over the supplied finite trace.
    """
    ordered = sorted(trace, key=lambda event: event.tick)
    if any(event.tick < 0 for event in ordered):
        raise ValueError("trace ticks must be non-negative")
    if len({event.tick for event in ordered}) != len(ordered):
        raise ValueError("trace ticks must be unique")

    names = [event.name for event in ordered]
    if rule.kind is TemporalKind.ALWAYS_FORBID:
        if rule.trigger in names:
            return TemporalResult(TemporalStatus.FAIL, f"forbidden event {rule.trigger} occurred")
        return TemporalResult(TemporalStatus.PASS, "forbidden event absent from supplied trace")

    if rule.kind is TemporalKind.MUTEX:
        if not rule.related:
            raise ValueError("MUTEX requires a related event")
        if rule.trigger in names and rule.related in names:
            return TemporalResult(TemporalStatus.FAIL, "mutually exclusive events both occurred")
        return TemporalResult(TemporalStatus.PASS, "mutual-exclusion condition holds in supplied trace")

    if rule.kind is TemporalKind.PRECEDES:
        if not rule.related:
            raise ValueError("PRECEDES requires a related event")
        for index, event in enumerate(ordered):
            if event.name == rule.related and not any(
                    prior.name == rule.trigger for prior in ordered[:index]):
                return TemporalResult(TemporalStatus.FAIL,
                                      f"{rule.trigger} did not precede {rule.related}")
        return TemporalResult(TemporalStatus.PASS, "precedence condition holds in supplied trace")

    if rule.kind is TemporalKind.TERMINAL_ABSORBING:
        terminal_indices = [i for i, event in enumerate(ordered) if event.name == rule.trigger]
        if not terminal_indices:
            return TemporalResult(TemporalStatus.UNKNOWN, "terminal event not observed")
        first_terminal = terminal_indices[0]
        later = ordered[first_terminal + 1:]
        illegal = [event.name for event in later if event.name != rule.trigger]
        if illegal:
            return TemporalResult(TemporalStatus.FAIL,
                                  "event occurred after terminal state: " + ", ".join(illegal))
        return TemporalResult(TemporalStatus.PASS, "no non-terminal event follows terminal event")

    if rule.kind is TemporalKind.RESPONSE_WITHIN:
        if not rule.related or rule.within is None or rule.within < 0:
            raise ValueError("RESPONSE_WITHIN requires related event and non-negative bound")
        responses = [event.tick for event in ordered if event.name == rule.related]
        pending = []
        for trigger in (event for event in ordered if event.name == rule.trigger):
            if not any(trigger.tick <= tick <= trigger.tick + rule.within for tick in responses):
                if trace_complete or (ordered and ordered[-1].tick > trigger.tick + rule.within):
                    return TemporalResult(TemporalStatus.FAIL,
                                          f"no {rule.related} response within {rule.within} ticks")
                pending.append(trigger.tick)
        if pending:
            return TemporalResult(TemporalStatus.UNKNOWN,
                                  "response obligation remains open at trace boundary")
        return TemporalResult(TemporalStatus.PASS, "all response obligations met")

    raise ValueError(f"unsupported temporal rule: {rule.kind}")


def analyze_temporal_rules(rules: Sequence[TemporalRule], trace: Sequence[TraceEvent],
                           *, trace_complete: bool = False) -> dict[str, TemporalResult]:
    """Return independent results keyed by stable rule ID."""
    ids = [rule.rule_id for rule in rules]
    if len(ids) != len(set(ids)):
        raise ValueError("temporal rule IDs must be unique")
    return {rule.rule_id: check_temporal_rule(rule, trace, trace_complete=trace_complete)
            for rule in rules}

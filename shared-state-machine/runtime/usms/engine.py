"""Reference event dispatcher for the USMS flat-state execution profile.

Supported in this first runtime increment:
- atomic/final states without parent hierarchy or parallel regions;
- event-triggered transitions;
- side-effect-free, three-valued guards;
- deterministic, priority, and alternative-branch selection;
- context-only actions and pre-commit invariants;
- in-memory event deduplication and append-only execution records.

Hierarchical/parallel execution, distributed deduplication, durable atomic
state+history commits, and external-effect sagas remain explicit future work.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from copy import deepcopy
from typing import Any, Callable, Mapping

from .errors import ActionExecutionError, DefinitionError, ExecutionConflict, GuardEvaluationError
from .journal import InMemoryJournal
from .models import DispatchResult, Event, GuardResult

Guard = Callable[[Mapping[str, Any], Event], bool | None | GuardResult]
Action = Callable[[Mapping[str, Any], Event], Mapping[str, Any] | None]
Invariant = Callable[[set[str], Mapping[str, Any]], bool]


class MachineEngine:
    def __init__(
        self,
        definition: dict[str, Any],
        *,
        guards: Mapping[str, Guard] | None = None,
        actions: Mapping[str, Action] | None = None,
        invariants: Mapping[str, Invariant] | None = None,
        journal: Any | None = None,
        instance_id: str | None = None,
        initial_context: Mapping[str, Any] | None = None,
    ) -> None:
        self.definition = deepcopy(definition)
        self.machine_id = definition.get("machine_id", "unnamed")
        self.machine_version = definition.get("machine_version", "0.0.0")
        self.instance_id = instance_id or str(uuid.uuid4())
        self.guards = dict(guards or {})
        self.actions = dict(actions or {})
        self.invariants = dict(invariants or {})
        self.journal = journal or InMemoryJournal()
        self.context: dict[str, Any] = deepcopy(dict(initial_context or {}))
        self.context_version = 0
        self._seen_event_ids: set[str] = set()
        self._validate_definition()
        self.configuration = set(self.definition["initial_state_ids"])
        self._validate_configuration(self.configuration)
        self._check_invariants(self.configuration, self.context, phase="initialization")

    def _validate_definition(self) -> None:
        d = self.definition
        for key in ("machine_id", "machine_version", "states", "transitions", "initial_state_ids", "execution_policy"):
            if key not in d:
                raise DefinitionError(f"Missing required machine field: {key}")
        states = d["states"]
        self.states = {s["state_id"]: s for s in states}
        if len(self.states) != len(states):
            raise DefinitionError("Duplicate state_id")
        # The first implementation deliberately rejects features it does not yet execute.
        unsupported = [s["state_id"] for s in states if s.get("state_type") in {"compound", "parallel", "history"} or s.get("parent_state_id") or s.get("region_ids")]
        if unsupported:
            raise DefinitionError("Hierarchical/parallel states are not supported by runtime 0.1: " + ", ".join(unsupported))
        bad_types = [s["state_id"] for s in states if s.get("state_type") not in {"atomic", "final", "initial"}]
        if bad_types:
            raise DefinitionError("Unsupported state types: " + ", ".join(bad_types))
        self.transitions = list(d["transitions"])
        ids = [t["transition_id"] for t in self.transitions]
        if len(ids) != len(set(ids)):
            raise DefinitionError("Duplicate transition_id")
        self.policy = d["execution_policy"]
        mode = self.policy.get("selection_mode")
        if mode not in {"deterministic", "priority", "branching"}:
            raise DefinitionError(f"Unsupported selection_mode: {mode}")
        self.mode = mode
        self.unknown_policy = self.policy.get("unknown_guard_policy", "block")
        if self.unknown_policy not in {"block", "defer", "branch", "fallback"}:
            raise DefinitionError(f"Unsupported unknown_guard_policy: {self.unknown_policy}")
        if self.unknown_policy == "branch" and self.mode != "branching":
            raise DefinitionError("unknown_guard_policy=branch requires selection_mode=branching")
        for state_id in d["initial_state_ids"]:
            if state_id not in self.states:
                raise DefinitionError(f"Unknown initial state: {state_id}")
        declared_guards = set(d.get("guard_ids", []))
        declared_actions = set(d.get("action_ids", []))
        action_specs = self._action_specs()
        if len(d.get("actions", [])) != len(action_specs):
            raise DefinitionError("Duplicate action_id in action definitions")
        if declared_actions != set(action_specs):
            missing = sorted(declared_actions - set(action_specs))
            extra = sorted(set(action_specs) - declared_actions)
            raise DefinitionError(f"Action definitions must match action_ids; missing={missing}, extra={extra}")
        for action_id, spec in action_specs.items():
            if spec.get("effect_class") not in {"pure", "context_write"}:
                raise DefinitionError(f"Runtime 0.1 refuses non-transactional action effect {spec.get('effect_class')!r} ({action_id})")
            if spec.get("category") not in {"internal", "informational"}:
                raise DefinitionError(f"Runtime 0.1 refuses action category {spec.get('category')!r} ({action_id})")
        for transition in self.transitions:
            for sid in transition["source_state_ids"] + transition["target_state_ids"]:
                if sid not in self.states:
                    raise DefinitionError(f"Transition {transition['transition_id']} references unknown state {sid}")
            gid = transition.get("guard_id")
            if gid and (gid not in declared_guards or gid not in self.guards):
                raise DefinitionError(f"Guard {gid!r} is not both declared and registered")
            for aid in transition.get("action_ids", []):
                if aid not in declared_actions or aid not in self.actions:
                    raise DefinitionError(f"Action {aid!r} is not both declared and registered")
        if self.unknown_policy == "fallback":
            fallback = self.policy.get("unknown_guard_fallback_transition_id")
            if fallback not in set(ids):
                raise DefinitionError("fallback policy requires a registered fallback transition")

    def _action_specs(self) -> dict[str, dict[str, Any]]:
        specs = self.definition.get("actions", [])
        return {item["action_id"]: item for item in specs}

    def _validate_configuration(self, configuration: set[str]) -> None:
        if not configuration:
            raise DefinitionError("A runtime configuration cannot be empty")
        unknown = configuration - self.states.keys()
        if unknown:
            raise DefinitionError(f"Configuration contains unknown states: {sorted(unknown)}")
        if len(configuration) > 1:
            raise DefinitionError("Runtime 0.1 supports one active atomic state per instance")

    def _check_invariants(self, configuration: set[str], context: Mapping[str, Any], phase: str) -> list[dict[str, Any]]:
        results = []
        for invariant_id in self.definition.get("invariant_ids", []):
            evaluator = self.invariants.get(invariant_id)
            if evaluator is None:
                raise DefinitionError(f"Invariant {invariant_id!r} is declared but not registered")
            try:
                passed = evaluator(frozenset(configuration), deepcopy(dict(context)))
            except Exception as exc:
                raise DefinitionError(f"Invariant {invariant_id!r} errored at {phase}: {exc}") from exc
            if not isinstance(passed, bool):
                raise DefinitionError(f"Invariant {invariant_id!r} must return bool, not {type(passed).__name__}")
            results.append({"invariant_id": invariant_id, "passed": passed, "phase": phase})
            if not passed:
                raise DefinitionError(f"Invariant {invariant_id!r} failed at {phase}")
        return results

    def _guard(self, transition: dict[str, Any], event: Event) -> GuardResult:
        guard_id = transition.get("guard_id")
        if not guard_id:
            return GuardResult(True)
        try:
            value = self.guards[guard_id](deepcopy(self.context), deepcopy(event))
        except Exception as exc:
            raise GuardEvaluationError(f"Guard {guard_id!r} raised: {exc}") from exc
        if isinstance(value, GuardResult):
            if value.value is not True and value.value is not False and value.value is not None:
                raise GuardEvaluationError(f"Guard {guard_id!r} returned an invalid GuardResult value")
            return value
        if value is None:
            return GuardResult.unknown()
        if isinstance(value, bool):
            return GuardResult(value)
        raise GuardEvaluationError(f"Guard {guard_id!r} returned unsupported type {type(value).__name__}")

    def _target(self, transition: dict[str, Any], source: set[str]) -> set[str]:
        result = source - set(transition["source_state_ids"])
        result.update(transition["target_state_ids"])
        self._validate_configuration(result)
        return result

    def _record(self, result: DispatchResult) -> DispatchResult:
        self.journal.append(result.to_dict())
        return result

    def dispatch(self, event: Event) -> DispatchResult:
        before = sorted(self.configuration)
        if event.event_id in self._seen_event_ids:
            return self._record(DispatchResult(
                outcome="duplicate", instance_id=self.instance_id, event_id=event.event_id,
                source_configuration=before, target_configuration=before,
                detail="Duplicate event_id ignored by this runtime instance.",
                context_version_before=self.context_version, context_version_after=self.context_version,
            ))
        self._seen_event_ids.add(event.event_id)
        source = set(self.configuration)
        result = DispatchResult(
            outcome="rejected", instance_id=self.instance_id, event_id=event.event_id,
            source_configuration=before, context_version_before=self.context_version,
            context_version_after=self.context_version,
        )
        try:
            candidates = [
                t for t in self.transitions
                if set(t["source_state_ids"]).issubset(source)
                and t.get("trigger", {}).get("kind") == "event"
                and t["trigger"].get("event_type") == event.event_type
            ]
            result.candidate_transition_ids = [t["transition_id"] for t in candidates]
            eligible, unknown = [], []
            for transition in candidates:
                guard = self._guard(transition, event)
                result.guard_results.append({
                    "guard_id": transition.get("guard_id"),
                    "transition_id": transition["transition_id"],
                    "result": "unknown" if guard.value is None else str(guard.value).lower(),
                    "reason": guard.reason,
                })
                if guard.value is True:
                    eligible.append(transition)
                elif guard.value is None:
                    unknown.append(transition)
            if self.mode == "branching":
                branch_unknown = unknown if self.unknown_policy == "branch" else []
                if not eligible and not branch_unknown:
                    result.outcome = "deferred" if self.unknown_policy == "defer" and unknown else "rejected"
                    result.detail = "No transition eligible for this event."
                    return self._record(result)
                return self._dispatch_branches(event, source, eligible, branch_unknown, result)
            if self.unknown_policy == "fallback" and unknown:
                fallback_id = self.policy["unknown_guard_fallback_transition_id"]
                eligible = [t for t in self.transitions if t["transition_id"] == fallback_id and set(t["source_state_ids"]).issubset(source)]
            if not eligible:
                result.outcome = "deferred" if self.unknown_policy == "defer" and unknown else "rejected"
                result.detail = "No transition eligible for this event."
                return self._record(result)
            selected = self._select(eligible)
            result.selected_transition_ids = [t["transition_id"] for t in selected]
            target = self._target(selected[0], source)
            if len(selected) > 1:
                raise ExecutionConflict("Runtime 0.1 does not combine multiple transition actions in one atomic configuration.")
            result.target_configuration = sorted(target)
            invariant_results = self._check_invariants(target, self.context, "pre_action")
            result.invariant_results.extend(invariant_results)
            staged_context = deepcopy(self.context)
            action_specs = self._action_specs()
            for action_id in selected[0].get("action_ids", []):
                try:
                    patch = self.actions[action_id](deepcopy(staged_context), deepcopy(event))
                except Exception as exc:
                    result.action_results.append({"action_id": action_id, "outcome": "failed", "error": str(exc)})
                    raise ActionExecutionError(f"Context action {action_id!r} raised: {exc}") from exc
                effect_class = action_specs[action_id]["effect_class"]
                if effect_class == "pure":
                    if patch not in (None, {}):
                        result.action_results.append({"action_id": action_id, "outcome": "failed", "error": "pure action returned a context patch"})
                        raise ActionExecutionError(f"Pure action {action_id!r} must not return a context patch")
                else:
                    if not isinstance(patch, Mapping):
                        result.action_results.append({"action_id": action_id, "outcome": "failed", "error": "context-write action returned a non-mapping result"})
                        raise ActionExecutionError(f"Context-write action {action_id!r} must return a mapping patch")
                    staged_context.update(deepcopy(dict(patch)))
                result.action_results.append({"action_id": action_id, "outcome": "succeeded"})
            result.invariant_results.extend(self._check_invariants(target, staged_context, "pre_commit"))
            self.configuration = target
            self.context = staged_context
            self.context_version += 1
            result.outcome = "committed"
            result.context_version_after = self.context_version
            return self._record(result)
        except ExecutionConflict as exc:
            result.outcome, result.failure_category, result.detail = "rejected", "conflict", str(exc)
        except GuardEvaluationError as exc:
            result.outcome, result.failure_category, result.detail = "failed", "guard", str(exc)
        except (DefinitionError, ActionExecutionError) as exc:
            result.outcome, result.failure_category, result.detail = "failed", "invariant" if isinstance(exc, DefinitionError) else "action", str(exc)
        return self._record(result)

    def _select(self, eligible: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if self.mode == "branching":
            return eligible
        if self.mode == "deterministic":
            if len(eligible) != 1:
                raise ExecutionConflict(f"Deterministic mode requires exactly one eligible transition; found {len(eligible)}")
            return [eligible[0]]
        ordered = sorted(eligible, key=lambda item: item.get("priority", 0), reverse=True)
        if len(ordered) > 1 and ordered[0].get("priority", 0) == ordered[1].get("priority", 0):
            raise ExecutionConflict("Priority tie: no explicit stable tie-break key is defined.")
        return [ordered[0]]

    def _dispatch_branches(
        self, event: Event, source: set[str], eligible: list[dict[str, Any]],
        unknown: list[dict[str, Any]], result: DispatchResult,
    ) -> DispatchResult:
        alternatives = list(eligible)
        for transition in unknown:
            alternatives.append(transition)
        include_no_transition = bool(unknown)
        branch_count = len(alternatives) + (1 if include_no_transition else 0)
        if branch_count > self.policy.get("max_branches", 64):
            result.outcome, result.failure_category = "rejected", "conflict"
            result.detail = "max_branches exceeded; no alternatives were discarded silently."
            return self._record(result)
        # A branch is a hypothesis, not an executed side effect. Runtime 0.1
        # therefore returns proposed successor configurations without committing.
        for transition in alternatives:
            try:
                target = self._target(transition, source)
            except DefinitionError as exc:
                result.outcome, result.failure_category, result.detail = "failed", "invariant", str(exc)
                return self._record(result)
            assumption = "guard_true" if transition not in unknown else "guard_unknown_assumed_true"
            transition_id = transition["transition_id"]
            branch_id = hashlib.sha256((self.instance_id + ":" + event.event_id + ":" + transition_id).encode()).hexdigest()[:24]
            result.branches.append({
                "branch_id": branch_id,
                "parent_branch_id": None,
                "transition_id": transition_id,
                "assumption": assumption,
                "target_configuration": sorted(target),
                "context_version": self.context_version,
                "actions_deferred": True,
            })
        if include_no_transition:
            branch_id = hashlib.sha256((self.instance_id + ":" + event.event_id + ":no-transition").encode()).hexdigest()[:24]
            result.branches.append({
                "branch_id": branch_id,
                "parent_branch_id": None,
                "transition_id": None,
                "assumption": "all_unknown_guards_false",
                "target_configuration": sorted(source),
                "context_version": self.context_version,
                "actions_deferred": True,
            })
        result.outcome = "branched"
        result.detail = "Alternative configurations recorded; no branch actions executed and no instance configuration committed."
        return self._record(result)

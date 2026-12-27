"""Reference event dispatcher for the bounded USMS execution profile.

Runtime 0.3 supports nested compound states, atomic disjoint-region macrosteps, and bounded eventless completion.
History, durable persistence, and external effects remain outside this in-memory engine profile.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from copy import deepcopy
from typing import Any, Callable, Mapping

from .errors import ActionExecutionError, DefinitionError, ExecutionConflict, GuardEvaluationError, MicrostepLimitExceeded
from .journal import InMemoryJournal
from .models import DispatchResult, Event, GuardResult

Guard = Callable[[Mapping[str, Any], Event], bool | None | GuardResult]
Action = Callable[[Mapping[str, Any], Event], Mapping[str, Any] | None]
Invariant = Callable[[set[str], Mapping[str, Any]], bool]


class MachineEngine:
    def __init__(
        self, definition: dict[str, Any], *, guards: Mapping[str, Guard] | None = None,
        actions: Mapping[str, Action] | None = None, invariants: Mapping[str, Invariant] | None = None,
        journal: Any | None = None, instance_id: str | None = None,
        initial_context: Mapping[str, Any] | None = None,
        verification_authorizer: Callable[[Mapping[str, Any], str, str], Mapping[str, Any]] | None = None,
        verification_attestation_verifier: Callable[[Mapping[str, Any], str], bool] | None = None,
    ) -> None:
        self.definition = deepcopy(definition)
        self.machine_id = definition.get("machine_id", "unnamed")
        self.machine_version = definition.get("machine_version", "0.0.0")
        self.instance_id = instance_id or str(uuid.uuid4())
        self.guards, self.actions, self.invariants = dict(guards or {}), dict(actions or {}), dict(invariants or {})
        self.journal = journal or InMemoryJournal()
        self.verification_authorizer = verification_authorizer
        self.verification_attestation_verifier = verification_attestation_verifier
        self.verification_profile_id = self.definition.get("verification_profile_id")
        self.verification_audience = self.definition.get("verification_audience")
        self.machine_definition_sha256 = hashlib.sha256(
            json.dumps(self.definition, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        if self.verification_profile_id is not None:
            if not isinstance(self.verification_profile_id, str) or not self.verification_profile_id.strip():
                raise DefinitionError("verification_profile_id must be a non-empty string")
            if not isinstance(self.verification_audience, str) or not self.verification_audience.strip():
                raise DefinitionError("protected machines require a non-empty verification_audience")
            if not callable(self.verification_authorizer):
                raise DefinitionError(
                    "This machine requires a verification profile but no verification_authorizer was configured."
                )
            if not callable(self.verification_attestation_verifier):
                raise DefinitionError(
                    "This machine requires a trusted verification_attestation_verifier."
                )
        self.context = deepcopy(dict(initial_context or {}))
        self.context_version = 0
        self._seen_event_ids: set[str] = set()
        self._validate_definition()
        self.configuration = self._initial_configuration()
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
        self.children: dict[str, list[str]] = {sid: [] for sid in self.states}
        for state in states:
            kind = state.get("state_type")
            if kind == "history":
                raise DefinitionError("History pseudostates are not supported by runtime 0.2b")
            if kind not in {"atomic", "final", "compound", "parallel"}:
                raise DefinitionError(f"Unsupported state type {kind!r} for state {state['state_id']!r}")
            if kind != "parallel" and (state.get("regions") or state.get("region_ids")):
                raise DefinitionError(f"Only parallel states may declare regions ({state['state_id']})")
            parent = state.get("parent_state_id")
            if parent:
                if parent not in self.states:
                    raise DefinitionError(f"State {state['state_id']} references missing parent {parent}")
                if self.states[parent].get("state_type") not in {"compound", "parallel"}:
                    raise DefinitionError(f"Parent {parent} must be compound or parallel")
                self.children[parent].append(state["state_id"])
        for sid, state in self.states.items():
            kind = state["state_type"]
            child_ids = self.children[sid]
            if kind == "compound":
                initial_child = state.get("initial_child_state_id")
                if not child_ids:
                    raise DefinitionError(f"Compound state {sid} must have at least one direct child")
                if initial_child not in child_ids:
                    raise DefinitionError(f"Compound state {sid} must name one direct initial child")
            elif kind == "parallel":
                regions = state.get("regions", [])
                if len(regions) < 2:
                    raise DefinitionError(f"Parallel state {sid} requires at least two regions")
                region_ids = [region.get("region_id") for region in regions]
                if any(not isinstance(region_id, str) or not region_id.strip() for region_id in region_ids):
                    raise DefinitionError(f"Parallel state {sid} requires non-empty region IDs")
                if len(region_ids) != len(set(region_ids)):
                    raise DefinitionError(f"Parallel state {sid} has duplicate region IDs")
                assigned: list[str] = []
                for region in regions:
                    members = region.get("state_ids", [])
                    initial = region.get("initial_state_id")
                    if not members or initial not in members:
                        raise DefinitionError(f"Region {region.get('region_id')} must have members and a valid initial state")
                    if len(members) != len(set(members)):
                        raise DefinitionError(f"Region {region.get('region_id')} has duplicate state IDs")
                    for member in members:
                        if member not in self.states or self.states[member].get("parent_state_id") != sid:
                            raise DefinitionError(f"Region member {member} must be a direct child of parallel state {sid}")
                    assigned.extend(members)
                if len(assigned) != len(set(assigned)) or set(assigned) != set(child_ids):
                    raise DefinitionError(f"Regions of parallel state {sid} must partition all direct children")
                if state.get("initial_child_state_id"):
                    raise DefinitionError(f"Parallel state {sid} uses region initial states, not initial_child_state_id")
            elif child_ids:
                raise DefinitionError(f"{kind} state {sid} cannot have children")
        self._validate_acyclic_hierarchy()
        roots = [sid for sid, state in self.states.items() if not state.get("parent_state_id")]
        initial_ids = d["initial_state_ids"]
        if len(initial_ids) != 1 or initial_ids[0] not in roots:
            raise DefinitionError("Runtime 0.2b requires exactly one root initial_state_id")
        self.root_state_id = initial_ids[0]
        if self.states[self.root_state_id]["state_type"] == "final":
            raise DefinitionError("The root initial state cannot be final")

        self.transitions = list(d["transitions"])
        transition_ids = [t["transition_id"] for t in self.transitions]
        if len(transition_ids) != len(set(transition_ids)):
            raise DefinitionError("Duplicate transition_id")
        self.policy = d["execution_policy"]
        self.mode = self.policy.get("selection_mode")
        if self.mode not in {"deterministic", "priority", "branching"}:
            raise DefinitionError(f"Unsupported selection_mode: {self.mode}")
        self.unknown_policy = self.policy.get("unknown_guard_policy", "block")
        if self.unknown_policy not in {"block", "defer", "branch", "fallback"}:
            raise DefinitionError(f"Unsupported unknown_guard_policy: {self.unknown_policy}")
        if self.unknown_policy == "branch" and self.mode != "branching":
            raise DefinitionError("unknown_guard_policy=branch requires selection_mode=branching")

        declared_guards = set(d.get("guard_ids", []))
        declared_actions = set(d.get("action_ids", []))
        action_specs = self._action_specs()
        if len(d.get("actions", [])) != len(action_specs):
            raise DefinitionError("Duplicate action_id in action definitions")
        if declared_actions != set(action_specs):
            raise DefinitionError(
                f"Action definitions must match action_ids; missing={sorted(declared_actions-set(action_specs))}, "
                f"extra={sorted(set(action_specs)-declared_actions)}"
            )
        for action_id, spec in action_specs.items():
            if spec.get("effect_class") not in {"pure", "context_write"}:
                raise DefinitionError(f"Runtime 0.2b refuses non-transactional action effect {spec.get('effect_class')!r} ({action_id})")
            if spec.get("category") not in {"internal", "informational"}:
                raise DefinitionError(f"Runtime 0.2b refuses action category {spec.get('category')!r} ({action_id})")

        for state in states:
            for action_id in state.get("entry_actions", []) + state.get("exit_actions", []):
                if action_id not in declared_actions or action_id not in self.actions:
                    raise DefinitionError(f"State {state['state_id']} references unregistered action {action_id!r}")
        for transition in self.transitions:
            sources, targets = transition["source_state_ids"], transition["target_state_ids"]
            if len(sources) != 1 or len(targets) != 1:
                raise DefinitionError("Runtime 0.2c requires exactly one source and one target per transition")
            for sid in sources + targets:
                if sid not in self.states:
                    raise DefinitionError(f"Transition {transition['transition_id']} references unknown state {sid}")
            source_id, target_id = sources[0], targets[0]
            if self.states[source_id]["state_type"] != "atomic":
                raise DefinitionError("Runtime 0.2c transitions must originate at an active atomic leaf")
            if self.states[target_id]["state_type"] == "final" and self.children[target_id]:
                raise DefinitionError(f"Final target {target_id} cannot have children")
            gid = transition.get("guard_id")
            if gid and (gid not in declared_guards or gid not in self.guards):
                raise DefinitionError(f"Guard {gid!r} is not both declared and registered")
            for aid in transition.get("action_ids", []):
                if aid not in declared_actions or aid not in self.actions:
                    raise DefinitionError(f"Action {aid!r} is not both declared and registered")
            if transition.get("trigger", {}).get("kind") not in {"event", "eventless"}:
                raise DefinitionError("Runtime 0.2c supports event-triggered or eventless transitions only")
        if self.unknown_policy == "fallback":
            fallback = self.policy.get("unknown_guard_fallback_transition_id")
            if fallback not in set(transition_ids):
                raise DefinitionError("fallback policy requires a registered fallback transition")

        self.has_eventless = any(t.get("trigger", {}).get("kind") == "eventless" for t in self.transitions)
        self.max_microsteps = self.policy.get("max_microsteps", 100)
        if not isinstance(self.max_microsteps, int) or isinstance(self.max_microsteps, bool) or self.max_microsteps < 1:
            raise DefinitionError("max_microsteps must be a positive integer")
        if self.has_eventless:
            if self.mode == "branching":
                raise DefinitionError("Runtime 0.2c does not combine eventless completion with branching hypotheses")
            if self.policy.get("processing_mode", "run_to_completion") != "run_to_completion":
                raise DefinitionError("Eventless transitions require processing_mode=run_to_completion")

    def _region_for_child(self, parallel_state_id: str, child_state_id: str) -> str:
        for region in self.states[parallel_state_id].get("regions", []):
            if child_state_id in region.get("state_ids", []):
                return region["region_id"]
        raise DefinitionError(f"State {child_state_id} is not assigned to a region of {parallel_state_id}")

    def _active_region(self, state_id: str) -> tuple[str, str] | None:
        path = self._path_to_root(state_id)
        for index in range(len(path) - 2, -1, -1):
            parallel_id = path[index]
            if self.states[parallel_id]["state_type"] == "parallel":
                return parallel_id, self._region_for_child(parallel_id, path[index + 1])
        return None

    def _validate_acyclic_hierarchy(self) -> None:
        for sid in self.states:
            seen: set[str] = set()
            current = sid
            while self.states[current].get("parent_state_id"):
                current = self.states[current]["parent_state_id"]
                if current in seen or current == sid:
                    raise DefinitionError(f"State hierarchy contains a cycle involving {sid}")
                seen.add(current)

    def _action_specs(self) -> dict[str, dict[str, Any]]:
        return {item["action_id"]: item for item in self.definition.get("actions", [])}

    def _path_to_root(self, state_id: str) -> list[str]:
        if state_id not in self.states:
            raise DefinitionError(f"Unknown state {state_id}")
        path: list[str] = []
        current: str | None = state_id
        while current is not None:
            path.append(current)
            current = self.states[current].get("parent_state_id")
        return list(reversed(path))

    def _expand_initial(self, state_id: str) -> list[str]:
        kind = self.states[state_id]["state_type"]
        if kind == "compound":
            return [state_id] + self._expand_initial(self.states[state_id]["initial_child_state_id"])
        if kind == "parallel":
            active = [state_id]
            for region in self.states[state_id]["regions"]:
                active.extend(self._expand_initial(region["initial_state_id"]))
            return active
        return [state_id]

    def _initial_configuration(self) -> set[str]:
        return set(self._expand_initial(self.root_state_id))

    def _validate_configuration(self, configuration: set[str]) -> None:
        if not configuration:
            raise DefinitionError("A runtime configuration cannot be empty")
        unknown = configuration - self.states.keys()
        if unknown:
            raise DefinitionError(f"Configuration contains unknown states: {sorted(unknown)}")
        roots = [sid for sid in configuration if not self.states[sid].get("parent_state_id")]
        if len(roots) != 1:
            raise DefinitionError("Configuration must contain exactly one active root state")
        for sid in configuration:
            parent = self.states[sid].get("parent_state_id")
            if parent and parent not in configuration:
                raise DefinitionError(f"Active child {sid} has inactive parent {parent}")
            kind = self.states[sid]["state_type"]
            if kind == "compound":
                active_children = [child for child in self.children[sid] if child in configuration]
                if len(active_children) != 1:
                    raise DefinitionError(f"Active compound state {sid} must have exactly one active direct child")
            elif kind == "parallel":
                for region in self.states[sid]["regions"]:
                    active_children = [child for child in region["state_ids"] if child in configuration]
                    if len(active_children) != 1:
                        raise DefinitionError(f"Active parallel state {sid} must have exactly one active child in region {region['region_id']}")
            elif any(child in configuration for child in self.children[sid]):
                raise DefinitionError(f"Leaf state {sid} cannot have active descendants")
        leaves = [sid for sid in configuration if self.states[sid]["state_type"] in {"atomic", "final"}]
        if not leaves:
            raise DefinitionError("Configuration must contain at least one active atomic/final leaf")

    def _target(self, transition: dict[str, Any], source: set[str]) -> set[str]:
        source_id = transition["source_state_ids"][0]
        target_id = transition["target_state_ids"][0]
        if source_id not in source:
            raise DefinitionError(f"Transition source {source_id} is not active")
        if self.states[source_id]["state_type"] not in {"atomic"}:
            raise DefinitionError("Only an active atomic leaf may be a transition source")
        source_path = self._path_to_root(source_id)
        target_path = self._path_to_root(target_id)
        source_parallel = [
            (index, sid) for index, sid in enumerate(source_path)
            if self.states[sid]["state_type"] == "parallel"
        ]
        if source_parallel:
            parallel_index, parallel_id = source_parallel[-1]
            if parallel_id not in target_path:
                raise DefinitionError("Runtime 0.2b does not yet support transitions that exit an active parallel state")
            target_parallel_index = target_path.index(parallel_id)
            if target_parallel_index + 1 >= len(target_path):
                raise DefinitionError("A regional transition must target a state within its active region")
            source_direct_child = source_path[parallel_index + 1]
            target_direct_child = target_path[target_parallel_index + 1]
            source_region = self._region_for_child(parallel_id, source_direct_child)
            target_region = self._region_for_child(parallel_id, target_direct_child)
            if source_region != target_region:
                raise DefinitionError("Runtime 0.2b regional transitions must remain within the same orthogonal region")
            target_branch = target_path[target_parallel_index + 1:-1] + self._expand_initial(target_id)
            target = (source - set(source_path[parallel_index + 1:])) | set(target_branch)
        else:
            if any(self.states[sid]["state_type"] == "parallel" for sid in target_path[:-1]):
                raise DefinitionError("Enter a parallel state by targeting its parent state so every region can initialize")
            target = set(target_path[:-1] + self._expand_initial(target_id))
        self._validate_configuration(target)
        return target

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

    def _guard(
        self, transition: dict[str, Any], event: Event,
        context: Mapping[str, Any] | None = None,
    ) -> GuardResult:
        guard_id = transition.get("guard_id")
        if not guard_id:
            return GuardResult(True)
        guard_context = self.context if context is None else context
        try:
            value = self.guards[guard_id](deepcopy(dict(guard_context)), deepcopy(event))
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

    def _record(self, result: DispatchResult) -> DispatchResult:
        self.journal.append(result.to_dict())
        return result

    def _run_actions(
        self, action_ids: list[str], event: Event, staged_context: dict[str, Any],
        result: DispatchResult, phase: str,
    ) -> None:
        specs = self._action_specs()
        for action_id in action_ids:
            try:
                patch = self.actions[action_id](deepcopy(staged_context), deepcopy(event))
            except Exception as exc:
                result.action_results.append({"action_id": action_id, "phase": phase, "outcome": "failed", "error": str(exc)})
                raise ActionExecutionError(f"Action {action_id!r} failed during {phase}: {exc}") from exc
            effect_class = specs[action_id]["effect_class"]
            if effect_class == "pure":
                if patch not in (None, {}):
                    raise ActionExecutionError(f"Pure action {action_id!r} returned a context patch")
            elif not isinstance(patch, Mapping):
                raise ActionExecutionError(f"Context-write action {action_id!r} must return a mapping patch")
            else:
                staged_context.update(deepcopy(dict(patch)))
            result.action_results.append({"action_id": action_id, "phase": phase, "outcome": "succeeded"})

    def _transition_action_plan(self, source: set[str], target: set[str], transition: dict[str, Any]) -> list[tuple[str, list[str]]]:
        exited = source - target
        entered = target - source
        depth = lambda sid: len(self._path_to_root(sid))
        plan: list[tuple[str, list[str]]] = []
        for sid in sorted(exited, key=lambda item: (-depth(item), item)):
            actions = self.states[sid].get("exit_actions", [])
            if actions:
                plan.append((f"exit:{sid}", list(actions)))
        if transition.get("action_ids"):
            plan.append(("transition", list(transition["action_ids"])))
        for sid in sorted(entered, key=lambda item: (depth(item), item)):
            actions = self.states[sid].get("entry_actions", [])
            if actions:
                plan.append((f"entry:{sid}", list(actions)))
        return plan

    def _select_for_regions(self, eligible: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Select one transition per independent active region, or one global transition."""
        grouped: dict[tuple[str, str] | None, list[dict[str, Any]]] = {}
        for transition in eligible:
            region = self._active_region(transition["source_state_ids"][0])
            grouped.setdefault(region, []).append(transition)
        if len(grouped) <= 1:
            return self._select(eligible)
        if None in grouped:
            raise ExecutionConflict("A global transition cannot be combined with region-local transitions.")
        parents = {region[0] for region in grouped if region is not None}
        if len(parents) != 1:
            raise ExecutionConflict("Enabled transitions belong to different active parallel parents.")
        parent_id = next(iter(parents))
        declared_order = {
            region["region_id"]: index
            for index, region in enumerate(self.states[parent_id]["regions"])
        }
        selected: list[dict[str, Any]] = []
        for region, candidates in sorted(
            grouped.items(), key=lambda item: declared_order[item[0][1]]
        ):
            selected.extend(self._select(candidates))
        if len({self._active_region(t["source_state_ids"][0]) for t in selected}) != len(selected):
            raise ExecutionConflict("At most one transition may be selected per active region.")
        return selected

    def _stage_transitions(
        self, transitions: list[dict[str, Any]], source: set[str], context: Mapping[str, Any],
        event: Event, result: DispatchResult,
    ) -> tuple[set[str], dict[str, Any]]:
        """Stage a compatible transition set and commit its effects as one macrostep."""
        if not transitions:
            return set(source), deepcopy(dict(context))
        regions = [self._active_region(t["source_state_ids"][0]) for t in transitions]
        if len(transitions) > 1:
            if any(region is None for region in regions):
                raise ExecutionConflict("Global and region-local transitions cannot form one joint macrostep.")
            if len({region[0] for region in regions}) != 1:
                raise ExecutionConflict("Joint transitions must belong to regions of the same active parallel parent.")
            if len(set(regions)) != len(regions):
                raise ExecutionConflict("More than one transition was selected for the same active region.")
            parent_id = regions[0][0]
            region_order = {
                item["region_id"]: index
                for index, item in enumerate(self.states[parent_id]["regions"])
            }
            transitions = [
                item for _, item in sorted(
                    zip(regions, transitions), key=lambda pair: region_order[pair[0][1]]
                )
            ]

        individual_targets = [self._target(transition, source) for transition in transitions]
        exits: set[str] = set()
        entries: set[str] = set()
        for target in individual_targets:
            local_exits, local_entries = source - target, target - source
            if exits.intersection(local_exits) or entries.intersection(local_entries):
                raise ExecutionConflict("Joint transitions have overlapping exit or entry sets.")
            if exits.intersection(local_entries) or entries.intersection(local_exits):
                raise ExecutionConflict("A joint transition enters a state another transition exits.")
            exits.update(local_exits)
            entries.update(local_entries)
        combined_target = (set(source) - exits) | entries
        self._validate_configuration(combined_target)
        result.invariant_results.extend(
            self._check_invariants(combined_target, context, "pre_action")
        )

        plans = [
            self._transition_action_plan(source, target, transition)
            for transition, target in zip(transitions, individual_targets)
        ]
        exit_items: list[tuple[int, str, int, list[str]]] = []
        transition_items: list[tuple[int, str, int, list[str]]] = []
        entry_items: list[tuple[int, str, int, list[str]]] = []
        for transition_index, plan in enumerate(plans):
            for phase, action_ids in plan:
                if phase.startswith("exit:"):
                    state_id = phase.split(":", 1)[1]
                    exit_items.append((-len(self._path_to_root(state_id)), state_id, transition_index, action_ids))
                elif phase == "transition":
                    transition_items.append((transition_index, phase, transition_index, action_ids))
                elif phase.startswith("entry:"):
                    state_id = phase.split(":", 1)[1]
                    entry_items.append((len(self._path_to_root(state_id)), state_id, transition_index, action_ids))
        exit_items.sort(key=lambda item: (item[0], item[1], item[2]))
        entry_items.sort(key=lambda item: (item[0], item[1], item[2]))
        ordered_actions = [
            (item[2], f"exit:{item[1]}", item[3]) for item in exit_items
        ] + [
            (item[0], item[1], item[3]) for item in transition_items
        ] + [
            (item[2], f"entry:{item[1]}", item[3]) for item in entry_items
        ]
        staged_context = deepcopy(dict(context))
        write_owners: dict[str, int] = {}
        for transition_index, phase, action_ids in ordered_actions:
            for action_id in action_ids:
                        try:
                            patch = self.actions[action_id](
                                deepcopy(staged_context), deepcopy(event)
                            )
                        except Exception as exc:
                            result.action_results.append({
                                "action_id": action_id, "phase": phase,
                                "outcome": "failed", "error": str(exc)
                            })
                            raise ActionExecutionError(
                                f"Action {action_id!r} failed during {phase}: {exc}"
                            ) from exc
                        effect_class = self._action_specs()[action_id]["effect_class"]
                        if effect_class == "pure":
                            if patch not in (None, {}):
                                raise ActionExecutionError(
                                    f"Pure action {action_id!r} returned a context patch"
                                )
                        elif not isinstance(patch, Mapping):
                            raise ActionExecutionError(
                                f"Context-write action {action_id!r} must return a mapping patch"
                            )
                        else:
                            patch_dict = deepcopy(dict(patch))
                            for key in patch_dict:
                                owner = write_owners.get(key)
                                if owner is not None and owner != transition_index:
                                    raise ExecutionConflict(
                                        f"Joint transitions both write context key {key!r}; "
                                        "declare a single coordinating transition or use distinct keys."
                                    )
                            staged_context.update(patch_dict)
                            for key in patch_dict:
                                write_owners[key] = transition_index
                        result.action_results.append({
                            "action_id": action_id, "phase": phase, "outcome": "succeeded"
                        })

        result.invariant_results.extend(
            self._check_invariants(combined_target, staged_context, "pre_commit")
        )
        return combined_target, staged_context

    def _stage_transition(
        self, transition: dict[str, Any], source: set[str], context: Mapping[str, Any],
        event: Event, result: DispatchResult,
    ) -> tuple[set[str], dict[str, Any]]:
        return self._stage_transitions([transition], source, context, event, result)

    def dispatch(self, event: Event) -> DispatchResult:
        before = sorted(self.configuration)
        if event.event_id in self._seen_event_ids:
            return self._record(DispatchResult(
                outcome="duplicate", instance_id=self.instance_id, event_id=event.event_id,
                source_configuration=before, target_configuration=before,
                detail="Duplicate event_id ignored by this runtime instance.",
                context_version_before=self.context_version, context_version_after=self.context_version,
            ))
        if self.verification_profile_id is not None:
            try:
                attestation = self.verification_authorizer(
                    deepcopy(self.definition), self.verification_profile_id,
                    self.machine_definition_sha256,
                )
                if not isinstance(attestation, Mapping):
                    raise ValueError("verification authorizer must return an attestation mapping")
                if self.verification_attestation_verifier(attestation, self.verification_audience) is not True:
                    raise ValueError("verification attestation signature, expiry, or audience is invalid")
                expected = {
                    "decision": "ALLOW",
                    "profile_id": self.verification_profile_id,
                    "machine_id": self.machine_id,
                    "machine_version": self.machine_version,
                    "machine_definition_sha256": self.machine_definition_sha256,
                    "audience": self.verification_audience,
                }
                mismatches = [key for key, value in expected.items() if attestation.get(key) != value]
                if mismatches:
                    raise ValueError("verification attestation mismatch: " + ", ".join(mismatches))
            except Exception as exc:
                blocked = DispatchResult(
                    outcome="rejected", instance_id=self.instance_id, event_id=event.event_id,
                    source_configuration=before, target_configuration=before,
                    failure_category="verification_gate",
                    detail="Protected dispatch blocked by verification gate: " + str(exc),
                    context_version_before=self.context_version,
                    context_version_after=self.context_version,
                )
                return self._record(blocked)
        self._seen_event_ids.add(event.event_id)
        working_configuration = set(self.configuration)
        working_context = deepcopy(self.context)
        transition_count = 0
        result = DispatchResult(
            outcome="rejected", instance_id=self.instance_id, event_id=event.event_id,
            source_configuration=before, context_version_before=self.context_version,
            context_version_after=self.context_version,
        )

        def evaluate(candidates: list[dict[str, Any]], evaluation_event: Event,
                     evaluation_context: Mapping[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
            eligible: list[dict[str, Any]] = []
            unknown: list[dict[str, Any]] = []
            for candidate in candidates:
                guard = self._guard(candidate, evaluation_event, evaluation_context)
                result.guard_results.append({
                    "guard_id": candidate.get("guard_id"),
                    "transition_id": candidate["transition_id"],
                    "result": "unknown" if guard.value is None else str(guard.value).lower(),
                    "reason": guard.reason,
                })
                if guard.value is True:
                    eligible.append(candidate)
                elif guard.value is None:
                    unknown.append(candidate)
            return eligible, unknown

        def ensure_region_compatibility(candidates: list[dict[str, Any]]) -> None:
            regions = {self._active_region(item["source_state_ids"][0]) for item in candidates}
            if len(regions) > 1:
                if None in regions or len({region[0] for region in regions if region is not None}) != 1:
                    raise ExecutionConflict(
                        "Enabled transitions cannot be jointly evaluated across unrelated transition domains."
                    )

        try:
            event_candidates = [
                transition for transition in self.transitions
                if transition["trigger"]["kind"] == "event"
                and transition["trigger"].get("event_type") == event.event_type
                and set(transition["source_state_ids"]).issubset(working_configuration)
            ]
            result.candidate_transition_ids.extend(t["transition_id"] for t in event_candidates)
            eligible, unknown = evaluate(event_candidates, event, working_context)

            if self.mode == "branching":
                branch_unknown = unknown if self.unknown_policy == "branch" else []
                if not eligible and not branch_unknown:
                    result.outcome = "deferred" if self.unknown_policy == "defer" and unknown else "rejected"
                    result.detail = "No transition eligible for this event."
                    return self._record(result)
                return self._dispatch_branches(event, working_configuration, eligible, branch_unknown, result)

            if self.unknown_policy == "fallback" and unknown:
                fallback_id = self.policy["unknown_guard_fallback_transition_id"]
                eligible = [t for t in event_candidates if t["transition_id"] == fallback_id]

            if not eligible and unknown:
                result.outcome = "deferred" if self.unknown_policy == "defer" else "rejected"
                result.failure_category = "guard_unknown"
                result.detail = "An event-triggered transition guard is unknown; the macrostep was not committed."
                result.target_configuration = before
                return self._record(result)

            if eligible:
                ensure_region_compatibility(eligible + unknown)
                if unknown and self.unknown_policy in {"block", "defer"}:
                    eligible_regions = {self._active_region(t["source_state_ids"][0]) for t in eligible}
                    unknown_regions = {self._active_region(t["source_state_ids"][0]) for t in unknown}
                    if unknown_regions - eligible_regions:
                        result.outcome = "deferred" if self.unknown_policy == "defer" else "rejected"
                        result.failure_category = "guard_unknown"
                        result.detail = "An unresolved guard in another active region prevents a partial multi-region commit."
                        result.target_configuration = before
                        return self._record(result)
                selected = self._select_for_regions(eligible)
                result.selected_transition_ids.extend(t["transition_id"] for t in selected)
                working_configuration, working_context = self._stage_transitions(
                    selected, working_configuration, working_context, event, result
                )
                transition_count += 1

            # Completion transitions run to stability before the next external event.
            while True:
                completion_candidates = [
                    transition for transition in self.transitions
                    if transition["trigger"]["kind"] == "eventless"
                    and set(transition["source_state_ids"]).issubset(working_configuration)
                ]
                if not completion_candidates:
                    break
                result.candidate_transition_ids.extend(t["transition_id"] for t in completion_candidates)
                completion_event = Event(
                    event_id=f"{event.event_id}:completion:{transition_count + 1}",
                    event_type="__completion__",
                    producer="usms.runtime",
                    correlation_id=event.correlation_id,
                    causation_id=event.event_id,
                )
                completion_eligible, completion_unknown = evaluate(
                    completion_candidates, completion_event, working_context
                )
                if self.unknown_policy == "fallback" and completion_unknown:
                    fallback_id = self.policy["unknown_guard_fallback_transition_id"]
                    completion_eligible = [
                        t for t in completion_candidates if t["transition_id"] == fallback_id
                    ]
                if not completion_eligible:
                    if completion_unknown:
                        result.outcome = "deferred" if self.unknown_policy == "defer" else "rejected"
                        result.failure_category = "guard_unknown"
                        result.detail = "An eventless transition guard is unknown; the entire macrostep was rolled back."
                        result.target_configuration = before
                        result.microstep_count = transition_count
                        return self._record(result)
                    break

                ensure_region_compatibility(completion_eligible + completion_unknown)
                if completion_unknown and self.unknown_policy in {"block", "defer"}:
                    eligible_regions = {self._active_region(t["source_state_ids"][0]) for t in completion_eligible}
                    unknown_regions = {self._active_region(t["source_state_ids"][0]) for t in completion_unknown}
                    if unknown_regions - eligible_regions:
                        result.outcome = "deferred" if self.unknown_policy == "defer" else "rejected"
                        result.failure_category = "guard_unknown"
                        result.detail = "An unresolved completion guard in another active region prevents a partial multi-region commit."
                        result.target_configuration = before
                        result.microstep_count = transition_count
                        return self._record(result)
                selected = self._select_for_regions(completion_eligible)
                if transition_count + 1 > self.max_microsteps:
                    raise MicrostepLimitExceeded(
                        f"Run-to-completion exceeded max_microsteps={self.max_microsteps}; macrostep rolled back."
                    )
                result.selected_transition_ids.extend(t["transition_id"] for t in selected)
                result.completion_transition_ids.extend(t["transition_id"] for t in selected)
                working_configuration, working_context = self._stage_transitions(
                    selected, working_configuration, working_context, completion_event, result
                )
                transition_count += 1

            result.microstep_count = transition_count
            result.target_configuration = sorted(working_configuration)
            if transition_count == 0:
                result.outcome = "rejected"
                result.detail = "No event-triggered or eventless transition was eligible."
                return self._record(result)

            # The complete macrostep is committed once, after completion reaches stability.
            self.configuration = working_configuration
            self.context = working_context
            self.context_version += 1
            result.outcome = "committed"
            result.context_version_after = self.context_version
            return self._record(result)

        except MicrostepLimitExceeded as exc:
            result.outcome, result.failure_category, result.detail = "failed", "microstep_limit", str(exc)
        except ExecutionConflict as exc:
            result.outcome, result.failure_category, result.detail = "rejected", "conflict", str(exc)
        except GuardEvaluationError as exc:
            result.outcome, result.failure_category, result.detail = "failed", "guard", str(exc)
        except (DefinitionError, ActionExecutionError) as exc:
            result.outcome, result.failure_category, result.detail = "failed", "invariant" if isinstance(exc, DefinitionError) else "action", str(exc)

        result.microstep_count = transition_count
        result.target_configuration = before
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
        alternatives = list(eligible) + list(unknown)
        include_no_transition = bool(unknown)
        branch_count = len(alternatives) + (1 if include_no_transition else 0)
        if branch_count > self.policy.get("max_branches", 64):
            result.outcome, result.failure_category = "rejected", "conflict"
            result.detail = "max_branches exceeded; no alternatives were discarded silently."
            return self._record(result)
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
                "branch_id": branch_id, "parent_branch_id": None, "transition_id": transition_id,
                "assumption": assumption, "target_configuration": sorted(target),
                "context_version": self.context_version, "actions_deferred": True,
            })
        if include_no_transition:
            branch_id = hashlib.sha256((self.instance_id + ":" + event.event_id + ":no-transition").encode()).hexdigest()[:24]
            result.branches.append({
                "branch_id": branch_id, "parent_branch_id": None, "transition_id": None,
                "assumption": "all_unknown_guards_false", "target_configuration": sorted(source),
                "context_version": self.context_version, "actions_deferred": True,
            })
        result.outcome = "branched"
        result.detail = "Alternative configurations recorded; no branch actions executed and no instance configuration committed."
        return self._record(result)

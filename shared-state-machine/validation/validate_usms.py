#!/usr/bin/env python3
"""Validate USMS JSON Schemas, examples, and cross-reference invariants."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "shared-state-machine"
SCHEMA_DIR = BASE / "schemas"
EXAMPLE_DIR = BASE / "examples"


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_schemas() -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    by_name: dict[str, dict[str, Any]] = {}
    by_id: dict[str, dict[str, Any]] = {}
    for path in sorted(SCHEMA_DIR.glob("*.schema.json")):
        schema = load_json(path)
        Draft202012Validator.check_schema(schema)
        by_name[path.name] = schema
        schema_id = schema.get("$id")
        if not schema_id:
            raise ValueError(f"Schema has no $id: {path}")
        if schema_id in by_id:
            raise ValueError(f"Duplicate schema $id: {schema_id}")
        by_id[schema_id] = schema
    return by_name, by_id


def validate_example(path: Path, schema: dict[str, Any], store: dict[str, dict[str, Any]]) -> list[str]:
    from jsonschema import RefResolver

    instance = load_json(path)
    resolver = RefResolver(base_uri=schema["$id"], referrer=schema, store=store)
    validator = Draft202012Validator(schema, resolver=resolver, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(instance), key=lambda error: list(error.absolute_path))
    return [
        f"{path.relative_to(ROOT)}: {list(error.absolute_path)}: {error.message}"
        for error in errors
    ]


def semantic_errors(machine: dict[str, Any], path: Path) -> list[str]:
    errors: list[str] = []
    prefix = str(path.relative_to(ROOT))
    states = machine.get("states", [])
    transitions = machine.get("transitions", [])
    state_ids = [state["state_id"] for state in states]
    if len(state_ids) != len(set(state_ids)):
        errors.append(f"{prefix}: duplicate state_id")
    state_by_id = {state["state_id"]: state for state in states}
    children: dict[str, list[str]] = {state_id: [] for state_id in state_by_id}

    for state in states:
        parent = state.get("parent_state_id")
        if parent:
            if parent not in state_by_id:
                errors.append(f"{prefix}: missing parent state {parent} for {state['state_id']}")
            else:
                children[parent].append(state["state_id"])
                if state_by_id[parent].get("state_type") not in {"compound", "parallel"}:
                    errors.append(f"{prefix}: parent {parent} must be compound or parallel")
        child = state.get("initial_child_state_id")
        if state.get("state_type") == "compound":
            if not children.get(state["state_id"]) and not any(s.get("parent_state_id") == state["state_id"] for s in states):
                errors.append(f"{prefix}: compound state {state['state_id']} has no direct children")
            if not child or child not in state_by_id or state_by_id[child].get("parent_state_id") != state["state_id"]:
                errors.append(f"{prefix}: compound state {state['state_id']} must name one direct initial child")
        elif child:
            errors.append(f"{prefix}: only compound states may declare initial_child_state_id ({state['state_id']})")

        kind = state.get("state_type")
        if kind in {"atomic", "final"} and any(s.get("parent_state_id") == state["state_id"] for s in states):
            errors.append(f"{prefix}: {kind} state {state['state_id']} cannot have children")

        regions = state.get("regions", [])
        if kind == "parallel":
            if len(regions) < 2:
                errors.append(f"{prefix}: parallel state {state['state_id']} requires at least two regions")
            region_ids = [r.get("region_id") for r in regions]
            if len(region_ids) != len(set(region_ids)):
                errors.append(f"{prefix}: parallel state {state['state_id']} has duplicate region IDs")
            assigned: list[str] = []
            for region in regions:
                members = region.get("state_ids", [])
                initial = region.get("initial_state_id")
                if not members:
                    errors.append(f"{prefix}: region {region.get('region_id')} has no member states")
                if initial not in members:
                    errors.append(f"{prefix}: region {region.get('region_id')} initial state must be one of its members")
                for member in members:
                    if member not in state_by_id:
                        errors.append(f"{prefix}: region {region.get('region_id')} references missing state {member}")
                    elif state_by_id[member].get("parent_state_id") != state["state_id"]:
                        errors.append(f"{prefix}: region member {member} must be a direct child of parallel state {state['state_id']}")
                assigned.extend(members)
            if len(assigned) != len(set(assigned)):
                errors.append(f"{prefix}: direct child state assigned to more than one region under {state['state_id']}")
            direct_children = {s["state_id"] for s in states if s.get("parent_state_id") == state["state_id"]}
            if set(assigned) != direct_children:
                errors.append(f"{prefix}: regions of {state['state_id']} must partition all direct child states")
        elif regions:
            errors.append(f"{prefix}: only parallel states may declare regions ({state['state_id']})")

    for initial_id in machine.get("initial_state_ids", []):
        if initial_id not in state_by_id:
            errors.append(f"{prefix}: initial state does not exist: {initial_id}")
        elif state_by_id[initial_id].get("parent_state_id"):
            errors.append(f"{prefix}: initial_state_ids must identify root states: {initial_id}")

    transition_ids = [item["transition_id"] for item in transitions]
    if len(transition_ids) != len(set(transition_ids)):
        errors.append(f"{prefix}: duplicate transition_id")

    known_guards = set(machine.get("guard_ids", []))
    known_actions = set(machine.get("action_ids", []))
    action_definitions = machine.get("actions", [])
    action_definition_ids = [item.get("action_id") for item in action_definitions]
    if len(action_definition_ids) != len(set(action_definition_ids)):
        errors.append(f"{prefix}: duplicate action definition IDs")
    if set(action_definition_ids) != known_actions:
        errors.append(f"{prefix}: action definitions must exactly match action_ids")
    for transition in transitions:
        for state_id in transition["source_state_ids"] + transition["target_state_ids"]:
            if state_id not in state_by_id:
                errors.append(f"{prefix}: transition {transition['transition_id']} references missing state {state_id}")
        for source_id in transition["source_state_ids"]:
            if source_id in state_by_id and state_by_id[source_id].get("state_type") == "final":
                errors.append(f"{prefix}: final state {source_id} cannot be a transition source")
        guard_id = transition.get("guard_id")
        if guard_id and guard_id not in known_guards:
            errors.append(f"{prefix}: transition {transition['transition_id']} references undeclared guard {guard_id}")
        for action_id in transition.get("action_ids", []):
            if action_id not in known_actions:
                errors.append(f"{prefix}: transition {transition['transition_id']} references undeclared action {action_id}")

    policy = machine.get("execution_policy", {})
    if policy.get("unknown_guard_policy") == "fallback":
        fallback = policy.get("unknown_guard_fallback_transition_id")
        if not fallback or fallback not in set(transition_ids):
            errors.append(f"{prefix}: fallback unknown-guard policy requires a valid fallback transition")
    if policy.get("selection_mode") == "branching" and not policy.get("max_branches"):
        errors.append(f"{prefix}: branching machines must declare max_branches")

    # Detect parent cycles independently of schema validity.
    for state_id in state_by_id:
        seen: set[str] = set()
        current = state_id
        while current in state_by_id and state_by_id[current].get("parent_state_id"):
            current = state_by_id[current]["parent_state_id"]
            if current in seen or current == state_id:
                errors.append(f"{prefix}: state hierarchy contains a cycle involving {state_id}")
                break
            seen.add(current)
    return errors


def main() -> int:
    errors: list[str] = []
    try:
        schemas_by_name, schemas_by_id = load_schemas()
    except (OSError, json.JSONDecodeError, SchemaError, ValueError) as exc:
        print(f"Schema loading failed: {exc}", file=sys.stderr)
        return 1

    required = {
        "common.schema.json", "machine.schema.json", "state.schema.json",
        "transition.schema.json", "event.schema.json", "command.schema.json",
        "guard.schema.json", "action.schema.json", "invariant.schema.json",
        "execution.schema.json", "provenance.schema.json", "region.schema.json",
    }
    missing = required - set(schemas_by_name)
    if missing:
        errors.append(f"Missing required schemas: {sorted(missing)}")

    machine_schema = schemas_by_name.get("machine.schema.json")
    if machine_schema:
        for path in sorted(EXAMPLE_DIR.glob("*.machine.json")):
            try:
                instance = load_json(path)
                errors.extend(validate_example(path, machine_schema, schemas_by_id))
                errors.extend(semantic_errors(instance, path))
            except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
                errors.append(f"{path.relative_to(ROOT)}: {exc}")

    if errors:
        print("USMS validation FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"USMS validation PASSED: {len(schemas_by_name)} schemas and {len(list(EXAMPLE_DIR.glob('*.machine.json')))} machine examples.")
    print("Note: this checks schema validity and selected cross-reference invariants; it is not a runtime conformance test.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

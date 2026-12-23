"""Facade composing intake, generation, validation, simulation, views, and registry."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .generator import build_definition
from .registry import WorkflowRegistry
from .simulator import enumerate_paths
from .tracker import tracker_projection
from .validator import validate_definition


class WorkflowFramework:
    def __init__(self, registry_path: str | Path | None = None):
        self.registry = WorkflowRegistry(registry_path) if registry_path is not None else None

    def generate(self, requirements_register: dict[str, Any], **options: Any) -> dict[str, Any]:
        return build_definition(requirements_register, **options)

    def validate(self, definition: dict[str, Any]) -> dict[str, Any]:
        return validate_definition(definition)

    def simulate(self, definition: dict[str, Any], *, max_paths: int = 100, max_depth: int = 100) -> dict[str, Any]:
        return enumerate_paths(definition, max_paths=max_paths, max_depth=max_depth)

    def tracker(self, definition: dict[str, Any]) -> dict[str, Any]:
        return tracker_projection(definition)

    def register(self, definition: dict[str, Any], approval: dict[str, Any]) -> dict[str, Any]:
        if self.registry is None:
            raise RuntimeError("Configure registry_path before registering definitions.")
        return self.registry.register(definition, approval)

    def registered(self, workflow_id: str | None = None) -> list[dict[str, Any]]:
        if self.registry is None:
            raise RuntimeError("Configure registry_path before listing registered definitions.")
        return self.registry.list_definitions(workflow_id)

    def retrieve(self, workflow_id: str, version: str | None = None) -> dict[str, Any]:
        if self.registry is None:
            raise RuntimeError("Configure registry_path before retrieving definitions.")
        return self.registry.get(workflow_id, version)

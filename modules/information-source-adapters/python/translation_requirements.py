"""Requirement-to-test compilation for storage translation workflows.

The taxonomy is intentionally conservative. Unmapped properties are surfaced
for human classification; they are never silently omitted from the test plan.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class RequirementCompilationError(ValueError):
    pass


class RequirementKind(str, Enum):
    PRESERVE = "PRESERVE"
    OPERATION = "OPERATION"
    PHYSICAL_IDENTITY = "PHYSICAL_IDENTITY"


PROPERTY_DIMENSIONS = {
    "exact_bytes": frozenset({"byte"}),
    "file_content_bytes": frozenset({"byte"}),
    "object_bytes": frozenset({"byte"}),
    "cryptographic_digest_match": frozenset({"byte"}),
    "directory_hierarchy": frozenset({"structural"}),
    "hard_links": frozenset({"structural", "operational"}),
    "symbolic_links": frozenset({"structural", "operational"}),
    "alternate_streams": frozenset({"structural", "semantic"}),
    "extended_attributes": frozenset({"structural", "semantic"}),
    "database_constraints": frozenset({"schema", "operational"}),
    "primary_keys": frozenset({"schema", "semantic"}),
    "foreign_keys": frozenset({"schema", "semantic"}),
    "indexes": frozenset({"schema", "operational"}),
    "nullability": frozenset({"schema", "semantic"}),
    "data_types": frozenset({"schema", "semantic"}),
    "acl_permissions": frozenset({"schema", "operational"}),
    "units": frozenset({"semantic"}),
    "coordinate_reference_system": frozenset({"schema", "semantic"}),
    "temporal_semantics": frozenset({"semantic"}),
    "missingness_semantics": frozenset({"semantic"}),
    "entity_identity": frozenset({"semantic"}),
    "graph_identity": frozenset({"structural", "semantic"}),
    "dimension_scales": frozenset({"structural", "schema", "semantic"}),
    "snapshot_history": frozenset({"structural", "operational"}),
    "transaction_semantics": frozenset({"operational", "semantic"}),
}

OPERATION_TESTS = {
    "backup_restore": "test_backup_restore",
    "transaction_rollback": "test_transaction_rollback",
    "concurrent_update": "test_concurrent_update",
    "atomic_rename": "test_atomic_rename",
    "locking": "test_locking",
    "permission_enforcement": "test_permission_enforcement",
    "snapshot_restore": "test_snapshot_restore",
}


@dataclass(frozen=True)
class Requirement:
    requirement_id: str
    kind: RequirementKind
    property_id: str
    rationale: str
    explicit_dimensions: frozenset[str] = frozenset()

    def __post_init__(self):
        if not self.requirement_id.strip() or not self.property_id.strip() or not self.rationale.strip():
            raise RequirementCompilationError("requirement id, property, and rationale are required")
        allowed = {"physical", "byte", "structural", "schema", "semantic", "operational"}
        if not self.explicit_dimensions <= allowed:
            raise RequirementCompilationError("requirement contains an unknown equivalence dimension")


@dataclass(frozen=True)
class CompiledRequirements:
    required_properties: frozenset[str]
    required_dimensions: frozenset[str]
    required_operations: tuple[str, ...]
    test_plan: tuple[tuple[str, tuple[str, ...]], ...]
    unresolved_requirement_ids: tuple[str, ...]
    ready_for_assessment: bool


def compile_requirements(requirements: Iterable[Requirement]) -> CompiledRequirements:
    items = tuple(requirements)
    if not items:
        raise RequirementCompilationError("at least one explicit requirement is required")
    ids = [item.requirement_id for item in items]
    if len(ids) != len(set(ids)):
        raise RequirementCompilationError("requirement IDs must be unique")

    properties, dimensions, operations, unresolved = set(), set(), set(), []
    for item in items:
        if item.kind == RequirementKind.PHYSICAL_IDENTITY:
            properties.add("same_physical_scope_and_identity")
            dimensions.add("physical")
        elif item.kind == RequirementKind.OPERATION:
            operation = item.property_id
            if operation not in OPERATION_TESTS:
                unresolved.append(item.requirement_id)
            else:
                operations.add(operation)
                dimensions.add("operational")
        else:
            properties.add(item.property_id)
            mapped = item.explicit_dimensions or PROPERTY_DIMENSIONS.get(item.property_id)
            if mapped is None:
                unresolved.append(item.requirement_id)
            else:
                dimensions.update(mapped)

    tests = []
    for dimension in ("physical", "byte", "structural", "schema", "semantic", "operational"):
        if dimension not in dimensions:
            continue
        if dimension == "operational":
            dimension_tests = tuple(OPERATION_TESTS[op] for op in sorted(operations))
            if not dimension_tests:
                dimension_tests = ("test_named_operational_invariants",)
        else:
            dimension_tests = (f"test_{dimension}_equivalence_for_declared_scope",)
        tests.append((dimension, dimension_tests))

    return CompiledRequirements(
        frozenset(properties), frozenset(dimensions), tuple(sorted(operations)),
        tuple(tests), tuple(sorted(unresolved)), not unresolved)

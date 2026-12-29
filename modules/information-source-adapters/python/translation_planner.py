"""Non-executing compatibility assessment for storage translations.

Profiles are declared knowledge, not universal guarantees. Unknown capabilities
remain unknown; technology names alone never establish compatibility.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class PlanStatus(str, Enum):
    READY = "READY"
    CONDITIONAL = "CONDITIONAL"
    NEEDS_EVIDENCE = "NEEDS_EVIDENCE"
    BLOCKED = "BLOCKED"


class ImplementationStatus(str, Enum):
    IMPLEMENTED = "IMPLEMENTED"
    PLANNED = "PLANNED"
    UNSUPPORTED = "UNSUPPORTED"


class TranslationPlanningError(ValueError):
    pass


EQUIVALENCE_DIMENSIONS = (
    "physical", "byte", "structural", "schema", "semantic", "operational"
)

DEFAULT_TESTS = {
    "physical": ("verify_physical_identity_and_scope",),
    "byte": ("compare_digest_same_declared_byte_scope",),
    "structural": ("compare_versioned_parsed_structure",),
    "schema": ("compare_types_constraints_keys_units_and_nullability",),
    "semantic": ("validate_domain_mappings_units_identity_and_missingness",),
    "operational": ("run_only_named_operations_under_declared_preconditions",),
}


@dataclass(frozen=True)
class TechnologyProfile:
    technology_id: str
    layer: str
    family: str
    version: str | None = None
    configuration_ref: str | None = None

    def __post_init__(self):
        if not self.technology_id.strip() or not self.layer.strip() or not self.family.strip():
            raise TranslationPlanningError("technology id, layer, and family are required")


@dataclass(frozen=True)
class TranslationRoute:
    route_id: str
    source_id: str
    target_id: str
    implementation_status: ImplementationStatus
    preserves: frozenset[str] = frozenset()
    loses: frozenset[str] = frozenset()
    unknown: frozenset[str] = frozenset()
    assumptions: tuple[str, ...] = ()
    prerequisites: tuple[str, ...] = ()
    evidence_refs: tuple[str, ...] = ()
    tested_dimensions: frozenset[str] = frozenset()
    tested_operations: tuple[str, ...] = ()

    def __post_init__(self):
        if not self.route_id.strip() or not self.source_id.strip() or not self.target_id.strip():
            raise TranslationPlanningError("route id and endpoint ids are required")
        if self.preserves & self.loses or self.preserves & self.unknown or self.loses & self.unknown:
            raise TranslationPlanningError("a property cannot be both preserved, lost, and/or unknown")
        if not self.tested_dimensions <= set(EQUIVALENCE_DIMENSIONS):
            raise TranslationPlanningError("unknown equivalence test dimension")


@dataclass(frozen=True)
class TranslationRequest:
    source: TechnologyProfile
    target: TechnologyProfile
    purpose: str
    scope: str
    required_properties: frozenset[str]
    required_dimensions: frozenset[str] = frozenset()
    required_operations: tuple[str, ...] = ()
    allow_conditional: bool = False

    def __post_init__(self):
        if not self.purpose.strip() or not self.scope.strip():
            raise TranslationPlanningError("explicit purpose and scope are required")
        if not self.required_dimensions <= set(EQUIVALENCE_DIMENSIONS):
            raise TranslationPlanningError("unknown required equivalence dimension")


@dataclass(frozen=True)
class TranslationPlan:
    status: PlanStatus
    route_id: str | None
    source_id: str
    target_id: str
    purpose: str
    scope: str
    reasons: tuple[str, ...]
    preserved_properties: tuple[str, ...]
    loss_risks: tuple[str, ...]
    unresolved_properties: tuple[str, ...]
    prerequisites: tuple[str, ...]
    test_plan: tuple[tuple[str, tuple[str, ...]], ...]
    execution_performed: bool = False


def _test_plan(request: TranslationRequest):
    dimensions = request.required_dimensions or frozenset(EQUIVALENCE_DIMENSIONS)
    rows = []
    for dimension in EQUIVALENCE_DIMENSIONS:
        if dimension not in dimensions:
            continue
        tests = DEFAULT_TESTS[dimension]
        if dimension == "operational" and request.required_operations:
            tests = tuple(f"test_operation:{op}" for op in request.required_operations)
        rows.append((dimension, tests))
    return tuple(rows)


def plan_translation(request: TranslationRequest,
                     routes: Iterable[TranslationRoute]) -> TranslationPlan:
    """Assess a declared direct route. Never invokes a converter or connector."""
    matches = [r for r in routes
               if r.source_id == request.source.technology_id
               and r.target_id == request.target.technology_id]
    if len(matches) > 1:
        raise TranslationPlanningError("multiple direct routes require explicit route selection")
    if not matches:
        return TranslationPlan(
            PlanStatus.BLOCKED, None, request.source.technology_id,
            request.target.technology_id, request.purpose, request.scope,
            ("no declared direct translation route",), (), (), 
            tuple(sorted(request.required_properties)), (),
            _test_plan(request), False)

    route = matches[0]
    reasons = []
    loss = sorted(request.required_properties & route.loses)
    unknown = sorted(request.required_properties & route.unknown)
    absent = sorted(request.required_properties - route.preserves - route.loses - route.unknown)
    unresolved = sorted(set(unknown + absent))
    if route.implementation_status != ImplementationStatus.IMPLEMENTED:
        reasons.append(f"route implementation is {route.implementation_status.value.lower()}")
    if loss:
        reasons.append("required properties are declared lost")
    if unresolved:
        reasons.append("required properties lack preservation evidence")
    if request.source.version is None or request.target.version is None:
        reasons.append("source and target versions must be established")
    if not request.source.configuration_ref or not request.target.configuration_ref:
        reasons.append("source and target configurations are not fully identified")
    if not route.evidence_refs:
        reasons.append("route has no supporting evidence references")
    missing_dimensions = sorted(request.required_dimensions - route.tested_dimensions)
    if missing_dimensions:
        reasons.append("required equivalence dimensions are untested: " + ", ".join(missing_dimensions))
    if "operational" in request.required_dimensions:
        missing_ops = sorted(set(request.required_operations) - set(route.tested_operations))
        if missing_ops:
            reasons.append("required operations are untested: " + ", ".join(missing_ops))

    if loss or route.implementation_status == ImplementationStatus.UNSUPPORTED:
        status = PlanStatus.BLOCKED
    elif route.implementation_status == ImplementationStatus.PLANNED:
        status = PlanStatus.NEEDS_EVIDENCE
    elif unresolved or missing_dimensions or (request.source.version is None or request.target.version is None) or not route.evidence_refs:
        status = PlanStatus.NEEDS_EVIDENCE
    elif not request.source.configuration_ref or not request.target.configuration_ref:
        status = PlanStatus.CONDITIONAL
    elif route.assumptions or route.prerequisites:
        status = PlanStatus.CONDITIONAL
    else:
        status = PlanStatus.READY

    if status == PlanStatus.CONDITIONAL and not request.allow_conditional:
        reasons.append("conditional route is not permitted by this request")

    return TranslationPlan(
        status, route.route_id, request.source.technology_id,
        request.target.technology_id, request.purpose, request.scope,
        tuple(reasons), tuple(sorted(request.required_properties & route.preserves)),
        tuple(loss), tuple(unresolved), route.prerequisites,
        _test_plan(request), False)

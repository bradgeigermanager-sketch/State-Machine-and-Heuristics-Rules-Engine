"""Schema registry and conversion-risk assessment primitives."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class ConversionClass(str, Enum):
    LOSSLESS = "LOSSLESS"
    CONDITIONALLY_LOSSLESS = "CONDITIONALLY_LOSSLESS"
    LOSSY = "LOSSY"
    UNSUPPORTED = "UNSUPPORTED"


@dataclass(frozen=True)
class SchemaField:
    name: str
    data_type: str
    required: bool = False
    nullable: bool = True
    semantic_role: str = ""
    unit: str | None = None
    def __post_init__(self):
        if not self.name.strip() or not self.data_type.strip():
            raise ValueError("field name and type are required")


@dataclass(frozen=True)
class SchemaDescriptor:
    schema_id: str
    version: str
    media_type: str
    fields: tuple[SchemaField, ...]
    schema_uri: str | None = None
    fingerprint: str | None = None
    compatibility_policy: str = "BACKWARD"
    unknown_field_policy: str = "UNKNOWN"
    status: str = "DRAFT"
    def __post_init__(self):
        if not self.schema_id.strip() or not self.version.strip() or not self.media_type.strip():
            raise ValueError("schema_id, version, and media_type are required")
        if len({f.name for f in self.fields}) != len(self.fields):
            raise ValueError("field names must be unique")
        if self.compatibility_policy not in {"BACKWARD", "FORWARD", "FULL", "NONE"}:
            raise ValueError("invalid compatibility policy")
        if self.unknown_field_policy not in {"UNKNOWN", "IGNORE", "PRESERVE", "REJECT"}:
            raise ValueError("invalid unknown_field_policy")


class SchemaRegistry:
    """Immutable-by-version registry; updates require a new version."""
    def __init__(self, schemas: Iterable[SchemaDescriptor] = ()):
        self._schemas = {}
        for schema in schemas:
            self.register(schema)
    def register(self, schema: SchemaDescriptor):
        key = (schema.schema_id, schema.version)
        if key in self._schemas:
            raise ValueError(f"schema version already registered: {key}")
        self._schemas[key] = schema
    def get(self, schema_id: str, version: str):
        return self._schemas.get((schema_id, version))
    def versions(self, schema_id: str):
        return tuple(sorted(v for sid, v in self._schemas if sid == schema_id))


@dataclass(frozen=True)
class SchemaChange:
    field_name: str
    change: str
    compatible_backward: bool
    compatible_forward: bool
    reason: str


@dataclass(frozen=True)
class SchemaComparison:
    schema_id: str
    old_version: str
    new_version: str
    changes: tuple[SchemaChange, ...]
    @property
    def backward_compatible(self):
        return all(c.compatible_backward for c in self.changes)
    @property
    def forward_compatible(self):
        return all(c.compatible_forward for c in self.changes)
    @property
    def fully_compatible(self):
        return self.backward_compatible and self.forward_compatible


def compare_schemas(old: SchemaDescriptor, new: SchemaDescriptor) -> SchemaComparison:
    if old.schema_id != new.schema_id:
        raise ValueError("schemas must share schema_id")
    before, after = ({f.name: f for f in old.fields}, {f.name: f for f in new.fields})
    changes = []
    for name in sorted(before.keys() | after.keys()):
        a, b = before.get(name), after.get(name)
        if a is None:
            old_accepts_unknown = old.unknown_field_policy in {"IGNORE", "PRESERVE"}
            changes.append(SchemaChange(name, "ADDED", not b.required, old_accepts_unknown,
                                        "backward compatibility requires optionality; forward compatibility requires old-reader unknown-field tolerance"))
        elif b is None:
            new_accepts_unknown = new.unknown_field_policy in {"IGNORE", "PRESERVE"}
            changes.append(SchemaChange(name, "REMOVED", new_accepts_unknown, not a.required,
                                        "new-reader tolerance and old-reader requiredness determine direction"))
        elif a != b:
            ok = (a.data_type == b.data_type and a.nullable == b.nullable
                  and a.unit == b.unit and a.semantic_role == b.semantic_role)
            changes.append(SchemaChange(name, "MODIFIED", ok, ok,
                                        "type, nullability, unit, or semantic role changed"))
    return SchemaComparison(old.schema_id, old.version, new.version, tuple(changes))


@dataclass(frozen=True)
class ConversionProfile:
    profile_id: str
    media_type: str
    preserves: frozenset[str]
    may_preserve: frozenset[str] = frozenset()
    destroys: frozenset[str] = frozenset()
    assumptions: tuple[str, ...] = ()
    supported: bool = True


@dataclass(frozen=True)
class ConversionAssessment:
    conversion_class: ConversionClass
    preserved: tuple[str, ...]
    conditional: tuple[str, ...]
    lost: tuple[str, ...]
    assumptions: tuple[str, ...]
    missing: tuple[str, ...]
    rationale: tuple[str, ...]


def assess_conversion(source: ConversionProfile, target: ConversionProfile,
                      required_semantics: Iterable[str] = ()) -> ConversionAssessment:
    required = frozenset(required_semantics)
    if not source.supported or not target.supported:
        return ConversionAssessment(ConversionClass.UNSUPPORTED, (), (), (), (),
                                    tuple(sorted(required)), ("unsupported profile",))
    preserved = source.preserves & target.preserves
    conditional = ((source.preserves & target.may_preserve)
                   | (source.may_preserve & target.preserves))
    lost = (source.destroys | target.destroys) & required
    missing = required - preserved - conditional - lost
    assumptions = tuple(dict.fromkeys(source.assumptions + target.assumptions))
    if lost:
        kind, why = ConversionClass.LOSSY, ("required semantics are explicitly destroyed",)
    elif missing:
        kind, why = ConversionClass.UNSUPPORTED, ("no declared preservation path for required semantics",)
    elif conditional or assumptions:
        kind, why = ConversionClass.CONDITIONALLY_LOSSLESS, ("validation or assumptions are required",)
    else:
        kind, why = ConversionClass.LOSSLESS, ("all required semantics have an explicit preservation path",)
    return ConversionAssessment(kind, tuple(sorted(preserved)), tuple(sorted(conditional)),
                                tuple(sorted(lost)), assumptions, tuple(sorted(missing)), why)


def require_conversion_approval(assessment: ConversionAssessment,
                                approved_classes: frozenset[ConversionClass]) -> bool:
    """Policy check only; does not execute or authorize a converter."""
    return assessment.conversion_class in approved_classes

"""Evidence-aware equivalence claims for storage translations.

This module evaluates declared evidence only. It does not inspect devices,
parse database files, or infer equivalence from technology names.
"""
from dataclasses import dataclass
from enum import Enum

class EquivalenceKind(str, Enum):
    PHYSICAL = "physical"
    BYTE = "byte"
    STRUCTURAL = "structural"
    SCHEMA = "schema"
    SEMANTIC = "semantic"
    OPERATIONAL = "operational"

class ClaimStatus(str, Enum):
    PROVEN = "PROVEN"
    CONDITIONAL = "CONDITIONAL"
    NOT_ESTABLISHED = "NOT_ESTABLISHED"
    CONTRADICTED = "CONTRADICTED"

class EquivalenceValidationError(ValueError):
    pass

@dataclass(frozen=True)
class EquivalenceClaim:
    kind: EquivalenceKind
    status: ClaimStatus
    scope: str
    method: str
    evidence_refs: tuple[str, ...] = ()
    assumptions: tuple[str, ...] = ()
    preserved_properties: tuple[str, ...] = ()
    omitted_properties: tuple[str, ...] = ()
    tested_operations: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()

    def __post_init__(self):
        if not self.scope.strip() or not self.method.strip():
            raise EquivalenceValidationError("scope and method are required")
        if self.status == ClaimStatus.PROVEN and not self.evidence_refs:
            raise EquivalenceValidationError("PROVEN requires evidence references")
        if self.status == ClaimStatus.CONDITIONAL and not self.assumptions:
            raise EquivalenceValidationError("CONDITIONAL requires explicit assumptions")
        if self.kind == EquivalenceKind.OPERATIONAL and self.status == ClaimStatus.PROVEN:
            if not self.tested_operations:
                raise EquivalenceValidationError("operational proof requires tested operations")
        if self.kind == EquivalenceKind.BYTE and self.status == ClaimStatus.PROVEN:
            if "cryptographic_digest_match" not in self.preserved_properties:
                raise EquivalenceValidationError("byte proof requires a declared digest match")
        if self.kind == EquivalenceKind.PHYSICAL and self.status == ClaimStatus.PROVEN:
            if "same_physical_scope_and_identity" not in self.preserved_properties:
                raise EquivalenceValidationError("physical proof requires same physical scope and identity")

@dataclass(frozen=True)
class TranslationRecord:
    source_layer: str
    target_layer: str
    method_id: str
    method_version: str
    reversibility: str
    assumptions: tuple[str, ...] = ()
    preserved_properties: tuple[str, ...] = ()
    omitted_properties: tuple[str, ...] = ()
    evidence_refs: tuple[str, ...] = ()

    def __post_init__(self):
        allowed = {"semantic", "serialization", "database", "filesystem",
                   "block_device", "media", "transport", "memory"}
        if self.source_layer not in allowed or self.target_layer not in allowed:
            raise EquivalenceValidationError("unknown translation layer")
        if not self.method_id.strip() or not self.method_version.strip():
            raise EquivalenceValidationError("translation method and version are required")
        if self.reversibility not in {"bijective", "conditional", "lossy", "unknown"}:
            raise EquivalenceValidationError("invalid reversibility classification")
        if self.reversibility == "bijective" and self.omitted_properties:
            raise EquivalenceValidationError("bijective translation cannot declare omitted properties")

def assess_claim_set(claims):
    """Validate claims; never promote one equivalence dimension into another."""
    seen = set()
    for claim in claims:
        if claim.kind in seen:
            raise EquivalenceValidationError(f"duplicate equivalence claim: {claim.kind.value}")
        seen.add(claim.kind)
    return tuple(claims)

def can_assert_all_dimensions(claims):
    """True only when all six independent dimensions have PROVEN claims."""
    indexed = {claim.kind: claim for claim in claims}
    return all(kind in indexed and indexed[kind].status == ClaimStatus.PROVEN
               for kind in EquivalenceKind)

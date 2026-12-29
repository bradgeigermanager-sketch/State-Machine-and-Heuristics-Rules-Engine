"""Evaluate reusable source acquisition and preservation packages."""
from dataclasses import dataclass
from enum import Enum

class ArtifactKind(str, Enum):
    ORIGINAL = "ORIGINAL"
    FAITHFUL_COPY = "FAITHFUL_COPY"
    EXTRACTED_TEXT = "EXTRACTED_TEXT"
    STRUCTURED_EXTRACTION = "STRUCTURED_EXTRACTION"
    SUMMARY = "SUMMARY"
    ANNOTATION = "ANNOTATION"

@dataclass(frozen=True)
class ExistingArtifact:
    source_id: str
    version: str
    content_hash: str
    verified: bool
    verification_scope: tuple[str, ...] = ()
    covered_segments: tuple[str, ...] = ()
    authorized_purposes: tuple[str, ...] = ()
    current: bool = True
    artifact_kind: ArtifactKind = ArtifactKind.ORIGINAL
    source_locator_map_present: bool = False
    limitations_recorded: bool = True

@dataclass(frozen=True)
class AcquisitionRequest:
    source_id: str
    version: str
    purpose: str
    required_segments: tuple[str, ...] = ()
    required_checks: tuple[str, ...] = ("identity", "integrity", "provenance")
    copying_permitted: bool = True
    access_authorized: bool = True
    existing: ExistingArtifact | None = None
    capture_context: bool = True

@dataclass(frozen=True)
class AcquisitionDecision:
    action: str
    reusable: bool
    missing_segments: tuple[str, ...] = ()
    reason: str = ()

def evaluate_acquisition(request: AcquisitionRequest) -> AcquisitionDecision:
    if not request.access_authorized:
        return AcquisitionDecision("DENY_ACCESS", False, reason=("Access is not authorized.",))
    existing = request.existing
    if existing is None:
        return AcquisitionDecision(
            "RETRIEVE_AND_VERIFY" if request.copying_permitted else "RETRIEVE_WITHOUT_COPY",
            False, request.required_segments,
            ("No matching preserved artifact was supplied; acquire from an authoritative source.",)
        )
    if existing.source_id != request.source_id or existing.version != request.version:
        return AcquisitionDecision("RETRIEVE_OR_RESOLVE_VERSION", False,
            reason=("Existing artifact identity or version does not match.",))
    if not existing.verified:
        return AcquisitionDecision("VERIFY_EXISTING_FIRST", False,
            reason=("Do not duplicate acquisition before checking whether the existing artifact can be verified.",))
    if request.purpose not in existing.authorized_purposes:
        return AcquisitionDecision("OBTAIN_PURPOSE_AUTHORIZATION", False,
            reason=("Existing verification does not grant reuse permission for this purpose.",))
    missing = tuple(x for x in request.required_segments if x not in existing.covered_segments)
    if missing:
        return AcquisitionDecision("ACQUIRE_MISSING_SEGMENTS", False, missing,
            ("Reuse verified coverage and retrieve only missing segments.",))
    if not existing.limitations_recorded:
        return AcquisitionDecision("RECORD_LIMITATIONS", False,
            reason=("Artifact limitations must be explicit before reuse.",))
    if existing.artifact_kind in {ArtifactKind.EXTRACTED_TEXT, ArtifactKind.STRUCTURED_EXTRACTION,
                                  ArtifactKind.SUMMARY, ArtifactKind.ANNOTATION} and not existing.source_locator_map_present:
        return AcquisitionDecision("RESTORE_SOURCE_MAPPING", False,
            reason=("Derivative artifacts require traceable mapping to source locations.",))
    if not existing.current:
        return AcquisitionDecision("CHECK_CURRENCY", False,
            reason=("Historical source may be reusable for historical claims but currency must be checked for current claims.",))
    return AcquisitionDecision("REUSE_EXISTING", True,
        reason=("Reuse the verified, authorized, version-matched artifact; do not repeat completed work.",))

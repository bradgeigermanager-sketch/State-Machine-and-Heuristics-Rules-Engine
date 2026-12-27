"""Plan and gate future source references as explicit dependencies."""
from dataclasses import dataclass
from enum import Enum

class Readiness(str, Enum):
    PLANNED="PLANNED"; CANDIDATE_IDENTIFIED="CANDIDATE_IDENTIFIED"
    HOLDINGS_CHECKED="HOLDINGS_CHECKED"; ACQUISITION_REQUIRED="ACQUISITION_REQUIRED"
    REQUESTED="REQUESTED"; PARTIALLY_READY="PARTIALLY_READY"
    VERIFIED_READY="VERIFIED_READY"; BLOCKED="BLOCKED"
    ALTERNATIVE_REQUIRED="ALTERNATIVE_REQUIRED"; SUPERSEDED="SUPERSEDED"
    NO_LONGER_NEEDED="NO_LONGER_NEEDED"

@dataclass(frozen=True)
class PlannedReference:
    reference_id: str
    intended_use: str
    material: bool
    candidate_source_id: str = ""
    existing_package_match: bool = False
    package_verified: bool = False
    package_version_matches: bool = False
    coverage_complete: bool = False
    use_authorized: bool = False
    required_checks_complete: bool = False
    required_by_milestone: str = ""
    earliest_dependent_milestone: str = ""
    acquisition_task_created: bool = False
    source_unavailable: bool = False
    verified_alternative_available: bool = False
    approved_exception: bool = False
    claim_removed_or_rescoped: bool = False

@dataclass(frozen=True)
class ReadinessDecision:
    readiness: Readiness
    may_finalize_dependent_work: bool
    required_actions: tuple[str, ...] = ()

def evaluate_planned_reference(ref: PlannedReference) -> ReadinessDecision:
    if ref.claim_removed_or_rescoped:
        return ReadinessDecision(Readiness.NO_LONGER_NEEDED, True,
                                 ("Record the approved scope change and remove stale reference placeholders.",))
    if not ref.candidate_source_id:
        return ReadinessDecision(Readiness.PLANNED, not ref.material,
            ("Identify a candidate source and intended pinpoint.",) if ref.material else
            ("Reference is exploratory; do not represent it as evidence.",))
    if ref.source_unavailable:
        if ref.verified_alternative_available:
            return ReadinessDecision(Readiness.ALTERNATIVE_REQUIRED, False,
                                     ("Substitute and verify the alternative before finalization.",))
        if ref.approved_exception:
            return ReadinessDecision(Readiness.BLOCKED, True,
                ("Record the authorized exception, scope limitation, and residual uncertainty.",))
        return ReadinessDecision(Readiness.BLOCKED, False,
                                 ("Replan, narrow/remove the claim, delay, or seek an authorized exception.",))
    if ref.existing_package_match:
        missing = []
        if not ref.package_verified: missing.append("verify existing package")
        if not ref.package_version_matches: missing.append("confirm exact version")
        if not ref.coverage_complete: missing.append("retrieve missing segments")
        if not ref.use_authorized: missing.append("confirm purpose authorization")
        if not ref.required_checks_complete: missing.append("complete use-specific verification")
        if missing:
            return ReadinessDecision(Readiness.PARTIALLY_READY, False, tuple(missing))
        return ReadinessDecision(Readiness.VERIFIED_READY, True,
                                 ("Reuse the matching verified package and record its dependency.",))
    if not ref.acquisition_task_created:
        return ReadinessDecision(Readiness.ACQUISITION_REQUIRED, False,
                                 ("Create retrieval, permission, verification, and preservation tasks.",))
    if not ref.required_by_milestone or not ref.earliest_dependent_milestone:
        return ReadinessDecision(Readiness.REQUESTED, False,
                                 ("Set required-by milestone before the earliest dependent activity.",))
    return ReadinessDecision(Readiness.REQUESTED, False,
                             ("Complete acquisition and verification before dependent finalization.",))

def may_finalize(refs: tuple[PlannedReference, ...]) -> bool:
    """All material references must be ready or explicitly removed/re-scoped."""
    for ref in refs:
        if not ref.material:
            continue
        decision = evaluate_planned_reference(ref)
        if not decision.may_finalize_dependent_work:
            return False
    return True

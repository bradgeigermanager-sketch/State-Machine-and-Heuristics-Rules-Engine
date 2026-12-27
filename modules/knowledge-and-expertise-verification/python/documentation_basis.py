"""Verify invoked documentary/reason bases are identifiable and retrievable."""
from dataclasses import dataclass
from enum import Enum

class RetrievalStatus(str, Enum):
    NOT_SEEKED="NOT_SEEKED"; REQUESTED="REQUESTED"; PARTIALLY_RETRIEVED="PARTIALLY_RETRIEVED"
    RETRIEVED_UNVERIFIED="RETRIEVED_UNVERIFIED"; VERIFIED="VERIFIED"; UNAVAILABLE="UNAVAILABLE"
    NOT_LOCATED_IN_SCOPE="NOT_LOCATED_IN_SCOPE"; NOT_ESTABLISHED="NOT_ESTABLISHED"; CONFLICTED="CONFLICTED"

class BasisUse(str, Enum):
    EXPLICIT_REFERENCE="EXPLICIT_REFERENCE"; IMPLICIT_RELIANCE="IMPLICIT_RELIANCE"
    HISTORICAL_EXPLANATION="HISTORICAL_EXPLANATION"; PROSPECTIVE_JUSTIFICATION="PROSPECTIVE_JUSTIFICATION"

@dataclass(frozen=True)
class SourceReference:
    title_or_description: str = ""
    stable_identifier: str = ""
    issuer_or_custodian: str = ""
    version_or_date: str = ""
    repository_or_location: str = ""
    pinpoint_locator: str = ""
    preserved_copy_location: str = ""
    content_integrity_checked: bool = False
    authenticity_checked: bool = False
    authority_checked: bool = False
    applicability_checked: bool = False
    relevant_content_inspected: bool = False
    available_at_decision_time: bool = False
    considered_at_decision_time: bool = False
    contemporaneous_record: bool = False
    later_created_or_recalled: bool = False

@dataclass(frozen=True)
class BasisClaim:
    use: BasisUse
    retrieval_status: RetrievalStatus
    source: SourceReference | None = None
    source_is_claimed_to_exist: bool = False
    source_is_claimed_previously_obtained: bool = False
    source_dependent: bool = True
    retrieval_scope_recorded: bool = False
    retrieval_date_recorded: bool = False
    sources_searched: tuple[str, ...] = ()
    independent_basis_available: bool = False

@dataclass(frozen=True)
class BasisDecision:
    status: RetrievalStatus
    verified: bool
    permitted_conclusion: str
    missing_checks: tuple[str, ...] = ()

def evaluate_documentary_basis(claim: BasisClaim) -> BasisDecision:
    if not claim.source_dependent:
        return BasisDecision(claim.retrieval_status, True,
            "No presumed document is being relied upon; assess the independent basis.")
    status = claim.retrieval_status
    if status == RetrievalStatus.NOT_SEEKED:
        return BasisDecision(status, False, "The asserted basis has not been sought; do not represent it as documented.")
    if status == RetrievalStatus.REQUESTED:
        return BasisDecision(status, False, "A specific source is requested; verification remains pending.")
    if status == RetrievalStatus.UNAVAILABLE:
        return BasisDecision(status, False, "The identified source is unavailable; do not infer concealment or nonexistence.")
    if status == RetrievalStatus.NOT_LOCATED_IN_SCOPE:
        if not (claim.sources_searched and claim.retrieval_scope_recorded and claim.retrieval_date_recorded):
            return BasisDecision(RetrievalStatus.NOT_ESTABLISHED, False,
                "A bounded non-location claim requires named sources, recorded scope, and search date.")
        return BasisDecision(status, False,
            "No source was located within the documented scope; universal nonexistence is not established.")
    if status == RetrievalStatus.CONFLICTED:
        return BasisDecision(status, False, "Conflicting sources or versions require resolution.")
    if status == RetrievalStatus.NOT_ESTABLISHED:
        return BasisDecision(status, False, "The source or its claimed role is not established.")
    s = claim.source
    if s is None:
        return BasisDecision(RetrievalStatus.RETRIEVED_UNVERIFIED, False,
            "A retrieved status without an identifiable source is not verifiable.", ("source_reference",))
    checks = {
        "title_or_description": bool(s.title_or_description),
        "stable_identifier_or_location": bool(s.stable_identifier or s.repository_or_location),
        "issuer_or_custodian": bool(s.issuer_or_custodian),
        "version_or_date": bool(s.version_or_date),
        "pinpoint_locator": bool(s.pinpoint_locator),
        "preserved_copy_or_location": bool(s.preserved_copy_location or s.repository_or_location),
        "authenticity": s.authenticity_checked,
        "integrity": s.content_integrity_checked,
        "relevant_content_inspected": s.relevant_content_inspected,
    }
    if claim.source_is_claimed_previously_obtained:
        checks["previously_obtained_copy_location"] = bool(s.preserved_copy_location)
    if claim.use in {BasisUse.EXPLICIT_REFERENCE, BasisUse.IMPLICIT_RELIANCE, BasisUse.PROSPECTIVE_JUSTIFICATION}:
        checks["authority"] = s.authority_checked
        checks["applicability"] = s.applicability_checked
    missing = tuple(k for k,v in checks.items() if not v)
    if missing:
        return BasisDecision(RetrievalStatus.RETRIEVED_UNVERIFIED, False,
            "Candidate source retrieved, but required identity, preservation, inspection, or applicability checks are incomplete.", missing)
    if claim.use in {BasisUse.EXPLICIT_REFERENCE, BasisUse.IMPLICIT_RELIANCE}:
        if not s.available_at_decision_time or not s.considered_at_decision_time:
            return BasisDecision(RetrievalStatus.RETRIEVED_UNVERIFIED, False,
                "Source existence does not establish contemporaneous availability and reliance.",
                ("available_at_decision_time", "considered_at_decision_time"))
        if s.later_created_or_recalled and not s.contemporaneous_record:
            return BasisDecision(RetrievalStatus.RETRIEVED_UNVERIFIED, False,
                "A later explanation cannot alone establish the operative reason at the time.")
    return BasisDecision(RetrievalStatus.VERIFIED, True,
        "The identified source and required checks are verified for this bounded use.")

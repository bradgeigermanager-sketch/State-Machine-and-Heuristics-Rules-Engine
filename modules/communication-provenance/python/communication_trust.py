"""Purpose-specific communication assessment; standard library only."""
from dataclasses import dataclass, field
from enum import Enum
from typing import FrozenSet, Iterable, Optional, Tuple


class Disclosure(str, Enum):
    KNOWN = "known"
    CLAIMED = "claimed"
    PSEUDONYMOUS = "pseudonymous"
    CONFIDENTIAL = "confidential"
    ANONYMOUS = "anonymous"
    UNKNOWN = "unknown"


class Verification(str, Enum):
    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    FAILED = "failed"
    NOT_APPLICABLE = "not_applicable"


class Origin(str, Enum):
    VERIFIED = "verified"
    CLAIMED = "claimed"
    UNKNOWN = "unknown"
    COMPROMISED = "compromised"


class Integrity(str, Enum):
    VERIFIED = "verified"
    UNKNOWN = "unknown"
    ALTERED = "altered"


class Risk(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class Purpose(str, Enum):
    INFORMATION = "information"
    PROTECTIVE_ACTION = "protective_action"
    OPERATIONAL_INSTRUCTION = "operational_instruction"
    AUTHORIZATION = "authorization"
    FINANCIAL = "financial"
    CREDENTIALS = "credentials"
    PUBLIC_ATTRIBUTION = "public_attribution"


class Verdict(str, Enum):
    ALLOW_LIMITED = "allow_limited"
    HOLD_VERIFY = "hold_verify"
    REJECT_ACTION = "reject_action"
    ESCALATE = "escalate"


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    claim_id: str
    source_id: str
    independence_group: str
    verified: bool
    supports_claim: bool = True


@dataclass(frozen=True)
class Communication:
    communication_id: str
    claim_ids: Tuple[str, ...]
    disclosure: Disclosure = Disclosure.UNKNOWN
    identity_verification: Verification = Verification.UNVERIFIED
    message_authentication: Verification = Verification.UNVERIFIED
    origin: Origin = Origin.UNKNOWN
    authority_verified_for_scope: bool = False
    integrity: Integrity = Integrity.UNKNOWN
    risk: Risk = Risk.MODERATE
    purpose: Purpose = Purpose.INFORMATION
    asks_for_secrets: bool = False
    asks_for_transfer: bool = False
    changes_access_or_authority: bool = False
    discourages_verification: bool = False
    unusual_urgency: bool = False
    reversible_protective_step_available: bool = False
    source_id: Optional[str] = None


@dataclass(frozen=True)
class Assessment:
    verdict: Verdict
    reason_codes: Tuple[str, ...]
    independently_supported_claims: FrozenSet[str]
    unsupported_claims: FrozenSet[str]
    conflicting_claims: FrozenSet[str]
    conditions: Tuple[str, ...]
    sender_attribution_established: bool
    content_truth_determined: bool = False


@dataclass(frozen=True)
class Transmission:
    step_id: str
    input_communication_id: str
    output_communication_id: str
    actor_id: str
    operation: str  # forward, quote, summarize, translate, edit, publish
    content_hash: Optional[str]
    fidelity_verified: bool
    original_author_attributed: bool


def independent_support(claim_id: str, evidence: Iterable[Evidence]) -> bool:
    """Require two verified, distinct independence groups; repeats do not count."""
    independent_items = [item for item in evidence if item.claim_id == claim_id and item.verified and item.supports_claim]
    groups = {item.independence_group for item in independent_items}
    sources = {item.source_id for item in independent_items}
    return len(groups) >= 2 and len(sources) >= 2


def has_conflicting_evidence(claim_id: str, evidence: Iterable[Evidence]) -> bool:
    verified = [item for item in evidence if item.claim_id == claim_id and item.verified]
    supporting = {item.source_id for item in verified if item.supports_claim}
    opposing = {item.source_id for item in verified if not item.supports_claim}
    return bool(supporting and opposing and supporting != opposing)


def assess_communication(
    communication: Communication,
    evidence: Iterable[Evidence] = (),
) -> Assessment:
    """Assess permissible reliance, not the ultimate truth of every statement."""
    evidence = tuple(evidence)
    supported = frozenset(
        claim for claim in communication.claim_ids
        if independent_support(claim, evidence)
    )
    conflicting = frozenset(claim for claim in communication.claim_ids if has_conflicting_evidence(claim, evidence))
    supported = supported - conflicting
    unsupported = frozenset(communication.claim_ids) - supported - conflicting
    reasons = []
    conditions = []

    sender_attributed = (
        communication.identity_verification == Verification.VERIFIED
        and communication.message_authentication == Verification.VERIFIED
        and communication.origin == Origin.VERIFIED
    )

    if communication.identity_verification == Verification.FAILED:
        reasons.append("IDENTITY_VERIFICATION_FAILED")
    elif not sender_attributed:
        reasons.append("SENDER_ATTRIBUTION_NOT_ESTABLISHED")

    if communication.origin == Origin.COMPROMISED:
        reasons.append("ORIGIN_COMPROMISED")
    if communication.message_authentication == Verification.FAILED:
        reasons.append("MESSAGE_AUTHENTICATION_FAILED")
    if communication.integrity == Integrity.ALTERED:
        reasons.append("CONTENT_INTEGRITY_FAILED")
    elif communication.integrity == Integrity.UNKNOWN:
        reasons.append("CONTENT_INTEGRITY_UNVERIFIED")

    if communication.authority_verified_for_scope is False and communication.purpose in {
        Purpose.OPERATIONAL_INSTRUCTION, Purpose.AUTHORIZATION,
        Purpose.FINANCIAL, Purpose.CREDENTIALS,
    }:
        reasons.append("AUTHORITY_NOT_VERIFIED_FOR_SCOPE")

    if unsupported:
        reasons.append("CLAIMS_LACK_INDEPENDENT_CORROBORATION")
    if conflicting:
        reasons.append("CLAIMS_HAVE_CONTRADICTORY_EVIDENCE")
    if communication.discourages_verification:
        reasons.append("VERIFICATION_DISCOURAGED")
    if communication.unusual_urgency:
        reasons.append("UNUSUAL_URGENCY")
    if communication.asks_for_secrets or communication.purpose == Purpose.CREDENTIALS:
        reasons.append("SENSITIVE_SECRET_REQUEST")
    if communication.asks_for_transfer or communication.purpose == Purpose.FINANCIAL:
        reasons.append("FINANCIAL_ACTION_REQUEST")
    if communication.changes_access_or_authority:
        reasons.append("ACCESS_OR_AUTHORITY_CHANGE_REQUEST")

    high_impact = communication.risk in {Risk.HIGH, Risk.CRITICAL}
    consequential = communication.purpose in {
        Purpose.OPERATIONAL_INSTRUCTION, Purpose.AUTHORIZATION,
        Purpose.FINANCIAL, Purpose.CREDENTIALS,
    } or communication.changes_access_or_authority or communication.asks_for_transfer
    compromised = (
        communication.origin == Origin.COMPROMISED
        or communication.message_authentication == Verification.FAILED
        or communication.integrity == Integrity.ALTERED
    )
    sensitive_request = communication.asks_for_secrets or communication.asks_for_transfer

    if compromised:
        verdict = Verdict.REJECT_ACTION
        conditions.append("Do not rely on this message for action; verify through a separately established channel.")
    elif conflicting:
        verdict = Verdict.ESCALATE
        conditions.append("Preserve both supporting and opposing evidence; resolve the conflict before consequential reliance.")
    elif sensitive_request or (high_impact and consequential and not sender_attributed):
        verdict = Verdict.HOLD_VERIFY
        conditions.append("Do not perform the consequential action until identity, message origin, and authority are independently verified.")
    elif consequential and not communication.authority_verified_for_scope:
        verdict = Verdict.HOLD_VERIFY
        conditions.append("Verify the sender's authority for this exact resource, action, and purpose.")
    elif communication.discourages_verification and consequential:
        verdict = Verdict.ESCALATE
        conditions.append("Obtain independent review; do not treat resistance to verification as proof of intent.")
    elif communication.purpose == Purpose.PROTECTIVE_ACTION:
        if communication.reversible_protective_step_available:
            verdict = Verdict.ALLOW_LIMITED
            conditions.append("Only take proportionate, reversible protective precautions; verify the warning independently.")
        elif unsupported:
            verdict = Verdict.HOLD_VERIFY
            conditions.append("Seek corroboration before non-reversible action.")
        else:
            verdict = Verdict.ALLOW_LIMITED
    elif unsupported and (high_impact or consequential):
        verdict = Verdict.HOLD_VERIFY
        conditions.append("Claims may be retained as unverified leads; obtain independent corroboration before consequential reliance.")
    else:
        verdict = Verdict.ALLOW_LIMITED
        conditions.append("Limit reliance to the supported purpose; preserve uncertainty and seek corroboration where material.")

    # A known or authenticated sender never upgrades unsupported content by itself.
    # An anonymous or unknown sender never makes independently supported content false.
    return Assessment(
        verdict=verdict,
        reason_codes=tuple(dict.fromkeys(reasons)),
        independently_supported_claims=supported,
        unsupported_claims=unsupported,
        conflicting_claims=conflicting,
        conditions=tuple(conditions),
        sender_attribution_established=sender_attributed,
        content_truth_determined=False,
    )


def assess_transmission_lineage(
    original_author_id: Optional[str],
    transmissions: Iterable[Transmission],
) -> Tuple[bool, Tuple[str, ...]]:
    """Check attribution/fidelity continuity without treating a forwarder as author."""
    reasons = []
    prior_output = None
    for step in transmissions:
        if prior_output is not None and step.input_communication_id != prior_output:
            reasons.append("LINEAGE_DISCONTINUITY")
        if not step.fidelity_verified:
            reasons.append("TRANSFORMATION_FIDELITY_UNVERIFIED")
        if not step.content_hash:
            reasons.append("CONTENT_HASH_MISSING")
        if original_author_id is None and step.original_author_attributed:
            reasons.append("UNKNOWN_AUTHOR_MISATTRIBUTED")
        if original_author_id is not None and not step.original_author_attributed:
            reasons.append("ORIGINAL_AUTHOR_ATTRIBUTION_DROPPED")
        prior_output = step.output_communication_id
    return not reasons, tuple(dict.fromkeys(reasons))

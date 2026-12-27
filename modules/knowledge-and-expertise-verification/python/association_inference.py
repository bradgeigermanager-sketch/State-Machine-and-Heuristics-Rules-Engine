"""Tests for presumed associations and expectations of familiarity/expertise."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional
from knowledge_expertise import Status


class AssociationKind(str, Enum):
    PROXIMITY="PROXIMITY"; AFFILIATION="AFFILIATION"; SHARED_ROLE="SHARED_ROLE"
    SHARED_PROJECT="SHARED_PROJECT"; ACCESS="ACCESS"; COMMUNICATION="COMMUNICATION"
    RELATIONSHIP="RELATIONSHIP"; CREDENTIAL_LINK="CREDENTIAL_LINK"
    ASSOCIATED_EXPERT="ASSOCIATED_EXPERT"; DOCUMENT_OWNERSHIP="DOCUMENT_OWNERSHIP"
    DIRECT_EXPOSURE="DIRECT_EXPOSURE"; INSTRUCTION="INSTRUCTION"
    PARTICIPATION="PARTICIPATION"; DEMONSTRATED_PERFORMANCE="DEMONSTRATED_PERFORMANCE"


class ClaimKind(str, Enum):
    EXPECTED_FAMILIARITY="EXPECTED_FAMILIARITY"; ACTUAL_FAMILIARITY="ACTUAL_FAMILIARITY"
    COMPETENCE="COMPETENCE"; EXPERTISE="EXPERTISE"


class AssociationClass(str, Enum):
    NON_ENTAILING="NON_ENTAILING"; CONDITIONAL_EXPECTATION="CONDITIONAL_EXPECTATION"
    SUPPORTING_EVIDENCE="SUPPORTING_EVIDENCE"; INSUFFICIENT="INSUFFICIENT"


@dataclass(frozen=True)
class AssociationEvidence:
    kind: AssociationKind
    subject: str
    related_entity: str
    topic: str
    verified: bool=False
    direct: bool=False
    current: bool=False
    scope_match: bool=False
    level_match: bool=False
    repeated: bool=False
    demonstrated: bool=False
    reliable_method: bool=False
    conflicting: bool=False
    age_days: Optional[int]=None

    def __post_init__(self):
        if not self.subject.strip() or not self.related_entity.strip() or not self.topic.strip():
            raise ValueError("subject, related entity, and topic are required")
        if self.age_days is not None and self.age_days < 0:
            raise ValueError("age_days cannot be negative")


@dataclass(frozen=True)
class AssociationClaim:
    kind: ClaimKind
    topic: str
    required_level: Optional[str]=None
    expectation_basis: Optional[str]=None
    expectation_explicit: bool=False
    expectation_communicated: bool=False
    reasonable_access: bool=False
    reasonable_opportunity: bool=False
    role_relevance: bool=False
    scope_defined: bool=False
    proportionate: bool=False
    evidence_standard: Optional[str]=None
    contrary_evidence: bool=False


@dataclass(frozen=True)
class AssociationDecision:
    status: Status
    classification: AssociationClass
    reason: str
    permitted_conclusion: str


_NON_ENTAILING = {
    AssociationKind.PROXIMITY, AssociationKind.AFFILIATION, AssociationKind.SHARED_ROLE,
    AssociationKind.SHARED_PROJECT, AssociationKind.ACCESS, AssociationKind.COMMUNICATION,
    AssociationKind.RELATIONSHIP, AssociationKind.CREDENTIAL_LINK,
    AssociationKind.ASSOCIATED_EXPERT, AssociationKind.DOCUMENT_OWNERSHIP,
}


def evaluate_association(evidence: AssociationEvidence, claim: AssociationClaim) -> AssociationDecision:
    """Association is not knowledge; only separate evidence can support descriptive claims."""
    if evidence.topic != claim.topic:
        return AssociationDecision(Status.UNKNOWN, AssociationClass.INSUFFICIENT,
            "The association concerns a different topic.", "No inference.")
    if evidence.conflicting or claim.contrary_evidence:
        return AssociationDecision(Status.CONFLICTED, AssociationClass.INSUFFICIENT,
            "Materially conflicting evidence must be resolved.", "Preserve the conflict.")
    if claim.kind == ClaimKind.EXPECTED_FAMILIARITY:
        gates = {
            "explicit expectation": claim.expectation_explicit,
            "communication": claim.expectation_communicated,
            "documented basis": bool(claim.expectation_basis),
            "scope": claim.scope_defined and evidence.scope_match,
            "level": bool(claim.required_level) and evidence.level_match,
            "role relevance": claim.role_relevance,
            "reasonable access": claim.reasonable_access,
            "reasonable opportunity": claim.reasonable_opportunity,
            "proportionality": claim.proportionate,
        }
        missing = [k for k,v in gates.items() if not v]
        if missing:
            return AssociationDecision(Status.UNKNOWN, AssociationClass.INSUFFICIENT,
                "Association alone is insufficient; unmet gates: "+", ".join(missing),
                "No adverse inference; clarify or investigate the proposed expectation.")
        return AssociationDecision(Status.SUPPORTED, AssociationClass.CONDITIONAL_EXPECTATION,
            "A bounded prospective expectation is separately justified.",
            "Prospective expectation only; actual familiarity remains unproven.")
    direct = (evidence.verified and evidence.direct and evidence.current and evidence.scope_match
              and evidence.level_match and evidence.demonstrated and evidence.reliable_method)
    if not direct:
        cls = AssociationClass.NON_ENTAILING if evidence.kind in _NON_ENTAILING else AssociationClass.INSUFFICIENT
        return AssociationDecision(Status.UNKNOWN, cls,
            "Direct, current, scoped, level-matched reliable evidence is missing.",
            "No conclusion about familiarity, competence, or expertise.")
    if claim.kind == ClaimKind.ACTUAL_FAMILIARITY:
        return AssociationDecision(Status.SUPPORTED, AssociationClass.SUPPORTING_EVIDENCE,
            "A direct assessment supports bounded familiarity.",
            "Familiarity only within the assessed topic, scope, level, and time window.")
    if claim.kind == ClaimKind.COMPETENCE:
        if evidence.kind != AssociationKind.DEMONSTRATED_PERFORMANCE:
            return AssociationDecision(Status.UNKNOWN, AssociationClass.INSUFFICIENT,
                "Familiarity or participation is not task performance.", "No competence conclusion.")
        return AssociationDecision(Status.SUPPORTED, AssociationClass.SUPPORTING_EVIDENCE,
            "Task-matched performance supports the assessed criterion.", "Task-specific competence only.")
    if claim.kind == ClaimKind.EXPERTISE:
        if evidence.kind != AssociationKind.DEMONSTRATED_PERFORMANCE or not evidence.repeated or not claim.evidence_standard:
            return AssociationDecision(Status.UNKNOWN, AssociationClass.INSUFFICIENT,
                "Expertise requires repeated evidence and a declared standard.", "No expertise conclusion.")
        return AssociationDecision(Status.SUPPORTED, AssociationClass.SUPPORTING_EVIDENCE,
            "Repeated performance supports specified standard dimensions.",
            "Expertise only within the declared standard, scope, and current evidence window.")
    return AssociationDecision(Status.UNKNOWN, AssociationClass.INSUFFICIENT, "Unsupported claim.", "No inference.")


def association_is_transitive(first_relation: bool, second_relation: bool) -> bool:
    """Association composition is not presumed transitive."""
    del first_relation, second_relation
    return False

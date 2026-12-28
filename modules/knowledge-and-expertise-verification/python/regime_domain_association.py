"""Guard against unsupported third-party implications about regimes and domains."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    DEFINE_REFERENCED_SYSTEM = "DEFINE_REFERENCED_SYSTEM"
    VERIFY_RELATIONSHIP_AND_SCOPE = "VERIFY_RELATIONSHIP_AND_SCOPE"
    CLARIFY_ROLE_AND_AGENCY = "CLARIFY_ROLE_AND_AGENCY"
    DISCLOSE_IMPLIED_INFERENCE = "DISCLOSE_IMPLIED_INFERENCE"
    CORRECT_OR_CONTEXTUALIZE = "CORRECT_OR_CONTEXTUALIZE"
    CHECK_TEMPORAL_VALIDITY = "CHECK_TEMPORAL_VALIDITY"
    TRACE_DOWNSTREAM_REUSE = "TRACE_DOWNSTREAM_REUSE"
    INDEPENDENT_REVIEW = "INDEPENDENT_REVIEW"
    NO_SPECIFIED_DEFECT = "NO_SPECIFIED_DEFECT"


@dataclass(frozen=True)
class RegimeDomainRecord:
    # Reference and relationship
    reference_defined: Optional[bool] = None
    reference_type: Optional[str] = None
    relationship_exists: Optional[bool] = None
    relationship_type_specific: Optional[bool] = None
    scope_verified: Optional[bool] = None
    dates_verified: Optional[bool] = None
    evidence_verified: Optional[bool] = None
    # Communication and implication
    literal_claim_separated_from_implication: Optional[bool] = None
    implication_identified: Optional[bool] = None
    implication_supported: Optional[bool] = None
    context_preserved: Optional[bool] = None
    # Subject role/agency
    role_verified: Optional[bool] = None
    voluntary_agency_assessed: Optional[bool] = None
    authority_scope_verified: Optional[bool] = None
    subject_endorsement_established: Optional[bool] = None
    subject_participation_established: Optional[bool] = None
    # Controls
    material_conflict: bool = False
    high_impact: bool = False
    downstream_reuse_unchecked: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    actions: tuple[Action, ...]
    reasons: tuple[str, ...]
    non_entailments: tuple[str, ...]


NON_ENTAILMENTS = (
    "geographic presence does not establish ideological support or endorsement",
    "residence or citizenship does not establish responsibility for government conduct",
    "regulation or legal subjection does not establish voluntary alignment",
    "employment does not establish agreement with every institutional policy",
    "domain expertise does not establish endorsement of every practice in the field",
    "use of a platform or technology does not establish approval of its operator",
    "trade or funding does not by itself establish command or control",
    "historical association does not establish current affiliation",
    "association with a regime does not establish shared culpability for its acts",
    "criticism or research about a regime/domain does not establish support for it",
    "an implied association does not establish a verified relationship",
    "a subject's role does not establish representativeness of the entire system",
)


def assess_regime_domain_association(r: RegimeDomainRecord) -> Assessment:
    if r.material_conflict:
        return Assessment(State.CONFLICTED, (Action.INDEPENDENT_REVIEW,),
                          ("materially conflicting evidence concerns the system, relationship, role, or implication",),
                          NON_ENTAILMENTS)

    actions: list[Action] = []
    reasons: list[str] = []
    if r.reference_defined is not True:
        actions.append(Action.DEFINE_REFERENCED_SYSTEM)
        reasons.append("the regime/domain or classification used by the communicator is not adequately defined")
    if (r.relationship_exists is None or r.relationship_type_specific is not True
            or r.scope_verified is not True or r.evidence_verified is not True):
        actions.append(Action.VERIFY_RELATIONSHIP_AND_SCOPE)
        reasons.append("the existence, type, scope, or evidence for the claimed connection is incomplete")
    if r.dates_verified is not True:
        actions.append(Action.CHECK_TEMPORAL_VALIDITY)
        reasons.append("the connection's relevant dates or current status are not verified")
    if (r.role_verified is not True or r.voluntary_agency_assessed is not True
            or r.authority_scope_verified is not True):
        actions.append(Action.CLARIFY_ROLE_AND_AGENCY)
        reasons.append("the subject's actual role, discretion, or authority is not established")
    if (r.literal_claim_separated_from_implication is not True
            or r.implication_identified is not True):
        actions.append(Action.DISCLOSE_IMPLIED_INFERENCE)
        reasons.append("literal claims and additional implied conclusions have not been separated")
    if r.implication_supported is False or r.context_preserved is False:
        actions.append(Action.CORRECT_OR_CONTEXTUALIZE)
        reasons.append("the implication is unsupported or material context is omitted")
    if r.downstream_reuse_unchecked:
        actions.append(Action.TRACE_DOWNSTREAM_REUSE)
        reasons.append("downstream reuse may preserve or amplify an unqualified implication")

    if actions:
        defect = r.implication_supported is False or r.context_preserved is False
        return Assessment(State.SUPPORTED if defect else State.UNKNOWN,
                          tuple(dict.fromkeys(actions)), tuple(reasons), NON_ENTAILMENTS)

    if r.implication_supported is None:
        return Assessment(State.UNKNOWN, (Action.INDEPENDENT_REVIEW,),
                          ("the implication's evidentiary support remains unknown",),
                          NON_ENTAILMENTS)
    if r.implication_supported is True:
        return Assessment(State.SUPPORTED, (Action.NO_SPECIFIED_DEFECT,),
                          ("the specific implication is supported within the recorded scope; no broader entailment follows",),
                          NON_ENTAILMENTS)
    return Assessment(State.REFUTED, (Action.CORRECT_OR_CONTEXTUALIZE,),
                      ("the specific implication is not supported and should be corrected or qualified",),
                      NON_ENTAILMENTS)

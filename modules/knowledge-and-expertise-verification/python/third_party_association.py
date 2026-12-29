"""Assess third-party association claims without transferring agency or culpability."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    VERIFY_RELATIONSHIP = "VERIFY_RELATIONSHIP"
    CLARIFY_ASSOCIATION_TYPE_AND_DATES = "CLARIFY_ASSOCIATION_TYPE_AND_DATES"
    CORRECT_OR_QUALIFY_FRAMING = "CORRECT_OR_QUALIFY_FRAMING"
    DISCLOSE_AUTHORSHIP_AND_SOURCE = "DISCLOSE_AUTHORSHIP_AND_SOURCE"
    SEEK_RESPONSE_WHERE_APPROPRIATE = "SEEK_RESPONSE_WHERE_APPROPRIATE"
    TRACE_DOWNSTREAM_COPIES = "TRACE_DOWNSTREAM_COPIES"
    INDEPENDENT_REVIEW = "INDEPENDENT_REVIEW"
    NO_SPECIFIED_DEFECT = "NO_SPECIFIED_DEFECT"


@dataclass(frozen=True)
class AssociationRecord:
    # Claimed relationship and its evidentiary status
    association_type: Optional[str] = None
    relationship_exists: Optional[bool] = None
    relationship_scope_verified: Optional[bool] = None
    relationship_dates_verified: Optional[bool] = None
    communication_source_verified: Optional[bool] = None
    communicator_identified: Optional[bool] = None
    association_framing_accurate: Optional[bool] = None
    context_and_qualifications_preserved: Optional[bool] = None
    # Subject agency is deliberately independent of the association itself
    subject_created_or_commissioned: Optional[bool] = None
    subject_authorized_or_approved: Optional[bool] = None
    subject_adopted_or_repeated: Optional[bool] = None
    subject_participation_in_underlying_matter: Optional[bool] = None
    subject_knowledge: Optional[bool] = None
    subject_control_over_communicator: Optional[bool] = None
    # Effects and correction
    audience_interpretation_measured: Optional[bool] = None
    material_effect_causally_supported: Optional[bool] = None
    correction_needed: Optional[bool] = None
    correction_propagated: Optional[bool] = None
    material_conflict: bool = False
    high_impact: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    actions: tuple[Action, ...]
    reasons: tuple[str, ...]
    non_entailments: tuple[str, ...]


NON_ENTAILMENTS = (
    "third-party praise does not establish subject merit, endorsement, or achievement",
    "third-party criticism does not establish subject guilt, agreement, or culpability",
    "association does not establish participation or causation",
    "proximity or contact does not establish approval or coordination",
    "shared membership does not establish knowledge of every act",
    "funding does not by itself establish control",
    "silence does not establish consent, endorsement, guilt, or lack of knowledge",
    "a communicator's intent is not automatically the subject's intent",
    "repeated association is not independent corroboration",
    "audience interpretation does not establish the underlying fact",
    "a correction does not by itself prove earlier deception or culpability",
)


def assess_association(r: AssociationRecord) -> Assessment:
    if r.material_conflict:
        return Assessment(State.CONFLICTED, (Action.INDEPENDENT_REVIEW,),
                          ("materially conflicting evidence about the relationship, communication, attribution, or effect",),
                          NON_ENTAILMENTS)

    actions: list[Action] = []
    reasons: list[str] = []
    if r.relationship_exists is None or r.relationship_scope_verified is not True:
        actions.append(Action.VERIFY_RELATIONSHIP)
        reasons.append("existence or scope of the claimed relationship is not established")
    if r.relationship_dates_verified is not True:
        actions.append(Action.CLARIFY_ASSOCIATION_TYPE_AND_DATES)
        reasons.append("relationship category or relevant dates may be incomplete")
    if r.communication_source_verified is not True or r.communicator_identified is not True:
        actions.append(Action.DISCLOSE_AUTHORSHIP_AND_SOURCE)
        reasons.append("communication provenance or authorship is not established")
    if (r.association_framing_accurate is False
            or r.context_and_qualifications_preserved is False
            or r.relationship_exists is False):
        actions.append(Action.CORRECT_OR_QUALIFY_FRAMING)
        reasons.append("association is unsupported, inaccurate, overstated, or stripped of material context")
    if r.subject_created_or_commissioned is None or r.subject_authorized_or_approved is None:
        # Unknown agency must not be silently converted into endorsement or denial.
        actions.append(Action.SEEK_RESPONSE_WHERE_APPROPRIATE)
        reasons.append("subject authorship or authorization is unassessed; do not infer it from association")
    if r.correction_needed is True and r.correction_propagated is not True:
        actions.append(Action.TRACE_DOWNSTREAM_COPIES)
        reasons.append("material correction has not been shown to reach downstream copies")
    if r.material_effect_causally_supported is None and r.high_impact:
        actions.append(Action.INDEPENDENT_REVIEW)
        reasons.append("high-impact effect is asserted or possible but causation is not established")

    if actions:
        defect = (r.association_framing_accurate is False
                  or r.context_and_qualifications_preserved is False
                  or r.relationship_exists is False)
        return Assessment(State.SUPPORTED if defect else State.UNKNOWN,
                          tuple(dict.fromkeys(actions)), tuple(reasons), NON_ENTAILMENTS)

    required = (
        r.relationship_exists, r.relationship_scope_verified,
        r.relationship_dates_verified, r.communication_source_verified,
        r.communicator_identified, r.association_framing_accurate,
        r.context_and_qualifications_preserved,
    )
    if any(v is None for v in required):
        return Assessment(State.UNKNOWN, (Action.VERIFY_RELATIONSHIP,),
                          ("one or more material association facts remain unknown",),
                          NON_ENTAILMENTS)
    return Assessment(State.REFUTED, (Action.NO_SPECIFIED_DEFECT,),
                      ("no specified association-framing defect was identified within the assessed scope; this does not establish subject endorsement or absence of harm",),
                      NON_ENTAILMENTS)


def assess_subject_attribution(r: AssociationRecord) -> Assessment:
    """Assess subject agency separately; third-party communication is not attribution."""
    if r.material_conflict:
        return Assessment(State.CONFLICTED, (Action.INDEPENDENT_REVIEW,),
                          ("conflicting evidence bears on subject agency or participation",),
                          NON_ENTAILMENTS)

    positive_agency = (
        r.subject_created_or_commissioned is True
        or r.subject_authorized_or_approved is True
        or r.subject_adopted_or_repeated is True
        or r.subject_participation_in_underlying_matter is True
    )
    if positive_agency:
        return Assessment(State.SUPPORTED, (Action.VERIFY_RELATIONSHIP,),
                          ("one or more specified forms of subject agency or participation are supported; scope and meaning remain separate questions",),
                          NON_ENTAILMENTS)

    agency_fields = (
        r.subject_created_or_commissioned, r.subject_authorized_or_approved,
        r.subject_adopted_or_repeated, r.subject_participation_in_underlying_matter,
    )
    if any(v is None for v in agency_fields):
        return Assessment(State.UNKNOWN, (Action.VERIFY_RELATIONSHIP,),
                          ("subject agency or participation is not established; third-party association alone is insufficient",),
                          NON_ENTAILMENTS)

    return Assessment(State.REFUTED, (Action.NO_SPECIFIED_DEFECT,),
                      ("the specified forms of subject agency were not established in this record; this is not a universal finding about all possible relationships",),
                      NON_ENTAILMENTS)

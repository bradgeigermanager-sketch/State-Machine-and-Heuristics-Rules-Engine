"""Assess information integrity and downstream handling without inferring intent from discrepancy alone."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    PRESERVE_AND_TRACE = "PRESERVE_AND_TRACE"
    VERIFY_SOURCE_AND_VERSION = "VERIFY_SOURCE_AND_VERSION"
    LABEL_AND_DISCLOSE = "LABEL_AND_DISCLOSE"
    QUALIFY_OR_WITHDRAW = "QUALIFY_OR_WITHDRAW"
    CORRECT_AND_PROPAGATE = "CORRECT_AND_PROPAGATE"
    TRACE_DOWNSTREAM_RELIANCE = "TRACE_DOWNSTREAM_RELIANCE"
    INDEPENDENT_REVIEW = "INDEPENDENT_REVIEW"
    MONITOR = "MONITOR"
    NO_SPECIFIED_DEFECT_FOUND = "NO_SPECIFIED_DEFECT_FOUND"


@dataclass(frozen=True)
class InformationRecord:
    artifact_identified: Optional[bool] = None
    source_and_version_identified: Optional[bool] = None
    original_preserved_or_authorized_copy_located: Optional[bool] = None
    provenance_verified: Optional[bool] = None
    integrity_checked: Optional[bool] = None
    substantive_accuracy_checked: Optional[bool] = None
    currency_and_effective_date_checked: Optional[bool] = None
    transformations_and_omissions_recorded: Optional[bool] = None
    modifications_disclosed: Optional[bool] = None
    derivative_linked_to_source: Optional[bool] = None
    limitations_and_conflicts_disclosed: Optional[bool] = None
    representation_matches_actual_status: Optional[bool] = None
    downstream_copies_and_recipients_traced: Optional[bool] = None
    downstream_reliance_assessed: Optional[bool] = None
    material_inaccuracy_detected: Optional[bool] = None
    inaccuracy_evidence_reliable: Optional[bool] = None
    inaccurate_status_known_to_actor: Optional[bool] = None
    actor_had_reasonable_notice: Optional[bool] = None
    actor_control_or_responsibility_supported: Optional[bool] = None
    correction_needed: Optional[bool] = None
    correction_propagated: Optional[bool] = None
    material_conflict: bool = False
    high_impact_use: bool = False
    urgent_circulation_risk: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    action: Action
    reasons: tuple[str, ...]
    prohibited_inferences: tuple[str, ...]


_NON_ENTAILMENTS = (
    "missing change disclosure does not prove no change occurred",
    "a discrepancy does not by itself prove deception or identify its author",
    "intentional modification does not automatically establish deceptive purpose",
    "inaccuracy does not by itself establish knowledge, recklessness, or fraud",
    "source authenticity does not establish substantive accuracy",
    "a recipient's use does not prove knowledge of an inaccuracy",
    "a correction does not by itself prove prior culpability",
)


def assess_information_integrity(r: InformationRecord) -> Assessment:
    if r.material_conflict:
        return Assessment(State.CONFLICTED, Action.INDEPENDENT_REVIEW,
                          ("materially conflicting versions, sources, or accounts of modification",),
                          _NON_ENTAILMENTS)

    if r.material_inaccuracy_detected is True:
        if r.inaccuracy_evidence_reliable is not True:
            return Assessment(State.UNKNOWN, Action.PRESERVE_AND_TRACE,
                              ("material inaccuracy is alleged but reliable supporting evidence is not established",
                               ), _NON_ENTAILMENTS)
        if r.correction_needed is True and r.correction_propagated is not True:
            return Assessment(State.SUPPORTED, Action.CORRECT_AND_PROPAGATE,
                              ("reliable evidence supports a material inaccuracy; correct affected derivatives and trace downstream reliance",
                               ), _NON_ENTAILMENTS)
        return Assessment(State.SUPPORTED, Action.QUALIFY_OR_WITHDRAW,
                          ("reliable evidence supports a material inaccuracy; do not represent the affected content as accurate",
                           ), _NON_ENTAILMENTS)

    required = {
        "artifact identity": r.artifact_identified,
        "source/version identity": r.source_and_version_identified,
        "original preservation or authorized copy": r.original_preserved_or_authorized_copy_located,
        "provenance": r.provenance_verified,
        "integrity": r.integrity_checked,
        "substantive accuracy": r.substantive_accuracy_checked,
        "currency/effective date": r.currency_and_effective_date_checked,
        "transformation/omission history": r.transformations_and_omissions_recorded,
        "modification disclosure": r.modifications_disclosed,
        "source-to-derivative link": r.derivative_linked_to_source,
        "limitations/conflicts disclosure": r.limitations_and_conflicts_disclosed,
        "status representation": r.representation_matches_actual_status,
    }
    missing = [name for name, value in required.items() if value is None]
    if missing:
        return Assessment(State.UNKNOWN,
                          Action.QUALIFY_OR_WITHDRAW if r.high_impact_use else Action.VERIFY_SOURCE_AND_VERSION,
                          ("information-integrity assessment incomplete: " + ", ".join(missing),),
                          _NON_ENTAILMENTS)

    defects = []
    if r.artifact_identified is False:
        defects.append("artifact identity is not established")
    if r.source_and_version_identified is False:
        defects.append("source or version identity is not established")
    if r.original_preserved_or_authorized_copy_located is False:
        defects.append("original or authorized faithful copy is not located")
    if r.provenance_verified is False:
        defects.append("provenance is not verified")
    if r.integrity_checked is False:
        defects.append("artifact integrity is not checked")
    if r.substantive_accuracy_checked is False:
        defects.append("substantive accuracy is not checked")
    if r.currency_and_effective_date_checked is False:
        defects.append("currency/effective date is not checked")
    if r.transformations_and_omissions_recorded is False:
        defects.append("transformations or omissions are not recorded")
    if r.modifications_disclosed is False:
        defects.append("modification disclosure is not established")
    if r.derivative_linked_to_source is False:
        defects.append("derivative is not linked to its source version")
    if r.limitations_and_conflicts_disclosed is False:
        defects.append("limitations or conflicts are not disclosed")
    if r.representation_matches_actual_status is False:
        defects.append("the information's representation does not match its established status")
    if defects:
        action = Action.PRESERVE_AND_TRACE
        if r.representation_matches_actual_status is False or r.modifications_disclosed is False:
            action = Action.LABEL_AND_DISCLOSE
        if r.high_impact_use:
            action = Action.QUALIFY_OR_WITHDRAW
        return Assessment(State.SUPPORTED, action, tuple(defects), _NON_ENTAILMENTS)

    if r.downstream_copies_and_recipients_traced is not True or r.downstream_reliance_assessed is not True:
        return Assessment(State.UNKNOWN, Action.TRACE_DOWNSTREAM_RELIANCE,
                          ("downstream propagation or reliance has not been fully assessed",),
                          _NON_ENTAILMENTS)

    if r.correction_needed is True and r.correction_propagated is not True:
        return Assessment(State.SUPPORTED, Action.CORRECT_AND_PROPAGATE,
                          ("a correction is needed but has not been propagated to affected uses",),
                          _NON_ENTAILMENTS)

    return Assessment(State.REFUTED, Action.NO_SPECIFIED_DEFECT_FOUND,
                      ("no specified information-integrity defect was identified within the assessed scope; this is not a guarantee of truth",
                       ), _NON_ENTAILMENTS)


def assess_knowledge_and_responsibility(r: InformationRecord) -> Assessment:
    """Assess notice/control separately; never infer intent from inaccuracy alone."""
    if r.material_inaccuracy_detected is not True:
        return Assessment(State.UNKNOWN, Action.INDEPENDENT_REVIEW,
                          ("a material inaccuracy must be established before assessing actor knowledge of it",
                           ), _NON_ENTAILMENTS)
    if r.inaccuracy_evidence_reliable is not True:
        return Assessment(State.UNKNOWN, Action.PRESERVE_AND_TRACE,
                          ("the underlying inaccuracy is not reliably established",), _NON_ENTAILMENTS)
    if r.inaccurate_status_known_to_actor is True:
        if r.actor_control_or_responsibility_supported is True:
            return Assessment(State.SUPPORTED, Action.CORRECT_AND_PROPAGATE,
                              ("evidence supports actor knowledge and relevant control or responsibility; assess conduct and duty separately",
                               ), _NON_ENTAILMENTS)
        return Assessment(State.UNKNOWN, Action.TRACE_DOWNSTREAM_RELIANCE,
                          ("knowledge is supported but actor control or responsibility is not established",
                           ), _NON_ENTAILMENTS)
    if r.actor_had_reasonable_notice is True:
        return Assessment(State.UNKNOWN, Action.INDEPENDENT_REVIEW,
                          ("warning signs or notice may have required further verification; assess role, access, stakes, and feasible checks",
                           ), _NON_ENTAILMENTS)
    if r.inaccurate_status_known_to_actor is False and r.actor_had_reasonable_notice is False:
        return Assessment(State.REFUTED, Action.MONITOR,
                          ("the supplied evidence does not support knowledge or reasonable notice; this is not a universal exoneration",
                           ), _NON_ENTAILMENTS)
    return Assessment(State.UNKNOWN, Action.INDEPENDENT_REVIEW,
                      ("actor knowledge and notice remain unresolved",), _NON_ENTAILMENTS)

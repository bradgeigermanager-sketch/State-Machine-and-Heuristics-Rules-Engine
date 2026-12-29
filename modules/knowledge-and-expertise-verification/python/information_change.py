"""Evaluate information changes, substitutions, and knowing retention of inaccuracies."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Equivalence(str, Enum):
    EQUIVALENT_FOR_DECLARED_PURPOSE = "EQUIVALENT_FOR_DECLARED_PURPOSE"
    CONDITIONALLY_COMPARABLE = "CONDITIONALLY_COMPARABLE"
    PROXY_NOT_EQUIVALENT = "PROXY_NOT_EQUIVALENT"
    NON_EQUIVALENT = "NON_EQUIVALENT"
    UNASSESSED = "UNASSESSED"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    DOCUMENT_CHANGE = "DOCUMENT_CHANGE"
    VERIFY_EQUIVALENCE = "VERIFY_EQUIVALENCE"
    QUALIFY_SUBSTITUTION = "QUALIFY_SUBSTITUTION"
    KEEP_SERIES_SEPARATE = "KEEP_SERIES_SEPARATE"
    LABEL_AND_RESTRICT = "LABEL_AND_RESTRICT"
    INVESTIGATE_NOTICE = "INVESTIGATE_NOTICE"
    CORRECT_OR_DISCLOSE = "CORRECT_OR_DISCLOSE"
    TRACE_DOWNSTREAM_USE = "TRACE_DOWNSTREAM_USE"
    PRESERVE_AUDIT_TRAIL = "PRESERVE_AUDIT_TRAIL"
    INDEPENDENT_REVIEW = "INDEPENDENT_REVIEW"
    NO_SPECIFIED_CHANGE_DEFECT = "NO_SPECIFIED_CHANGE_DEFECT"


@dataclass(frozen=True)
class ChangeRecord:
    operation_identified: Optional[bool] = None
    operation_type: Optional[str] = None
    original_and_replacement_identified: Optional[bool] = None
    purpose_and_authority_recorded: Optional[bool] = None
    source_and_version_lineage_preserved: Optional[bool] = None
    scope_and_effective_period_compared: Optional[bool] = None
    equivalence: Optional[Equivalence] = None
    mapping_and_conversion_documented: Optional[bool] = None
    uncertainty_and_information_loss_disclosed: Optional[bool] = None
    missingness_state_preserved: Optional[bool] = None
    recipient_disclosure_adequate: Optional[bool] = None
    material_conflict: bool = False
    high_impact_use: bool = False
    known_inaccuracy: Optional[bool] = None
    evidence_of_inaccuracy_reliable: Optional[bool] = None
    actor_knowledge_supported: Optional[bool] = None
    actor_reasonable_notice: Optional[bool] = None
    actor_control_or_ability_to_correct: Optional[bool] = None
    applicable_correction_duty: Optional[bool] = None
    reasonable_opportunity_to_correct: Optional[bool] = None
    reason_for_retention_documented: Optional[bool] = None
    continued_unqualified_use: Optional[bool] = None
    downstream_use_traced: Optional[bool] = None
    correction_or_restriction_propagated: Optional[bool] = None
    audit_retention_needed: Optional[bool] = None


@dataclass(frozen=True)
class Assessment:
    state: State
    action: Action
    reasons: tuple[str, ...]
    prohibited_inferences: tuple[str, ...]


_NON_ENTAILMENTS = (
    "a change is not automatically an error or misconduct",
    "substitution does not establish equivalence",
    "a proxy or imputation is not an observed target value",
    "a discrepancy does not alone establish which version is accurate",
    "knowledge does not by itself establish control, duty, or opportunity",
    "preserving an erroneous record for audit does not endorse or validate it",
    "failure to correct does not by itself prove deceptive intent",
    "a later correction does not by itself prove prior culpability",
)


def assess_change_and_substitution(r: ChangeRecord) -> Assessment:
    if r.material_conflict or r.equivalence == Equivalence.CONFLICTED:
        return Assessment(State.CONFLICTED, Action.INDEPENDENT_REVIEW,
                          ("materially conflicting evidence about the change or equivalence",),
                          _NON_ENTAILMENTS)
    if r.operation_identified is not True:
        return Assessment(State.UNKNOWN, Action.DOCUMENT_CHANGE,
                          ("the operation and its history are not sufficiently established",),
                          _NON_ENTAILMENTS)

    required = {
        "original and replacement identity": r.original_and_replacement_identified,
        "purpose and authority": r.purpose_and_authority_recorded,
        "source/version lineage": r.source_and_version_lineage_preserved,
        "scope and effective period": r.scope_and_effective_period_compared,
        "mapping/conversion": r.mapping_and_conversion_documented,
        "uncertainty/information loss": r.uncertainty_and_information_loss_disclosed,
        "recipient disclosure": r.recipient_disclosure_adequate,
    }
    if r.operation_type in {"SUBSTITUTION", "PROXY_REPLACEMENT", "TRANSFORMATION",
                            "NORMALIZATION", "AGGREGATION_OR_DISAGGREGATION",
                            "ESTIMATION_OR_IMPUTATION", "RECLASSIFICATION"}:
        required["equivalence assessment"] = (
            None if r.equivalence is None else
            r.equivalence != Equivalence.UNASSESSED
        )
    missing = [k for k, v in required.items() if v is None]
    if missing:
        return Assessment(State.UNKNOWN,
                          Action.QUALIFY_SUBSTITUTION if r.high_impact_use else Action.VERIFY_EQUIVALENCE,
                          ("change assessment incomplete: " + ", ".join(missing),),
                          _NON_ENTAILMENTS)

    defects = []
    for field, reason in (
        (r.original_and_replacement_identified, "original and replacement are not both identified"),
        (r.purpose_and_authority_recorded, "purpose or authority is not recorded"),
        (r.source_and_version_lineage_preserved, "source/version lineage is not preserved"),
        (r.scope_and_effective_period_compared, "scope or effective period has not been compared"),
        (r.mapping_and_conversion_documented, "mapping or conversion is not documented"),
        (r.uncertainty_and_information_loss_disclosed, "uncertainty or information loss is not disclosed"),
        (r.recipient_disclosure_adequate, "recipient disclosure is not established as adequate"),
    ):
        if field is False:
            defects.append(reason)
    if r.missingness_state_preserved is False:
        defects.append("missingness has been collapsed into an apparently observed value")

    if r.equivalence in {Equivalence.UNASSESSED, None} and r.operation_type in {
        "SUBSTITUTION", "PROXY_REPLACEMENT", "TRANSFORMATION",
        "NORMALIZATION", "AGGREGATION_OR_DISAGGREGATION",
        "ESTIMATION_OR_IMPUTATION", "RECLASSIFICATION"
    }:
        return Assessment(State.UNKNOWN, Action.VERIFY_EQUIVALENCE,
                          ("semantic equivalence or comparability is not established",),
                          _NON_ENTAILMENTS)
    if r.equivalence in {Equivalence.PROXY_NOT_EQUIVALENT, Equivalence.NON_EQUIVALENT}:
        return Assessment(State.SUPPORTED, Action.QUALIFY_SUBSTITUTION,
                          ("replacement is not equivalent; represent it as a proxy or distinct measure and limit comparisons",
                           ) + tuple(defects), _NON_ENTAILMENTS)
    if r.equivalence == Equivalence.CONDITIONALLY_COMPARABLE:
        defects.append("comparison requires declared conditions, adjustments, or restrictions")
    if defects:
        action = Action.LABEL_AND_RESTRICT if r.high_impact_use else Action.DOCUMENT_CHANGE
        return Assessment(State.SUPPORTED, action, tuple(defects), _NON_ENTAILMENTS)
    return Assessment(State.REFUTED, Action.NO_SPECIFIED_CHANGE_DEFECT,
                      ("no specified change-control defect was identified within the assessed scope",
                       ), _NON_ENTAILMENTS)


def assess_known_inaccuracy_retention(r: ChangeRecord) -> Assessment:
    if r.known_inaccuracy is not True:
        if r.known_inaccuracy is False and r.evidence_of_inaccuracy_reliable is True:
            return Assessment(State.REFUTED, Action.INDEPENDENT_REVIEW,
                              ("the supplied evidence does not establish that the actor knew the information was inaccurate",
                               ), _NON_ENTAILMENTS)
        return Assessment(State.UNKNOWN, Action.INVESTIGATE_NOTICE,
                          ("actual knowledge of a specific inaccuracy is not established",),
                          _NON_ENTAILMENTS)
    if r.evidence_of_inaccuracy_reliable is not True:
        return Assessment(State.UNKNOWN, Action.INDEPENDENT_REVIEW,
                          ("the underlying inaccuracy is not reliably established",),
                          _NON_ENTAILMENTS)
    if r.actor_knowledge_supported is not True:
        return Assessment(State.UNKNOWN, Action.INVESTIGATE_NOTICE,
                          ("the actor's knowledge of the established inaccuracy is not supported",
                           ), _NON_ENTAILMENTS)

    if r.audit_retention_needed is True:
        if r.reason_for_retention_documented is not True:
            return Assessment(State.UNKNOWN, Action.PRESERVE_AUDIT_TRAIL,
                              ("audit retention may be legitimate, but its reason and controls are undocumented",
                               ), _NON_ENTAILMENTS)
        if r.continued_unqualified_use is True:
            return Assessment(State.SUPPORTED, Action.LABEL_AND_RESTRICT,
                              ("preserving the inaccurate historical record may be justified, but unqualified use must be restricted",
                               ), _NON_ENTAILMENTS)

    if r.actor_control_or_ability_to_correct is not True:
        return Assessment(State.UNKNOWN, Action.TRACE_DOWNSTREAM_USE,
                          ("knowledge is supported but practical control or ability to correct is not established",
                           ), _NON_ENTAILMENTS)
    if r.reasonable_opportunity_to_correct is not True:
        return Assessment(State.UNKNOWN, Action.INVESTIGATE_NOTICE,
                          ("a reasonable opportunity to correct has not been established",),
                          _NON_ENTAILMENTS)
    if r.applicable_correction_duty is None:
        return Assessment(State.UNKNOWN, Action.INDEPENDENT_REVIEW,
                          ("applicable correction duty or other basis for action remains unresolved",
                           ), _NON_ENTAILMENTS)
    if r.continued_unqualified_use is True:
        return Assessment(State.SUPPORTED, Action.CORRECT_OR_DISCLOSE,
                          ("known material inaccuracy continued in unqualified use; correct, disclose, restrict, or document a justified exception",
                           ), _NON_ENTAILMENTS)
    if r.correction_or_restriction_propagated is not True:
        return Assessment(State.SUPPORTED, Action.TRACE_DOWNSTREAM_USE,
                          ("correction or restriction has not been shown to reach affected downstream uses",
                           ), _NON_ENTAILMENTS)
    return Assessment(State.REFUTED, Action.PRESERVE_AUDIT_TRAIL,
                      ("the assessed record does not show continued unqualified use after supported knowledge and opportunity",
                       ), _NON_ENTAILMENTS)

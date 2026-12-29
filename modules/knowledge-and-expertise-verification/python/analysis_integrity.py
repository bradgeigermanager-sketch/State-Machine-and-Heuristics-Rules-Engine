"""Check calculations and analyses for unaccounted interventions and changed conditions."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class State(str, Enum):
    SUPPORTED = "SUPPORTED"  # an analysis-integrity defect is supported
    REFUTED = "REFUTED"      # no specified defect identified within assessed scope
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Action(str, Enum):
    RECOMPUTE = "RECOMPUTE"
    CORRECT_INPUTS = "CORRECT_INPUTS"
    RESTORE_OR_ADJUST_BASELINE = "RESTORE_OR_ADJUST_BASELINE"
    REASSESS_CAUSAL_MODEL = "REASSESS_CAUSAL_MODEL"
    QUALIFY_OR_SUSPEND = "QUALIFY_OR_SUSPEND"
    TRACE_DOWNSTREAM_RELIANCE = "TRACE_DOWNSTREAM_RELIANCE"
    INDEPENDENT_REVIEW = "INDEPENDENT_REVIEW"
    MONITOR = "MONITOR"
    NO_SPECIFIED_DEFECT_FOUND = "NO_SPECIFIED_DEFECT_FOUND"


@dataclass(frozen=True)
class AnalysisRecord:
    analysis_identified: Optional[bool] = None
    purpose_and_decision_scope_defined: Optional[bool] = None
    method_and_version_recorded: Optional[bool] = None
    baseline_and_assumptions_recorded: Optional[bool] = None
    inputs_and_sources_verified: Optional[bool] = None
    units_denominators_and_time_windows_checked: Optional[bool] = None
    relevant_changes_identified: Optional[bool] = None
    changes_to_people_resources_or_context_assessed: Optional[bool] = None
    actor_induced_changes_separated_from_external_changes: Optional[bool] = None
    material_changes_incorporated_or_shown_irrelevant: Optional[bool] = None
    causal_relationships_reassessed: Optional[bool] = None
    confounding_and_spillovers_assessed: Optional[bool] = None
    missingness_and_measurement_limits_assessed: Optional[bool] = None
    uncertainty_and_sensitivity_assessed: Optional[bool] = None
    affected_groups_and_distribution_assessed: Optional[bool] = None
    independent_validation_completed: Optional[bool] = None
    material_error_detected: Optional[bool] = None
    error_evidence_reliable: Optional[bool] = None
    error_caused_or_contributed_to_by_change: Optional[bool] = None
    downstream_reliance_traced: Optional[bool] = None
    correction_and_notification_assessed: Optional[bool] = None
    material_conflict: bool = False
    high_stakes: bool = False
    irreversible_or_time_critical_decision: bool = False


@dataclass(frozen=True)
class Assessment:
    state: State
    action: Action
    reasons: tuple[str, ...]
    prohibited_inferences: tuple[str, ...]


_NON_ENTAILMENTS = (
    "a prior correct result does not establish current accuracy after material change",
    "an unaccounted change does not by itself prove deliberate manipulation",
    "temporal sequence alone does not establish causation",
    "an outcome after an intervention does not by itself prove the intervention caused it",
    "reduced output after diverted resources does not establish reduced competence or effort",
    "missing data does not mean zero, unchanged, or unaffected",
    "an analytical error does not by itself establish negligence, intent, or legal liability",
)


def assess_analysis_integrity(r: AnalysisRecord) -> Assessment:
    if r.material_conflict:
        return Assessment(State.CONFLICTED, Action.INDEPENDENT_REVIEW,
                          ("materially conflicting inputs, change history, assumptions, or results",),
                          _NON_ENTAILMENTS)

    required = {
        "analysis identity": r.analysis_identified,
        "purpose and decision scope": r.purpose_and_decision_scope_defined,
        "method/version": r.method_and_version_recorded,
        "baseline/assumptions": r.baseline_and_assumptions_recorded,
        "inputs/sources": r.inputs_and_sources_verified,
        "units/denominators/time windows": r.units_denominators_and_time_windows_checked,
        "relevant changes": r.relevant_changes_identified,
        "people/resources/context changes": r.changes_to_people_resources_or_context_assessed,
        "actor-induced/external change distinction": r.actor_induced_changes_separated_from_external_changes,
        "change incorporation or irrelevance": r.material_changes_incorporated_or_shown_irrelevant,
        "causal model": r.causal_relationships_reassessed,
        "confounding/spillovers": r.confounding_and_spillovers_assessed,
        "missingness/measurement limits": r.missingness_and_measurement_limits_assessed,
        "uncertainty/sensitivity": r.uncertainty_and_sensitivity_assessed,
        "affected groups/distribution": r.affected_groups_and_distribution_assessed,
    }
    missing = [name for name, value in required.items() if value is None]
    if missing:
        return Assessment(
            State.UNKNOWN,
            Action.QUALIFY_OR_SUSPEND if r.high_stakes or r.irreversible_or_time_critical_decision else Action.MONITOR,
            ("assessment incomplete: " + ", ".join(missing),),
            _NON_ENTAILMENTS,
        )

    if r.baseline_and_assumptions_recorded is False:
        return Assessment(State.SUPPORTED, Action.QUALIFY_OR_SUSPEND,
                          ("baseline or assumptions are not recorded well enough to validate the result",),
                          _NON_ENTAILMENTS)
    if r.relevant_changes_identified is False:
        return Assessment(State.UNKNOWN, Action.MONITOR,
                          ("the record does not establish whether relevant changes were identified; do not infer that no changes occurred",
                           ), _NON_ENTAILMENTS)
    if r.changes_to_people_resources_or_context_assessed is False:
        return Assessment(State.SUPPORTED, Action.REASSESS_CAUSAL_MODEL,
                          ("changes to people, resources, or context were not assessed",), _NON_ENTAILMENTS)
    if r.actor_induced_changes_separated_from_external_changes is False:
        return Assessment(State.SUPPORTED, Action.REASSESS_CAUSAL_MODEL,
                          ("actor-induced modifications were not separated from external changes",),
                          _NON_ENTAILMENTS)
    if r.material_changes_incorporated_or_shown_irrelevant is False:
        return Assessment(
            State.SUPPORTED, Action.RECOMPUTE,
            ("material changes were not incorporated or demonstrated to be irrelevant; do not rely on the unadjusted result",),
            _NON_ENTAILMENTS,
        )
    if r.inputs_and_sources_verified is False:
        return Assessment(State.SUPPORTED, Action.CORRECT_INPUTS,
                          ("one or more inputs or sources are not verified",), _NON_ENTAILMENTS)
    if r.units_denominators_and_time_windows_checked is False:
        return Assessment(State.SUPPORTED, Action.RECOMPUTE,
                          ("units, denominators, populations, or time windows may not be comparable",),
                          _NON_ENTAILMENTS)
    if r.causal_relationships_reassessed is False or r.confounding_and_spillovers_assessed is False:
        return Assessment(State.SUPPORTED, Action.REASSESS_CAUSAL_MODEL,
                          ("causal relationships, confounding, or spillovers were not adequately reassessed",
                           ), _NON_ENTAILMENTS)
    if r.missingness_and_measurement_limits_assessed is False:
        return Assessment(State.SUPPORTED, Action.CORRECT_INPUTS,
                          ("missingness or measurement limitations were not accounted for",), _NON_ENTAILMENTS)
    if r.uncertainty_and_sensitivity_assessed is False:
        return Assessment(State.SUPPORTED, Action.QUALIFY_OR_SUSPEND,
                          ("uncertainty or sensitivity to changed inputs was not assessed",), _NON_ENTAILMENTS)
    if r.error_caused_or_contributed_to_by_change is True:
        if r.error_evidence_reliable is not True:
            return Assessment(State.UNKNOWN, Action.INDEPENDENT_REVIEW,
                              ("a change-related error is alleged but its evidence is not established as reliable",
                               ), _NON_ENTAILMENTS)
        return Assessment(State.SUPPORTED, Action.RECOMPUTE,
                          ("reliable evidence supports that a change contributed to an analytical error",
                           ), _NON_ENTAILMENTS)
    if r.material_error_detected is True:
        if r.error_evidence_reliable is True:
            return Assessment(State.SUPPORTED, Action.RECOMPUTE,
                              ("a material analytical error is supported; trace downstream reliance and correct affected outputs",
                               ), _NON_ENTAILMENTS)
        return Assessment(State.UNKNOWN, Action.INDEPENDENT_REVIEW,
                          ("a material error is alleged but evidence reliability is unresolved",), _NON_ENTAILMENTS)

    if r.independent_validation_completed is not True:
        return Assessment(State.UNKNOWN, Action.INDEPENDENT_REVIEW,
                          ("independent validation has not been completed",), _NON_ENTAILMENTS)
    if r.downstream_reliance_traced is not True or r.correction_and_notification_assessed is not True:
        return Assessment(State.UNKNOWN, Action.TRACE_DOWNSTREAM_RELIANCE,
                          ("downstream reliance and correction/notification implications remain unassessed",
                           ), _NON_ENTAILMENTS)
    return Assessment(State.REFUTED, Action.NO_SPECIFIED_DEFECT_FOUND,
                      ("no specified analysis-integrity defect was identified within the assessed scope; this is not a universal guarantee of accuracy",
                       ), _NON_ENTAILMENTS)

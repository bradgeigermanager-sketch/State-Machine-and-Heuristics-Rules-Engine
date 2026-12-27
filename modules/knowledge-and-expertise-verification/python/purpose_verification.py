"""Purpose verification and support-alignment decision guardrails.

This is a conservative reference evaluator, not an intent detector or authority grant.
"""
from dataclasses import dataclass
from enum import Enum


class EpistemicState(str, Enum):
    UNKNOWN = "UNKNOWN"
    HYPOTHESIS = "HYPOTHESIS"
    STATED = "STATED"
    SUPPORTED = "SUPPORTED"
    CONFLICTED = "CONFLICTED"
    NOT_LOCATED_IN_SCOPE = "NOT_LOCATED_IN_SCOPE"
    UNAVAILABLE = "UNAVAILABLE"


class InterventionState(str, Enum):
    PROCEED = "PROCEED"
    CLARIFY = "CLARIFY"
    DEFER = "DEFER"
    MINIMIZE_AND_REVIEW = "MINIMIZE_AND_REVIEW"
    CONFLICTED = "CONFLICTED"


@dataclass(frozen=True)
class PurposeRecord:
    observed_activity: str
    stated_purpose: str = ""
    purpose_source_identified: bool = False
    source_authority_checked: bool = False
    purpose_evidence_locator: str = ""
    clarification_sought: bool = False
    functional_evidence: bool = False
    functional_evidence_locator: str = ""
    broader_aim: str = ""
    broader_aim_evidence: bool = False
    existing_work_reviewed: bool = False
    dependencies_reviewed: bool = False
    intervention_is_material: bool = False
    intervention_is_disruptive: bool = False
    intervention_reversible: bool = True
    authority_confirmed: bool = False
    required_consultation_complete: bool = False
    urgent_protective_basis: bool = False
    conflicting_evidence: bool = False
    search_scope_recorded: bool = False


@dataclass(frozen=True)
class PurposeDecision:
    purpose_state: EpistemicState
    function_state: EpistemicState
    broader_aim_state: EpistemicState
    intervention_state: InterventionState
    permitted_inferences: tuple[str, ...]
    prohibited_inferences: tuple[str, ...]
    required_actions: tuple[str, ...]


def evaluate_purpose(record: PurposeRecord) -> PurposeDecision:
    prohibited = (
        "private motivation from observed activity or stated purpose alone",
        "good intent, legitimacy, or authorization from apparent usefulness",
        "bad intent, illegitimacy, concealment, or waste from unknown or undocumented purpose",
        "successful outcomes from stated purpose or observed activity alone",
        "support for a broader aim from association or proximity alone",
        "absence of purpose from a bounded search that did not locate documentation",
    )
    if record.conflicting_evidence:
        return PurposeDecision(
            EpistemicState.CONFLICTED, EpistemicState.CONFLICTED,
            EpistemicState.CONFLICTED, InterventionState.CONFLICTED, (),
            prohibited, ("Preserve competing accounts and seek authoritative clarification.",),
        )

    purpose_evidenced = bool(
        record.stated_purpose and record.purpose_source_identified
        and record.purpose_evidence_locator
    )
    if purpose_evidenced and record.source_authority_checked:
        purpose_state = EpistemicState.SUPPORTED
    elif record.stated_purpose:
        purpose_state = EpistemicState.STATED
    else:
        purpose_state = EpistemicState.UNKNOWN

    function_state = (
        EpistemicState.SUPPORTED
        if record.functional_evidence and record.functional_evidence_locator
        else EpistemicState.UNKNOWN
    )
    broader_state = (
        EpistemicState.SUPPORTED
        if record.broader_aim and record.broader_aim_evidence
        else EpistemicState.HYPOTHESIS if record.broader_aim else EpistemicState.UNKNOWN
    )

    actions = []
    if purpose_state != EpistemicState.SUPPORTED and record.intervention_is_material:
        actions.append("Verify the purpose using primary documentation or proportionate clarification.")
    if not record.existing_work_reviewed:
        actions.append("Review completed and in-progress work before assigning potentially duplicative effort.")
    if not record.dependencies_reviewed:
        actions.append("Identify upstream and downstream dependencies and handoff constraints.")
    if not record.broader_aim or not record.broader_aim_evidence:
        actions.append("Establish whether and how the activity contributes to a broader aim; do not infer from association.")
    if record.intervention_is_material and not record.authority_confirmed:
        actions.append("Confirm decision authority before materially redirecting or interrupting the activity.")
    if record.intervention_is_material and not record.required_consultation_complete:
        actions.append("Complete required consultation with responsible participants.")

    if record.urgent_protective_basis:
        intervention = InterventionState.MINIMIZE_AND_REVIEW
        actions.append("Record the independent urgent protective basis, narrow scope, and review promptly.")
    elif record.intervention_is_material and not record.authority_confirmed:
        intervention = InterventionState.DEFER
    elif record.intervention_is_material and purpose_state != EpistemicState.SUPPORTED:
        intervention = InterventionState.CLARIFY if not record.intervention_is_disruptive else InterventionState.DEFER
    elif record.intervention_is_disruptive and not record.intervention_reversible:
        intervention = InterventionState.DEFER
        actions.append("Consider a reversible, lower-disruption alternative.")
    elif record.intervention_is_material and not record.required_consultation_complete:
        intervention = InterventionState.CLARIFY
    else:
        intervention = InterventionState.PROCEED

    return PurposeDecision(
        purpose_state, function_state, broader_state, intervention,
        ("Observed facts may be described within their actual evidentiary scope.",),
        prohibited, tuple(actions),
    )

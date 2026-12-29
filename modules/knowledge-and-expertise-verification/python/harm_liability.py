"""Separate harm characterization, conduct, risk acceptance, and liability basis."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Status(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Conduct(str, Enum):
    DELIBERATE_HARM = "DELIBERATE_HARM"
    KNOWING_RISK_TAKING = "KNOWING_RISK_TAKING"
    CARELESS = "CARELESS"
    ACCIDENTAL = "ACCIDENTAL"
    UNAVOIDABLE_DESPITE_CARE = "UNAVOIDABLE_DESPITE_CARE"
    UNKNOWN_OR_MIXED = "UNKNOWN_OR_MIXED"


class Conclusion(str, Enum):
    NO_LIABILITY_BASIS_ESTABLISHED = "NO_LIABILITY_BASIS_ESTABLISHED"
    LIABILITY_ELEMENTS_SUPPORTED = "LIABILITY_ELEMENTS_SUPPORTED"
    LIABILITY_ELEMENTS_NOT_MET = "LIABILITY_ELEMENTS_NOT_MET"
    INSUFFICIENT_BASIS = "INSUFFICIENT_BASIS"
    CONFLICTED = "CONFLICTED"


@dataclass(frozen=True)
class ConductEvidence:
    intent_to_cause_harm: Optional[bool] = None
    awareness_of_material_risk: Optional[bool] = None
    conscious_proceeding_despite_risk: Optional[bool] = None
    applicable_care_standard: Optional[bool] = None
    reasonable_precaution_available: Optional[bool] = None
    precaution_omitted: Optional[bool] = None
    accident_evidence: Optional[bool] = None
    reasonable_care_taken: Optional[bool] = None
    material_conflict: bool = False


@dataclass(frozen=True)
class LiabilityBasis:
    legal_regime_identified: Optional[bool] = None
    jurisdiction_and_effective_rule_verified: Optional[bool] = None
    duty_or_liability_basis_identified: Optional[bool] = None
    required_elements_defined: Optional[bool] = None
    actor_attribution_supported: Optional[bool] = None
    conduct_or_omission_supported: Optional[bool] = None
    causation_supported: Optional[bool] = None
    causation_required: bool = True
    required_fault_or_mental_state_supported: Optional[bool] = None
    fault_or_mental_state_required: bool = False
    defenses_and_exceptions_reviewed: Optional[bool] = None
    procedure_and_burden_satisfied: Optional[bool] = None
    competent_authority: Optional[bool] = None
    material_conflict: bool = False


@dataclass(frozen=True)
class NonPreventionRecord:
    did_not_prevent_or_intervene: bool = False
    specific_duty_established: Optional[bool] = None
    triggering_conditions_established: Optional[bool] = None
    notice_or_knowledge_established: Optional[bool] = None
    notice_required: bool = False
    authority_and_capacity: Optional[bool] = None
    reasonable_opportunity: Optional[bool] = None
    safe_reasonable_means_available: Optional[bool] = None
    exception_or_justification_reviewed: Optional[bool] = None
    causal_contribution_supported: Optional[bool] = None
    material_conflict: bool = False


@dataclass(frozen=True)
class Assessment:
    status: Status
    conclusion: Conclusion
    reasons: tuple[str, ...]


def classify_conduct(e: ConductEvidence) -> tuple[Status, Conduct]:
    if e.material_conflict:
        return Status.CONFLICTED, Conduct.UNKNOWN_OR_MIXED
    if e.intent_to_cause_harm is True:
        return Status.SUPPORTED, Conduct.DELIBERATE_HARM
    if e.awareness_of_material_risk is True and e.conscious_proceeding_despite_risk is True:
        return Status.SUPPORTED, Conduct.KNOWING_RISK_TAKING
    if (e.applicable_care_standard is True and e.reasonable_precaution_available is True
            and e.precaution_omitted is True):
        return Status.SUPPORTED, Conduct.CARELESS
    if e.reasonable_care_taken is True and e.accident_evidence is True:
        return Status.SUPPORTED, Conduct.UNAVOIDABLE_DESPITE_CARE
    if e.accident_evidence is True:
        return Status.SUPPORTED, Conduct.ACCIDENTAL
    return Status.UNKNOWN, Conduct.UNKNOWN_OR_MIXED


def assess_liability(b: LiabilityBasis) -> Assessment:
    if b.material_conflict:
        return Assessment(Status.CONFLICTED, Conclusion.CONFLICTED,
                          ("materially conflicting evidence or legal sources",))
    required = {
        "legal regime": b.legal_regime_identified,
        "jurisdiction/effective rule": b.jurisdiction_and_effective_rule_verified,
        "duty or liability basis": b.duty_or_liability_basis_identified,
        "defined elements": b.required_elements_defined,
        "actor attribution": b.actor_attribution_supported,
        "conduct/omission": b.conduct_or_omission_supported,
        "defenses/exceptions review": b.defenses_and_exceptions_reviewed,
        "procedure/burden": b.procedure_and_burden_satisfied,
        "competent authority": b.competent_authority,
    }
    if b.causation_required:
        required["causation"] = b.causation_supported
    if b.fault_or_mental_state_required:
        required["required fault/mental state"] = b.required_fault_or_mental_state_supported
    missing = [k for k, v in required.items() if v is not True]
    if missing:
        return Assessment(Status.UNKNOWN, Conclusion.INSUFFICIENT_BASIS,
                          ("unestablished elements or safeguards: " + ", ".join(missing),))
    return Assessment(Status.SUPPORTED, Conclusion.LIABILITY_ELEMENTS_SUPPORTED,
                      ("the specified elements are supported for review under the identified regime; this evaluator does not itself adjudicate liability",))


def assess_nonprevention(n: NonPreventionRecord) -> Assessment:
    if not n.did_not_prevent_or_intervene:
        return Assessment(Status.REFUTED, Conclusion.NO_LIABILITY_BASIS_ESTABLISHED,
                          ("the supplied facts do not describe non-prevention or non-intervention",))
    if n.material_conflict:
        return Assessment(Status.CONFLICTED, Conclusion.CONFLICTED,
                          ("material conflict about duty, notice, ability, opportunity, or justification",))
    if n.specific_duty_established is not True:
        return Assessment(Status.UNKNOWN, Conclusion.NO_LIABILITY_BASIS_ESTABLISHED,
                          ("non-prevention alone does not establish a duty to act or liability",))
    required = {
        "triggering conditions": n.triggering_conditions_established,
        "authority/capacity": n.authority_and_capacity,
        "reasonable opportunity": n.reasonable_opportunity,
        "safe reasonable means": n.safe_reasonable_means_available,
        "exceptions/justification": n.exception_or_justification_reviewed,
    }
    if n.notice_required:
        required["notice/knowledge"] = n.notice_or_knowledge_established
    if any(v is not True for v in required.values()):
        return Assessment(Status.UNKNOWN, Conclusion.INSUFFICIENT_BASIS,
                          ("duty may be relevant, but omission elements remain unestablished: " +
                           ", ".join(k for k, v in required.items() if v is not True),))
    if n.causal_contribution_supported is not True:
        return Assessment(Status.UNKNOWN, Conclusion.INSUFFICIENT_BASIS,
                          ("causal contribution is not established where relevant; non-prevention is not an automatic admission or liability finding",))
    return Assessment(Status.SUPPORTED, Conclusion.LIABILITY_ELEMENTS_SUPPORTED,
                      ("a potentially relevant omission basis is supported for legal review; liability still depends on the applicable rule and procedure",))


def prevention_or_remediation_is_admission(*, action_taken: bool,
                                            independent_admission_evidence: bool = False) -> Status:
    """Protective/remedial action alone is not an admission."""
    if independent_admission_evidence:
        return Status.SUPPORTED
    if action_taken:
        return Status.REFUTED
    return Status.UNKNOWN


def nonprevention_implies_risk_acceptance(*, did_not_prevent: bool,
                                         independent_acceptance_evidence: bool = False) -> Status:
    """Inaction alone does not prove acceptance of risk."""
    if independent_acceptance_evidence:
        return Status.SUPPORTED
    if did_not_prevent:
        return Status.REFUTED
    return Status.UNKNOWN

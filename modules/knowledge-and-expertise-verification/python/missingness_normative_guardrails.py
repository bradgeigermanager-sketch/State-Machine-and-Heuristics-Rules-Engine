"""Prevent epistemic missingness from becoming an unsupported normative finding."""
from dataclasses import dataclass
from enum import Enum


class EpistemicStatus(str, Enum):
    NOT_RECORDED = "NOT_RECORDED"
    NOT_AVAILABLE = "NOT_AVAILABLE"
    NOT_PERFORMED = "NOT_PERFORMED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    UNKNOWN = "UNKNOWN"
    NOT_DETECTED = "NOT_DETECTED"
    CONFLICTED = "CONFLICTED"
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"


class NormativeStatus(str, Enum):
    NONE = "NONE"
    LAWFUL = "LAWFUL"
    UNLAWFUL = "UNLAWFUL"
    COMPLIANT = "COMPLIANT"
    NON_COMPLIANT = "NON_COMPLIANT"
    WRONGFUL = "WRONGFUL"
    IMPROPER = "IMPROPER"
    BAD = "BAD"
    CULPABLE = "CULPABLE"


@dataclass(frozen=True)
class NormativeBasis:
    rule_identified: bool = False
    rule_applicable: bool = False
    elements_defined: bool = False
    independent_element_evidence: bool = False
    actor_attributed: bool = False
    procedure_satisfied: bool = False
    authority_competent: bool = False
    required_mental_state_supported: bool = False
    mental_state_required: bool = False


@dataclass(frozen=True)
class GuardrailResult:
    permitted: bool
    status: NormativeStatus
    reason: str
    missing_requirements: tuple[str, ...] = ()


def evaluate_normative_claim(
    epistemic_status: EpistemicStatus,
    requested_status: NormativeStatus,
    basis: NormativeBasis | None = None,
) -> GuardrailResult:
    """Missingness alone never authorizes a normative label.

    A separate, complete evidentiary basis may support a bounded normative
    conclusion. This guardrail does not decide the law or moral merits.
    """
    if requested_status is NormativeStatus.NONE:
        return GuardrailResult(True, NormativeStatus.NONE,
                               "No normative conclusion requested.")

    if epistemic_status in {
        EpistemicStatus.NOT_RECORDED, EpistemicStatus.NOT_AVAILABLE,
        EpistemicStatus.NOT_PERFORMED, EpistemicStatus.NOT_APPLICABLE,
        EpistemicStatus.UNKNOWN, EpistemicStatus.NOT_DETECTED,
        EpistemicStatus.CONFLICTED,
    }:
        if basis is None:
            return GuardrailResult(False, NormativeStatus.NONE,
                "Epistemic missingness or uncertainty cannot itself establish a normative conclusion.",
                ("independent_normative_basis",))
    b = basis or NormativeBasis()
    checks = {
        "identified_rule_or_standard": b.rule_identified,
        "rule_applicability": b.rule_applicable,
        "defined_elements": b.elements_defined,
        "independent_evidence_for_elements": b.independent_element_evidence,
        "reliable_actor_attribution": b.actor_attributed,
        "required_procedure": b.procedure_satisfied,
        "competent_decision_authority": b.authority_competent,
    }
    if b.mental_state_required or requested_status is NormativeStatus.CULPABLE:
        checks["required_mental_state_evidence"] = b.required_mental_state_supported
    missing = tuple(name for name, passed in checks.items() if not passed)
    if missing:
        return GuardrailResult(False, NormativeStatus.NONE,
            "The requested normative conclusion lacks one or more independent prerequisites.",
            missing)
    return GuardrailResult(True, requested_status,
        "An independent, scoped normative basis is supplied; this is not an inference from missingness.")


def evaluate_recordkeeping_omission(
    duty_applied: bool,
    actor_attributed: bool,
    deadline_passed: bool,
    reliable_omission_evidence: bool,
    exception_or_extension: bool = False,
    procedure_satisfied: bool = False,
    authority_competent: bool = False,
) -> GuardrailResult:
    """Assess the recordkeeping proposition separately from underlying conduct."""
    if exception_or_extension:
        return GuardrailResult(False, NormativeStatus.NONE,
                               "An exception or extension must be evaluated before alleging omission.")
    if not all((duty_applied, actor_attributed, deadline_passed,
                reliable_omission_evidence, procedure_satisfied, authority_competent)):
        return GuardrailResult(False, NormativeStatus.NONE,
            "The recordkeeping omission is not established on the supplied facts.",
            tuple(name for name, ok in {
                "applicable_recordkeeping_duty": duty_applied,
                "responsible_actor": actor_attributed,
                "deadline_passed": deadline_passed,
                "reliable_evidence_of_omission": reliable_omission_evidence,
                "required_procedure": procedure_satisfied,
                "competent_authority": authority_competent,
            }.items() if not ok))
    return GuardrailResult(True, NormativeStatus.NON_COMPLIANT,
        "The specific recordkeeping duty is supported subject to the applicable standard; no conclusion about underlying conduct follows.")


def underlying_conduct_conclusion_from_recordkeeping(result: GuardrailResult) -> GuardrailResult:
    """A recordkeeping result never automatically transfers to underlying conduct."""
    return GuardrailResult(False, NormativeStatus.NONE,
        "A recordkeeping finding does not establish the legality, morality, or culpability of the underlying conduct.",
        ("independent_underlying_rule", "independent_underlying_evidence"))

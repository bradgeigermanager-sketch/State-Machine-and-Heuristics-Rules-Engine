"""Conservative evaluation of absent, omitted, inapplicable, and negative evidence.

Absence states are descriptive metadata. They never become a negative finding
without an applicable, valid, sufficiently sensitive method and an explicit
decision rule.
"""
from dataclasses import dataclass
from enum import Enum


class ObservationState(str, Enum):
    OBSERVED_POSITIVE = "OBSERVED_POSITIVE"
    NEGATIVE_RESULT = "NEGATIVE_RESULT"
    NOT_DETECTED = "NOT_DETECTED"
    NOT_PERFORMED = "NOT_PERFORMED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    NOT_REQUIRED = "NOT_REQUIRED"
    NOT_AVAILABLE = "NOT_AVAILABLE"
    NOT_RECORDED = "NOT_RECORDED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


class Finding(str, Enum):
    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


@dataclass(frozen=True)
class Evidence:
    state: ObservationState
    method_valid: bool = False
    applicable: bool = False
    required: bool = False
    sufficiently_sensitive: bool = False
    scope_match: bool = False
    time_match: bool = False
    reliable: bool = False
    provenance_present: bool = False
    target_detectable: bool = False
    contrary_evidence: bool = False


@dataclass(frozen=True)
class Evaluation:
    finding: Finding
    reason: str
    permitted_conclusion: str


def evaluate(e: Evidence) -> Evaluation:
    """Evaluate only what the evidence supports; never infer from a bare gap."""
    if e.state is ObservationState.CONFLICTED or e.contrary_evidence:
        return Evaluation(Finding.CONFLICTED,
                          "Materially conflicting evidence is present.",
                          "The claim cannot be resolved without examining the conflict.")

    if e.state is ObservationState.NOT_APPLICABLE:
        if e.applicable:
            return Evaluation(Finding.CONFLICTED,
                              "The record says not applicable while applicability is asserted.",
                              "Resolve the applicability conflict; do not score the absent test.")
        return Evaluation(Finding.NOT_APPLICABLE,
                          "The procedure was determined not to apply.",
                          "No result is implied; do not treat this as pass, fail, or non-compliance.")

    if e.state is ObservationState.NOT_REQUIRED:
        if e.required:
            return Evaluation(Finding.CONFLICTED,
                              "The record says not required while a governing requirement is asserted.",
                              "Resolve the requirement conflict.")
        return Evaluation(Finding.NOT_APPLICABLE,
                          "No applicable rule required this observation.",
                          "No result or adverse inference follows from its absence.")

    if e.state in {
        ObservationState.NOT_PERFORMED, ObservationState.NOT_AVAILABLE,
        ObservationState.NOT_RECORDED, ObservationState.UNKNOWN
    }:
        return Evaluation(Finding.UNKNOWN,
                          "No valid result is available; the reason for absence is not a result.",
                          "The target condition remains undetermined.")

    if e.state is ObservationState.NOT_DETECTED:
        if not (e.method_valid and e.applicable and e.sufficiently_sensitive
                and e.scope_match and e.time_match and e.reliable
                and e.provenance_present and e.target_detectable):
            return Evaluation(Finding.UNKNOWN,
                              "Non-detection lacks one or more validity or sensitivity conditions.",
                              "Only non-detection by the stated method may be reported.")
        return Evaluation(Finding.UNKNOWN,
                          "A valid method did not detect the target, but non-detection is not proof of absence.",
                          "Report bounded non-detection; do not claim absolute absence.")

    if e.state is ObservationState.NEGATIVE_RESULT:
        if not (e.method_valid and e.applicable and e.sufficiently_sensitive
                and e.scope_match and e.time_match and e.reliable
                and e.provenance_present):
            return Evaluation(Finding.UNKNOWN,
                              "The negative result is not adequately validated for this claim.",
                              "Do not use this result to refute the claim.")
        return Evaluation(Finding.REFUTED,
                          "A valid, applicable, reliable negative result meets the defined criterion.",
                          "Refute only the tested proposition, scope, method, and time window.")

    if e.state is ObservationState.OBSERVED_POSITIVE:
        if not (e.method_valid and e.applicable and e.scope_match
                and e.time_match and e.reliable and e.provenance_present):
            return Evaluation(Finding.UNKNOWN,
                              "Positive observation lacks required validity, scope, time, or provenance.",
                              "Do not generalize beyond the recorded observation.")
        return Evaluation(Finding.SUPPORTED,
                          "A valid positive observation supports the scoped claim.",
                          "Support only the proposition directly established by this observation.")

    return Evaluation(Finding.UNKNOWN, "Unrecognized or incomplete evidence state.",
                      "No substantive inference is permitted.")

"""Small, explicit rule engine for pipeline invocation and evidence integration."""
from dataclasses import dataclass, field
from enum import Enum
from typing import FrozenSet, Optional, Tuple


class Verdict(str, Enum):
    ALLOW_LIMITED = "ALLOW_LIMITED"
    CORROBORATE = "CORROBORATE"
    HOLD_REVIEW = "HOLD_REVIEW"
    DISREGARD_FOR_PURPOSE = "DISREGARD_FOR_PURPOSE"
    REJECT_INVOCATION = "REJECT_INVOCATION"


@dataclass(frozen=True)
class Invocation:
    purpose: str
    authority_basis: str
    relevant: bool
    necessary: bool
    privacy_cleared: bool
    permitted_scope: bool
    prerequisites_met: bool = True


@dataclass(frozen=True)
class Finding:
    finding_id: str
    source_id: str
    source_group: str
    claim_id: str
    relevant_to_claim: bool
    source_characterized: bool
    identity_resolved: bool
    temporally_adequate: bool
    claim_supported: bool
    materially_contradicted: bool = False
    high_impact: bool = False
    human_reviewed: bool = False
    limitations: Tuple[str, ...] = ()


@dataclass(frozen=True)
class IntegrationCandidate:
    left_entity_type: str
    right_entity_type: str
    relation: str
    relevant_to_purpose: bool
    temporally_compatible: bool
    evidence_compatible: bool
    entails_proposed_conclusion: bool
    ambiguity_resolved: bool = True
    privacy_cleared: bool = True


@dataclass(frozen=True)
class AssuranceResult:
    verdict: Verdict
    reasons: Tuple[str, ...]
    permitted_uses: Tuple[str, ...] = ()
    prohibited_inferences: Tuple[str, ...] = ()
    audit_required: bool = True


def assess_invocation(request: Invocation) -> AssuranceResult:
    failures = []
    if not request.purpose.strip():
        failures.append("specific_purpose_missing")
    if not request.authority_basis.strip():
        failures.append("authority_or_legitimate_basis_missing")
    if not request.relevant:
        failures.append("input_not_relevant_to_purpose")
    if not request.necessary:
        failures.append("input_not_necessary_or_proportionate")
    if not request.privacy_cleared:
        failures.append("privacy_or_authorization_gate_failed")
    if not request.permitted_scope:
        failures.append("requested_scope_not_permitted")
    if failures:
        # Privacy/scope failures reject; other incomplete gates hold for correction.
        hard = not request.privacy_cleared or not request.permitted_scope
        return AssuranceResult(
            Verdict.REJECT_INVOCATION if hard else Verdict.HOLD_REVIEW,
            tuple(failures),
        )
    if not request.prerequisites_met:
        return AssuranceResult(Verdict.HOLD_REVIEW, ("pipeline_prerequisites_not_met",))
    return AssuranceResult(Verdict.ALLOW_LIMITED, ("invocation_gates_satisfied",))


def assess_finding(finding: Finding, independent_source_count: int = 1) -> AssuranceResult:
    if not finding.relevant_to_claim:
        return AssuranceResult(Verdict.DISREGARD_FOR_PURPOSE, ("finding_not_relevant_to_claim",))
    if not finding.source_characterized:
        return AssuranceResult(Verdict.HOLD_REVIEW, ("source_provenance_insufficient",))
    if not finding.identity_resolved:
        return AssuranceResult(Verdict.HOLD_REVIEW, ("identity_or_entity_resolution_ambiguous",))
    if not finding.temporally_adequate:
        return AssuranceResult(Verdict.HOLD_REVIEW, ("temporal_scope_missing_or_stale",))
    if finding.materially_contradicted:
        return AssuranceResult(Verdict.HOLD_REVIEW, ("material_conflicting_evidence_preserved",))
    if finding.high_impact and not finding.human_reviewed:
        return AssuranceResult(Verdict.HOLD_REVIEW, ("high_impact_human_review_required",))
    if not finding.claim_supported:
        return AssuranceResult(Verdict.CORROBORATE, ("finding_does_not_establish_claim",))
    if independent_source_count < 2:
        return AssuranceResult(
            Verdict.CORROBORATE,
            ("independent_corroboration_not_established",),
            prohibited_inferences=("single_source_is_conclusive",),
        )
    return AssuranceResult(
        Verdict.ALLOW_LIMITED,
        ("claim_supported_with_independent_sources_within_scope",),
        permitted_uses=("bounded_claim_support_with_provenance_and_limitations",),
        prohibited_inferences=("ultimate_truth_or_universal_generalization",),
    )


def assess_integration(candidate: IntegrationCandidate) -> AssuranceResult:
    failures = []
    if not candidate.relevant_to_purpose:
        return AssuranceResult(Verdict.DISREGARD_FOR_PURPOSE, ("relationship_irrelevant_to_purpose",))
    if not candidate.privacy_cleared:
        return AssuranceResult(Verdict.REJECT_INVOCATION, ("privacy_or_authorization_gate_failed",))
    if not candidate.ambiguity_resolved:
        failures.append("entity_resolution_ambiguous")
    if not candidate.temporally_compatible:
        failures.append("temporal_scope_incompatible")
    if not candidate.evidence_compatible:
        failures.append("evidence_types_or_reference_systems_incompatible")
    if not candidate.entails_proposed_conclusion:
        failures.append("evidence_does_not_entail_proposed_conclusion")
    if failures:
        return AssuranceResult(
            Verdict.HOLD_REVIEW,
            tuple(failures),
            prohibited_inferences=("proposed_relationship_or_conclusion",),
        )
    return AssuranceResult(
        Verdict.ALLOW_LIMITED,
        ("relationship_supported_for_stated_purpose",),
        permitted_uses=("explicit_relation_with_provenance_and_time_scope",),
        prohibited_inferences=("unstated_endorsement_causation_or_responsibility",),
    )


def independent_source_count(source_groups: Tuple[str, ...]) -> int:
    """Count distinct source lineages, not URLs, copies, or search-result rows."""
    return len({group.strip() for group in source_groups if group.strip()})


def non_entailment_checks(facts: FrozenSet[str]) -> Tuple[str, ...]:
    """Return invalid inference patterns detected in a proposed fact set."""
    rules = (
        ({"unknown", "conclude_false"}, "unknown_does_not_entail_false"),
        ({"no_results", "conclude_nonexistent"}, "no_results_do_not_entail_nonexistence"),
        ({"not_measured", "conclude_zero"}, "not_measured_does_not_entail_zero"),
        ({"not_recorded", "conclude_not_occurred"}, "not_recorded_does_not_entail_not_occurred"),
        ({"association", "conclude_endorsement"}, "association_does_not_entail_endorsement"),
        ({"association", "conclude_wrongdoing"}, "association_does_not_entail_wrongdoing"),
        ({"proximity", "conclude_contact"}, "proximity_does_not_entail_contact"),
        ({"proximity", "conclude_causation"}, "proximity_does_not_entail_causation"),
        ({"authenticated", "conclude_true"}, "authentication_does_not_entail_truth"),
        ({"coordinate", "conclude_occupancy"}, "coordinate_does_not_entail_occupancy"),
        ({"repeated_same_source", "conclude_independent"}, "repetition_does_not_entail_independence"),
    )
    return tuple(message for antecedents, message in rules if antecedents.issubset(facts))

"""Guardrails for causal attribution and reason verification.

This is a conservative reference evaluator, not a legal causation engine.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable


class EpistemicStatus(str, Enum):
    ESTABLISHED = "ESTABLISHED"
    SUPPORTED_INFERENCE = "SUPPORTED_INFERENCE"
    PLAUSIBLE = "PLAUSIBLE"
    UNKNOWN = "UNKNOWN"
    NOT_DOCUMENTED = "NOT_DOCUMENTED"
    NOT_SEEKED = "NOT_SEEKED"
    UNAVAILABLE = "UNAVAILABLE"
    DISPUTED = "DISPUTED"
    CONFLICTED = "CONFLICTED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class PropositionKind(str, Enum):
    OCCURRENCE = "OCCURRENCE"
    DESCRIPTION = "DESCRIPTION"
    CAUSE = "CAUSE"
    MOTIVATION = "MOTIVATION"
    PURPOSE = "PURPOSE"
    RATIONALE_STATED = "RATIONALE_STATED"
    RATIONALE_OPERATIVE = "RATIONALE_OPERATIVE"
    CAUSAL_RESPONSIBILITY = "CAUSAL_RESPONSIBILITY"
    FAULT = "FAULT"
    CULPABILITY = "CULPABILITY"


@dataclass(frozen=True)
class InquiryRecord:
    sources_expected: tuple[str, ...] = ()
    sources_searched: tuple[str, ...] = ()
    search_scope_recorded: bool = False
    search_date_recorded: bool = False
    requests_and_responses_recorded: bool = False
    participant_clarification_sought: bool = False
    clarification_not_practicable_reason: str | None = None

    @property
    def adequate_to_claim_no_record_found(self) -> bool:
        return (
            bool(self.sources_searched)
            and self.search_scope_recorded
            and self.search_date_recorded
        )

    @property
    def inquiry_complete(self) -> bool:
        return self.adequate_to_claim_no_record_found and (
            self.participant_clarification_sought
            or bool(self.clarification_not_practicable_reason)
            or self.requests_and_responses_recorded
        )


@dataclass(frozen=True)
class CausalEvidence:
    proposition: PropositionKind
    status: EpistemicStatus
    evidence_ids: tuple[str, ...] = ()
    direct: bool = False
    reliable: bool = False
    contemporaneous: bool = False
    scope_defined: bool = False
    alternatives_considered: bool = False
    contrary_evidence: bool = False
    stated_reason_only: bool = False
    premises: tuple[str, ...] = ()


@dataclass(frozen=True)
class CausalDecision:
    status: EpistemicStatus
    permitted_conclusion: str
    blocked_reason: str | None = None
    limitations: tuple[str, ...] = ()


def evaluate_reason_inquiry(inquiry: InquiryRecord) -> CausalDecision:
    if not inquiry.sources_searched:
        return CausalDecision(
            EpistemicStatus.NOT_SEEKED,
            "Relevant sources have not been searched; no conclusion about record absence is permitted.",
        )
    if not inquiry.adequate_to_claim_no_record_found:
        return CausalDecision(
            EpistemicStatus.UNKNOWN,
            "Search occurred but its scope or date is not adequately recorded.",
        )
    if not inquiry.inquiry_complete:
        return CausalDecision(
            EpistemicStatus.UNKNOWN,
            "Search is documented, but reasonable clarification/request steps remain unaccounted for.",
        )
    return CausalDecision(
        EpistemicStatus.NOT_DOCUMENTED,
        "No relevant record was located within the specifically documented search scope; universal absence is not established.",
        limitations=("Do not generalize beyond sources and scope searched.",),
    )


def evaluate_causal_proposition(evidence: CausalEvidence) -> CausalDecision:
    kind = evidence.proposition
    if evidence.status in {
        EpistemicStatus.UNKNOWN, EpistemicStatus.NOT_SEEKED,
        EpistemicStatus.NOT_DOCUMENTED, EpistemicStatus.UNAVAILABLE,
        EpistemicStatus.DISPUTED, EpistemicStatus.CONFLICTED,
    }:
        return CausalDecision(
            evidence.status,
            f"{kind.value} remains unestablished; do not substitute an assumed explanation.",
            blocked_reason="Evidence status does not support a definitive attribution.",
        )
    if evidence.status == EpistemicStatus.NOT_APPLICABLE:
        return CausalDecision(EpistemicStatus.NOT_APPLICABLE, "This proposition is not applicable.")

    if kind == PropositionKind.RATIONALE_STATED:
        if evidence.evidence_ids and evidence.scope_defined:
            return CausalDecision(
                EpistemicStatus.ESTABLISHED,
                "The identified source records that this reason was stated; actual operative motivation is not thereby established.",
            )
        return CausalDecision(EpistemicStatus.UNKNOWN, "The fact that a reason was stated is not adequately sourced.")

    if kind in {PropositionKind.MOTIVATION, PropositionKind.RATIONALE_OPERATIVE,
                PropositionKind.CULPABILITY, PropositionKind.FAULT} and evidence.stated_reason_only:
        return CausalDecision(
            EpistemicStatus.UNKNOWN,
            "A stated reason alone does not establish actual motivation, operative rationale, fault, or culpability.",
            blocked_reason="Evidence supports only that a reason was stated.",
        )

    if evidence.status == EpistemicStatus.SUPPORTED_INFERENCE:
        if not evidence.premises or not evidence.alternatives_considered or not evidence.scope_defined:
            return CausalDecision(
                EpistemicStatus.UNKNOWN,
                "Inference is not adequately bounded; identify premises, alternatives, and scope.",
                blocked_reason="Inference guardrails incomplete.",
            )
        return CausalDecision(
            EpistemicStatus.SUPPORTED_INFERENCE,
            "A bounded inference may be reported with its premises and limitations; do not present it as definitive fact.",
            limitations=("Inference, not direct establishment.",),
        )

    if not evidence.evidence_ids or not evidence.reliable or not evidence.scope_defined:
        return CausalDecision(
            EpistemicStatus.UNKNOWN,
            "Evidence identity, reliability, or scope is insufficient for the requested conclusion.",
            blocked_reason="Required evidentiary basis is incomplete.",
        )
    if kind in {PropositionKind.CAUSE, PropositionKind.CAUSAL_RESPONSIBILITY}:
        if not evidence.alternatives_considered:
            return CausalDecision(
                EpistemicStatus.UNKNOWN,
                "Causal attribution requires consideration of plausible alternative causes.",
                blocked_reason="Alternative causes not assessed.",
            )
    if kind in {PropositionKind.MOTIVATION, PropositionKind.PURPOSE,
                PropositionKind.RATIONALE_OPERATIVE, PropositionKind.FAULT,
                PropositionKind.CULPABILITY} and not (evidence.direct or evidence.contemporaneous):
        return CausalDecision(
            EpistemicStatus.UNKNOWN,
            "Subjective reason or fault is not established by indirect, non-contemporaneous evidence alone.",
            blocked_reason="No adequate direct or contemporaneous support.",
        )
    if evidence.contrary_evidence:
        return CausalDecision(
            EpistemicStatus.DISPUTED,
            "Material contrary evidence exists; preserve competing explanations pending resolution.",
        )
    return CausalDecision(
        EpistemicStatus.ESTABLISHED,
        f"The proposition is supported within its defined scope: {kind.value}.",
    )


def association_entails_cause_or_motive(association: str) -> bool:
    """No relationship/role/access/opportunity association entails cause or motive."""
    return False

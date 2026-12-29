"""Domain adapter for the border-inspections educational knowledge pack.

This adapter creates separate, conservative review workflows for traveler,
cargo, and agriculture inspection. It does not encode legal outcomes, grant
authority, or direct operational activity.
"""
from workflow_registry import EvidenceRequirement, TransitionRule, WorkflowDefinition


COMMON_STATES = (
    "DRAFT", "SCOPE_ESTABLISHED", "AUTHORITY_REVIEWED", "INSPECTION_RECORDED",
    "FINDINGS_REVIEWED", "DISPOSITION_AUTHORIZED", "DISPOSITION_RECORDED",
    "INDEPENDENTLY_VERIFIED", "PAUSED_PENDING_EVIDENCE",
    "REFERRED_FOR_COMPETENT_REVIEW", "CLOSED_WITHOUT_DISPOSITION", "CANCELLED",
)

DOMAIN_CONFIG = {
    "traveler": {
        "definition_id": "border-inspection.traveler-review",
        "scope_requirement": "traveler-jurisdiction-and-inspection-scope",
        "inspection_requirement": "traveler-encounter-and-inspection-record",
        "finding_requirement": "traveler-findings-and-limitations",
        "disposition_requirement": "traveler-disposition-legal-basis-and-process",
        "safeguard_requirement": "traveler-rights-and-protection-review",
        "verification_requirement": "traveler-disposition-verification",
        "description": "Review lifecycle for traveler-related inspection; admission, withdrawal, referral, detention, and removal outcomes remain governed by separately verified authority.",
    },
    "cargo": {
        "definition_id": "border-inspection.cargo-review",
        "scope_requirement": "cargo-jurisdiction-and-shipment-scope",
        "inspection_requirement": "cargo-manifest-and-examination-record",
        "finding_requirement": "cargo-findings-and-measurement-limitations",
        "disposition_requirement": "cargo-release-hold-or-seizure-legal-basis",
        "safeguard_requirement": "cargo-owner-notice-and-review-safeguards",
        "verification_requirement": "cargo-disposition-and-chain-of-custody-verification",
        "description": "Review lifecycle for cargo and shipment inspection; release, hold, seizure, re-export, and destruction are not inferred by this template.",
    },
    "agriculture": {
        "definition_id": "border-inspection.agriculture-biosecurity-review",
        "scope_requirement": "agriculture-jurisdiction-and-commodity-scope",
        "inspection_requirement": "agriculture-declaration-and-inspection-record",
        "finding_requirement": "agriculture-identification-and-risk-findings",
        "disposition_requirement": "agriculture-quarantine-treatment-or-other-legal-basis",
        "safeguard_requirement": "agriculture-notice-and-disposition-safeguards",
        "verification_requirement": "agriculture-disposition-and-treatment-verification",
        "description": "Review lifecycle for agricultural and biosecurity inspection; pest status and quarantine/treatment decisions require competent, current evidence.",
    },
}


def build_border_workflow_definition(domain: str) -> WorkflowDefinition:
    """Build one domain-specific definition over the shared review lifecycle."""
    if domain not in DOMAIN_CONFIG:
        raise ValueError(f"unsupported border workflow domain: {domain}")
    cfg = DOMAIN_CONFIG[domain]
    rules = [
        TransitionRule("DRAFT", "SCOPE_ESTABLISHED", ("scope-reviewer",),
                       (EvidenceRequirement(cfg["scope_requirement"]),
                        EvidenceRequirement("jurisdiction-and-effective-date"))),
        TransitionRule("SCOPE_ESTABLISHED", "AUTHORITY_REVIEWED", ("legal-reviewer",),
                       (EvidenceRequirement("current-primary-authority"),
                        EvidenceRequirement("policy-version-and-applicability"))),
        TransitionRule("AUTHORITY_REVIEWED", "INSPECTION_RECORDED", ("inspector",),
                       (EvidenceRequirement(cfg["inspection_requirement"]),)),
        TransitionRule("INSPECTION_RECORDED", "FINDINGS_REVIEWED", ("assessor",),
                       (EvidenceRequirement(cfg["finding_requirement"]),
                        EvidenceRequirement("uncertainty-and-alternatives-recorded"))),
        TransitionRule("FINDINGS_REVIEWED", "DISPOSITION_AUTHORIZED", ("approver",),
                       (EvidenceRequirement(cfg["disposition_requirement"]),
                        EvidenceRequirement(cfg["safeguard_requirement"])),
                       distinct_roles=(("requester", "current_actor"),)),
        TransitionRule("DISPOSITION_AUTHORIZED", "DISPOSITION_RECORDED", ("executor",),
                       requires_authorization=True,
                       distinct_roles=(("approver", "current_actor"),)),
        TransitionRule("DISPOSITION_RECORDED", "INDEPENDENTLY_VERIFIED", ("verifier",),
                       (EvidenceRequirement(cfg["verification_requirement"]),),
                       distinct_roles=(("executor", "current_actor"),)),
    ]
    for source in COMMON_STATES:
        if source not in {
            "INDEPENDENTLY_VERIFIED", "CLOSED_WITHOUT_DISPOSITION", "CANCELLED",
        }:
            for target, roles in (
                ("PAUSED_PENDING_EVIDENCE", ("assessor",)),
                ("REFERRED_FOR_COMPETENT_REVIEW", ("supervisor",)),
                ("CLOSED_WITHOUT_DISPOSITION", ("workflow-owner",)),
                ("CANCELLED", ("workflow-owner",)),
            ):
                if source != target:
                    rules.append(TransitionRule(source, target, roles))
    return WorkflowDefinition(
        cfg["definition_id"], "1.0.0", "DRAFT", COMMON_STATES, tuple(rules),
        cfg["description"],
    )


def build_border_workflow_definitions() -> tuple[WorkflowDefinition, ...]:
    """Return distinct definitions; no traveler/cargo/agriculture state sharing."""
    return tuple(build_border_workflow_definition(domain)
                 for domain in ("traveler", "cargo", "agriculture"))

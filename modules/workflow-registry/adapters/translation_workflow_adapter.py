"""Adapter definition connecting storage translation to the universal registry.

This maps the existing translation lifecycle onto shared transition gates.
Domain planning and equivalence calculations remain in the translation module.
"""
from workflow_registry import (
    EvidenceRequirement, TransitionRule, WorkflowDefinition, WorkflowRegistry,
)


def build_translation_workflow_definition() -> WorkflowDefinition:
    states = (
        "DRAFT", "READY_FOR_REVIEW", "CONDITIONAL_REVIEW", "NEEDS_EVIDENCE",
        "BLOCKED", "AUTHORIZED", "EXECUTION_RECORDED", "VERIFYING",
        "VERIFIED", "FAILED", "CANCELLED",
    )
    rules = [
        TransitionRule("DRAFT", "READY_FOR_REVIEW", ("assessor",),
                       (EvidenceRequirement("assessment-recorded"),)),
        TransitionRule("DRAFT", "CONDITIONAL_REVIEW", ("assessor",),
                       (EvidenceRequirement("assessment-recorded"),)),
        TransitionRule("DRAFT", "NEEDS_EVIDENCE", ("assessor",)),
        TransitionRule("DRAFT", "BLOCKED", ("assessor",)),
    ]
    for source in ("NEEDS_EVIDENCE", "BLOCKED"):
        rules.extend((
            TransitionRule(source, "READY_FOR_REVIEW", ("assessor",),
                           (EvidenceRequirement("reassessment-recorded"),)),
            TransitionRule(source, "CONDITIONAL_REVIEW", ("assessor",),
                           (EvidenceRequirement("reassessment-recorded"),)),
            TransitionRule(source, "NEEDS_EVIDENCE", ("assessor",)),
            TransitionRule(source, "BLOCKED", ("assessor",)),
        ))
    rules.extend((
        TransitionRule("READY_FOR_REVIEW", "AUTHORIZED", ("approver",),
                       (EvidenceRequirement("approval-recorded"),),
                       distinct_roles=(("requester", "current_actor"),)),
        TransitionRule("CONDITIONAL_REVIEW", "AUTHORIZED", ("approver",),
                       (EvidenceRequirement("approval-recorded"),
                        EvidenceRequirement("conditions-accepted")),
                       distinct_roles=(("requester", "current_actor"),)),
        TransitionRule("AUTHORIZED", "EXECUTION_RECORDED", ("executor",),
                       requires_authorization=True,
                       distinct_roles=(("approver", "current_actor"),)),
        TransitionRule("EXECUTION_RECORDED", "VERIFYING", ("executor",),
                       (EvidenceRequirement("execution-success"),)),
        TransitionRule("EXECUTION_RECORDED", "FAILED", ("executor",)),
        TransitionRule("VERIFYING", "VERIFIED", ("verifier",),
                       (EvidenceRequirement("verification-complete"),),
                       distinct_roles=(("executor", "current_actor"),)),
        TransitionRule("VERIFYING", "FAILED", ("verifier",)),
    ))
    for source in states:
        if source not in {"VERIFIED", "FAILED", "CANCELLED"}:
            rules.append(TransitionRule(source, "CANCELLED", ("workflow-owner",)))
    return WorkflowDefinition(
        "storage-translation.governed-lifecycle", "1.0.0", "DRAFT",
        states, tuple(rules),
        "Adapter for the storage translation workflow; domain assessments remain external.",
    )


def register_translation_workflow(registry: WorkflowRegistry,
                                  created_at: str) -> WorkflowDefinition:
    definition = build_translation_workflow_definition()
    registry.register_definition(definition, created_at)
    return definition

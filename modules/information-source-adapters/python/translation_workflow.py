"""Governed lifecycle for storage translation assessments.

This is an append-only decision-record model. It does not execute converters,
grant external permissions, or verify data itself; it records explicit review,
authorization, execution, and independent verification evidence.
"""
from dataclasses import dataclass, replace
from enum import Enum
from typing import Iterable

from translation_planner import PlanStatus, TranslationPlan


class WorkflowState(str, Enum):
    DRAFT = "DRAFT"
    READY_FOR_REVIEW = "READY_FOR_REVIEW"
    CONDITIONAL_REVIEW = "CONDITIONAL_REVIEW"
    NEEDS_EVIDENCE = "NEEDS_EVIDENCE"
    BLOCKED = "BLOCKED"
    AUTHORIZED = "AUTHORIZED"
    EXECUTION_RECORDED = "EXECUTION_RECORDED"
    VERIFYING = "VERIFYING"
    VERIFIED = "VERIFIED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class WorkflowError(ValueError):
    pass



class FindingStatus(str, Enum):
    SUPPORTS = "SUPPORTS"
    CONTRADICTS = "CONTRADICTS"
    INCONCLUSIVE = "INCONCLUSIVE"


@dataclass(frozen=True)
class AssessmentFinding:
    property_id: str
    scope: str
    status: FindingStatus
    evidence_ref: str

    def __post_init__(self):
        if not self.property_id.strip() or not self.scope.strip() or not self.evidence_ref.strip():
            raise WorkflowError("finding property, scope, and evidence reference are required")


@dataclass(frozen=True)
class WorkflowEvent:
    event_type: str
    event_ref: str
    actor_ref: str
    evidence_refs: tuple[str, ...] = ()
    details: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class TranslationWorkflow:
    workflow_id: str
    requester_ref: str
    state: WorkflowState = WorkflowState.DRAFT
    route_id: str | None = None
    plan_status: PlanStatus | None = None
    required_dimensions: frozenset[str] = frozenset()
    authorization_ref: str | None = None
    approver_ref: str | None = None
    executor_ref: str | None = None
    execution_ref: str | None = None
    result_ref: str | None = None
    verifier_ref: str | None = None
    verification_ref: str | None = None
    passed_dimensions: frozenset[str] = frozenset()
    failed_dimensions: frozenset[str] = frozenset()
    event_log: tuple[WorkflowEvent, ...] = ()


def create_workflow(workflow_id: str, requester_ref: str) -> TranslationWorkflow:
    if not workflow_id.strip() or not requester_ref.strip():
        raise WorkflowError("workflow id and requester reference are required")
    event = WorkflowEvent("CREATED", f"{workflow_id}:created", requester_ref)
    return TranslationWorkflow(workflow_id, requester_ref, event_log=(event,))


def _append(record: TranslationWorkflow, state: WorkflowState,
            event: WorkflowEvent, **changes) -> TranslationWorkflow:
    if any(e.event_ref == event.event_ref for e in record.event_log):
        raise WorkflowError("event references must be unique within a workflow")
    return replace(record, state=state, event_log=record.event_log + (event,), **changes)


def _event(event_type: str, event_ref: str, actor_ref: str,
           evidence_refs: Iterable[str] = (), **details) -> WorkflowEvent:
    if not event_ref.strip() or not actor_ref.strip():
        raise WorkflowError("event and actor references are required")
    refs = tuple(evidence_refs)
    if any(not ref.strip() for ref in refs):
        raise WorkflowError("evidence references must be non-empty")
    return WorkflowEvent(event_type, event_ref, actor_ref, refs,
                         tuple(sorted((key, str(value)) for key, value in details.items())))


def record_assessment(record: TranslationWorkflow, plan: TranslationPlan,
                      assessment_ref: str, assessor_ref: str,
                      evidence_refs: Iterable[str] = (),
                      findings: Iterable[AssessmentFinding] = ()) -> TranslationWorkflow:
    allowed = {WorkflowState.DRAFT, WorkflowState.NEEDS_EVIDENCE,
               WorkflowState.CONDITIONAL_REVIEW, WorkflowState.READY_FOR_REVIEW,
               WorkflowState.BLOCKED}
    if record.state not in allowed:
        raise WorkflowError("assessment cannot be recorded from the current state")
    if plan.execution_performed:
        raise WorkflowError("planner output must not claim execution")
    if plan.purpose.strip() == "" or plan.scope.strip() == "":
        raise WorkflowError("assessment must retain purpose and scope")
    dimensions = frozenset(dimension for dimension, _ in plan.test_plan)
    state_by_status = {
        PlanStatus.READY: WorkflowState.READY_FOR_REVIEW,
        PlanStatus.CONDITIONAL: WorkflowState.CONDITIONAL_REVIEW,
        PlanStatus.NEEDS_EVIDENCE: WorkflowState.NEEDS_EVIDENCE,
        PlanStatus.BLOCKED: WorkflowState.BLOCKED,
    }
    state = state_by_status[plan.status]
    required_properties = (set(plan.preserved_properties) |
                           set(plan.loss_risks) |
                           set(plan.unresolved_properties))
    findings = tuple(findings)
    contradictions = [f for f in findings if f.status == FindingStatus.CONTRADICTS]
    inconclusive = [f for f in findings if f.status == FindingStatus.INCONCLUSIVE]
    for finding in findings:
        if finding.scope != plan.scope:
            raise WorkflowError("finding scope must match the assessed scope exactly")
        if finding.property_id not in required_properties:
            raise WorkflowError("finding property is outside the assessed requirements")
    if contradictions:
        state = WorkflowState.BLOCKED
    elif inconclusive and state in {WorkflowState.READY_FOR_REVIEW,
                                    WorkflowState.CONDITIONAL_REVIEW}:
        state = WorkflowState.NEEDS_EVIDENCE
    finding_refs = tuple(f.evidence_ref for f in findings)
    event = _event("ASSESSMENT_RECORDED", assessment_ref, assessor_ref,
                   tuple(evidence_refs) + finding_refs,
                   route_id=plan.route_id or "none",
                   plan_status=plan.status.value, effective_state=state.value,
                   purpose=plan.purpose, scope=plan.scope,
                   contradiction_count=len(contradictions),
                   inconclusive_count=len(inconclusive))
    effective_plan_status = {
        WorkflowState.BLOCKED: PlanStatus.BLOCKED,
        WorkflowState.NEEDS_EVIDENCE: PlanStatus.NEEDS_EVIDENCE,
    }.get(state, plan.status)
    return _append(record, state, event, route_id=plan.route_id,
                   plan_status=effective_plan_status, required_dimensions=dimensions,
                   authorization_ref=None, approver_ref=None)


def record_additional_evidence(record: TranslationWorkflow, evidence_ref: str,
                               actor_ref: str, event_ref: str) -> TranslationWorkflow:
    if record.state != WorkflowState.NEEDS_EVIDENCE:
        raise WorkflowError("additional evidence is only accepted while NEEDS_EVIDENCE")
    event = _event("EVIDENCE_ADDED", event_ref, actor_ref, (evidence_ref,))
    # Evidence does not itself change the assessment; an assessor must rerun it.
    return _append(record, record.state, event)


def authorize_workflow(record: TranslationWorkflow, approval_ref: str,
                       approver_ref: str, scope_confirmed: bool,
                       conditions_accepted: bool = False,
                       evidence_refs: Iterable[str] = ()) -> TranslationWorkflow:
    if record.state not in {WorkflowState.READY_FOR_REVIEW, WorkflowState.CONDITIONAL_REVIEW}:
        raise WorkflowError("workflow is not eligible for authorization review")
    if approver_ref == record.requester_ref:
        raise WorkflowError("requester cannot be the sole approver")
    if not scope_confirmed:
        raise WorkflowError("approver must explicitly confirm the assessed scope")
    if record.state == WorkflowState.CONDITIONAL_REVIEW and not conditions_accepted:
        raise WorkflowError("conditional assumptions must be explicitly accepted")
    event = _event("AUTHORIZED", approval_ref, approver_ref, evidence_refs,
                   scope_confirmed=True, conditions_accepted=conditions_accepted,
                   assessed_route=record.route_id or "none")
    return _append(record, WorkflowState.AUTHORIZED, event,
                   authorization_ref=approval_ref, approver_ref=approver_ref)


def record_execution_start(record: TranslationWorkflow, execution_ref: str,
                           executor_ref: str, authorization_ref: str,
                           evidence_refs: Iterable[str] = ()) -> TranslationWorkflow:
    if record.state != WorkflowState.AUTHORIZED:
        raise WorkflowError("execution requires an authorized workflow")
    if authorization_ref != record.authorization_ref:
        raise WorkflowError("execution authorization reference does not match")
    if executor_ref in {record.requester_ref, record.approver_ref}:
        raise WorkflowError("executor must be independent of requester and approver")
    event = _event("EXECUTION_RECORDED", execution_ref, executor_ref,
                   evidence_refs, authorization_ref=authorization_ref)
    return _append(record, WorkflowState.EXECUTION_RECORDED, event,
                   executor_ref=executor_ref, execution_ref=execution_ref)


def record_execution_result(record: TranslationWorkflow, result_ref: str,
                             executor_ref: str, execution_succeeded: bool,
                             evidence_refs: Iterable[str] = ()) -> TranslationWorkflow:
    if record.state != WorkflowState.EXECUTION_RECORDED:
        raise WorkflowError("execution result requires a recorded execution")
    if executor_ref != record.executor_ref:
        raise WorkflowError("execution result actor does not match recorded executor")
    event = _event("EXECUTION_SUCCEEDED" if execution_succeeded else "EXECUTION_FAILED",
                   result_ref, executor_ref, evidence_refs,
                   execution_ref=record.execution_ref)
    state = WorkflowState.VERIFYING if execution_succeeded else WorkflowState.FAILED
    return _append(record, state, event, result_ref=result_ref)


def record_verification(record: TranslationWorkflow, verification_ref: str,
                        verifier_ref: str, passed_dimensions: Iterable[str],
                        failed_dimensions: Iterable[str] = (),
                        evidence_refs: Iterable[str] = ()) -> TranslationWorkflow:
    if record.state != WorkflowState.VERIFYING:
        raise WorkflowError("verification requires a successful recorded execution")
    if verifier_ref in {record.requester_ref, record.approver_ref, record.executor_ref}:
        raise WorkflowError("verifier must be independent of requester, approver, and executor")
    passed, failed = frozenset(passed_dimensions), frozenset(failed_dimensions)
    if passed & failed:
        raise WorkflowError("a dimension cannot both pass and fail")
    if not (passed | failed) <= record.required_dimensions:
        raise WorkflowError("verification includes dimensions outside the approved test plan")
    if not evidence_refs:
        raise WorkflowError("verification requires evidence references")
    complete = record.required_dimensions <= passed and not failed
    state = WorkflowState.VERIFIED if complete else WorkflowState.FAILED
    event = _event("VERIFICATION_RECORDED", verification_ref, verifier_ref,
                   evidence_refs, passed=",".join(sorted(passed)),
                   failed=",".join(sorted(failed)), complete=complete)
    return _append(record, state, event, verifier_ref=verifier_ref,
                   verification_ref=verification_ref, passed_dimensions=passed,
                   failed_dimensions=failed)


def cancel_workflow(record: TranslationWorkflow, event_ref: str,
                    actor_ref: str, reason_ref: str) -> TranslationWorkflow:
    if record.state in {WorkflowState.VERIFIED, WorkflowState.CANCELLED}:
        raise WorkflowError("verified or already-cancelled workflows cannot be cancelled")
    event = _event("CANCELLED", event_ref, actor_ref, (reason_ref,))
    return _append(record, WorkflowState.CANCELLED, event)

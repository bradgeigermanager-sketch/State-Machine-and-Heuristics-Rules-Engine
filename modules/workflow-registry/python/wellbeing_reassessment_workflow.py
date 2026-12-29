"""Append-only workflow adapter for wellbeing reassessment prompts.

Uses the generic WorkflowRegistry event stream. Events do not alter the workflow
state and do not constitute clinical assessment or disposition.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

from workflow_registry import RegistryError, WorkflowRegistry


OUTCOMES = {
    "REASSESSMENT_COMPLETED", "NO_CHANGE_REPORTED", "INFORMATION_UPDATED",
    "UNABLE_TO_COMPLETE", "DECLINED", "NOT_APPLICABLE", "INCONCLUSIVE",
    "REFERRED_FOR_QUALIFIED_REVIEW",
}


def _dt(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise RegistryError(f"{field} is required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise RegistryError(f"{field} must be ISO-8601") from exc
    if parsed.tzinfo is None:
        raise RegistryError(f"{field} must include a timezone")
    return parsed


class WellbeingReassessmentWorkflow:
    """Records trigger, ownership, acknowledgment, outcomes, and escalations."""

    def __init__(self, registry: WorkflowRegistry):
        self.registry = registry

    def _events(self, workflow_id: str, reassessment_ref: str) -> list[dict]:
        self.registry.get_instance(workflow_id)
        return [e for e in self.registry.list_events(workflow_id)
                if e["payload_json"] and
                __import__("json").loads(e["payload_json"]).get("reassessment_ref") == reassessment_ref]

    @staticmethod
    def _payload(event: dict) -> dict:
        import json
        return json.loads(event["payload_json"])

    def create_trigger(self, workflow_id: str, reassessment_ref: str,
                       event_id: str, actor_ref: str, occurred_at: str,
                       trigger_result: Mapping[str, Any], owner_ref: str,
                       due_at: str, source_refs: tuple[str, ...] = ()) -> None:
        _dt(occurred_at, "occurred_at")
        due = _dt(due_at, "due_at")
        if due <= _dt(occurred_at, "occurred_at"):
            raise RegistryError("due_at must follow trigger creation")
        if not reassessment_ref.strip() or not owner_ref.strip():
            raise RegistryError("reassessment_ref and owner_ref are required")
        state = trigger_result.get("state")
        if state not in {"MANDATORY_REASSESSMENT", "HUMAN_REVIEW", "OPTIONAL_REVIEW"}:
            raise RegistryError("only an explicit review trigger may create a reassessment task")
        if trigger_result.get("automatic_disposition") not in (None, "NONE"):
            raise RegistryError("trigger result must not carry an automatic disposition")
        existing = self._events(workflow_id, reassessment_ref)
        if existing:
            raise RegistryError("reassessment reference already exists")
        self.registry.record_workflow_event(
            workflow_id, event_id, "REASSESSMENT_TRIGGERED", actor_ref, occurred_at,
            {"reassessment_ref": reassessment_ref, "trigger_state": state,
             "policy_ref": trigger_result.get("policy_ref"),
             "policy_version": trigger_result.get("policy_version"),
             "assessment_ref": trigger_result.get("assessment_ref"),
             "triggers": list(trigger_result.get("triggers", [])),
             "owner_ref": owner_ref, "due_at": due_at,
             "source_refs": list(source_refs), "status": "OPEN",
             "clinical_disposition": "NONE"})

    def acknowledge(self, workflow_id: str, reassessment_ref: str,
                    event_id: str, actor_ref: str, occurred_at: str) -> None:
        events = self._events(workflow_id, reassessment_ref)
        if not events or events[0]["event_type"] != "REASSESSMENT_TRIGGERED":
            raise RegistryError("reassessment trigger does not exist")
        trigger = self._payload(events[0])
        if _dt(occurred_at, "occurred_at") < _dt(events[0]["occurred_at"], "trigger.occurred_at"):
            raise RegistryError("acknowledgment cannot precede trigger creation")
        if actor_ref != trigger["owner_ref"]:
            raise RegistryError("only the assigned owner may acknowledge this task")
        if any(e["event_type"] == "REASSESSMENT_ACKNOWLEDGED" for e in events):
            raise RegistryError("reassessment has already been acknowledged")
        if any(e["event_type"] == "REASSESSMENT_OUTCOME_RECORDED" for e in events):
            raise RegistryError("cannot acknowledge after an outcome is recorded")
        self.registry.record_workflow_event(
            workflow_id, event_id, "REASSESSMENT_ACKNOWLEDGED", actor_ref, occurred_at,
            {"reassessment_ref": reassessment_ref, "owner_ref": actor_ref,
             "status": "ACKNOWLEDGED", "clinical_disposition": "NONE"},
            causation_id=events[0]["event_id"])

    def record_outcome(self, workflow_id: str, reassessment_ref: str,
                       event_id: str, actor_ref: str, occurred_at: str,
                       outcome: str, evidence_refs: tuple[str, ...] = (),
                       note_ref: str | None = None) -> None:
        events = self._events(workflow_id, reassessment_ref)
        if not events or events[0]["event_type"] != "REASSESSMENT_TRIGGERED":
            raise RegistryError("reassessment trigger does not exist")
        trigger = self._payload(events[0])
        acknowledgments = [e for e in events if e["event_type"] == "REASSESSMENT_ACKNOWLEDGED"]
        if not acknowledgments:
            raise RegistryError("outcome cannot be recorded before acknowledgment")
        if _dt(occurred_at, "occurred_at") < _dt(acknowledgments[0]["occurred_at"], "acknowledged_at"):
            raise RegistryError("outcome cannot precede acknowledgment")
        if any(e["event_type"] == "REASSESSMENT_OUTCOME_RECORDED" for e in events):
            raise RegistryError("outcome is already recorded; append a new review cycle instead")
        if outcome not in OUTCOMES:
            raise RegistryError("unsupported outcome")
        if outcome == "REASSESSMENT_COMPLETED" and not evidence_refs and not note_ref:
            raise RegistryError("completed outcome requires an evidence or review-note reference")
        self.registry.record_workflow_event(
            workflow_id, event_id, "REASSESSMENT_OUTCOME_RECORDED", actor_ref, occurred_at,
            {"reassessment_ref": reassessment_ref, "outcome": outcome,
             "evidence_refs": list(evidence_refs), "note_ref": note_ref,
             "status": "OUTCOME_RECORDED", "clinical_disposition": "NONE",
             "assigned_owner_ref": trigger["owner_ref"]},
            causation_id=next(e["event_id"] for e in events
                              if e["event_type"] == "REASSESSMENT_ACKNOWLEDGED"))

    def record_escalation(self, workflow_id: str, reassessment_ref: str,
                          event_id: str, actor_ref: str, occurred_at: str,
                          escalation_reason: str, recipient_ref: str) -> None:
        events = self._events(workflow_id, reassessment_ref)
        if not events or events[0]["event_type"] != "REASSESSMENT_TRIGGERED":
            raise RegistryError("reassessment trigger does not exist")
        trigger = self._payload(events[0])
        if any(e["event_type"] == "REASSESSMENT_OUTCOME_RECORDED" for e in events):
            raise RegistryError("cannot escalate a closed review cycle")
        now = _dt(occurred_at, "occurred_at")
        due = _dt(trigger["due_at"], "due_at")
        if now < due:
            raise RegistryError("deadline-based escalation cannot precede due_at")
        if now < _dt(events[0]["occurred_at"], "trigger.occurred_at"):
            raise RegistryError("escalation cannot precede trigger creation")
        if not escalation_reason.strip() or not recipient_ref.strip():
            raise RegistryError("escalation reason and recipient are required")
        if any(e["event_type"] == "REASSESSMENT_ESCALATED" for e in events):
            raise RegistryError("escalation already recorded for this review cycle")
        self.registry.record_workflow_event(
            workflow_id, event_id, "REASSESSMENT_ESCALATED", actor_ref, occurred_at,
            {"reassessment_ref": reassessment_ref, "recipient_ref": recipient_ref,
             "reason": escalation_reason, "deadline": trigger["due_at"],
             "status": "ESCALATED", "clinical_disposition": "NONE"},
            causation_id=events[0]["event_id"])

    def status(self, workflow_id: str, reassessment_ref: str,
               evaluated_at: str) -> dict[str, Any]:
        now = _dt(evaluated_at, "evaluated_at")
        events = self._events(workflow_id, reassessment_ref)
        if not events:
            raise RegistryError("reassessment trigger does not exist")
        trigger = self._payload(events[0])
        outcome = next((self._payload(e) for e in events
                        if e["event_type"] == "REASSESSMENT_OUTCOME_RECORDED"), None)
        escalated = any(e["event_type"] == "REASSESSMENT_ESCALATED" for e in events)
        acknowledged = any(e["event_type"] == "REASSESSMENT_ACKNOWLEDGED" for e in events)
        overdue = now >= _dt(trigger["due_at"], "due_at") and outcome is None
        if outcome:
            state = "OUTCOME_RECORDED"
        elif escalated:
            state = "ESCALATED"
        elif overdue:
            state = "OVERDUE"
        elif acknowledged:
            state = "ACKNOWLEDGED"
        else:
            state = "OPEN"
        return {"reassessment_ref": reassessment_ref, "state": state,
                "owner_ref": trigger["owner_ref"], "due_at": trigger["due_at"],
                "acknowledged": acknowledged, "overdue": overdue,
                "escalated": escalated, "outcome": outcome,
                "event_count": len(events),
                "workflow_state_changed": False,
                "clinical_disposition": "NONE"}

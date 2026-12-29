"""Reusable append-only review assignment and accountability adapter."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Mapping
from workflow_registry import RegistryError, WorkflowRegistry

REVIEW_OUTCOMES = {"ACCEPT", "REJECT", "QUALIFIED", "INCONCLUSIVE", "UNABLE_TO_REVIEW"}

def _dt(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise RegistryError(f"{field} is required")
    try: parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc: raise RegistryError(f"{field} must be ISO-8601") from exc
    if parsed.tzinfo is None: raise RegistryError(f"{field} must include a timezone")
    return parsed

class ReviewAccountability:
    """Models review obligations; does not authenticate actors or execute work."""
    def __init__(self, registry: WorkflowRegistry): self.registry = registry

    def _events(self, workflow_id: str, review_ref: str) -> list[dict]:
        import json
        self.registry.get_instance(workflow_id)
        return [e for e in self.registry.list_events(workflow_id)
                if json.loads(e["payload_json"]).get("review_ref") == review_ref]

    @staticmethod
    def _payload(event: dict) -> dict:
        import json
        return json.loads(event["payload_json"])

    def _append(self, workflow_id, event_id, event_type, actor_ref, occurred_at, payload, causation_id=None):
        self.registry.record_workflow_event(workflow_id, event_id, event_type, actor_ref,
            occurred_at, dict(payload), causation_id=causation_id)

    def open_review(self, workflow_id: str, review_ref: str, event_id: str, actor_ref: str,
                    occurred_at: str, subject_ref: str, primary_reviewers: tuple[str, ...],
                    backup_reviewers: tuple[str, ...], required_review_count: int, due_at: str,
                    independent_verifier_ref: str, role_separation: tuple[tuple[str, str], ...] = (),
                    source_refs: tuple[str, ...] = ()) -> None:
        _dt(occurred_at, "occurred_at")
        if _dt(due_at, "due_at") <= _dt(occurred_at, "occurred_at"): raise RegistryError("due_at must follow review creation")
        if not review_ref.strip() or not subject_ref.strip() or not independent_verifier_ref.strip(): raise RegistryError("review_ref, subject_ref, and independent verifier are required")
        if not primary_reviewers or any(not x.strip() for x in primary_reviewers): raise RegistryError("at least one primary reviewer is required")
        if len(set(primary_reviewers)) != len(primary_reviewers) or len(set(backup_reviewers)) != len(backup_reviewers): raise RegistryError("reviewer references must be unique")
        if set(primary_reviewers) & set(backup_reviewers): raise RegistryError("primary and backup reviewer sets must be disjoint")
        if independent_verifier_ref in set(primary_reviewers) | set(backup_reviewers): raise RegistryError("independent verifier must be distinct from reviewers and backups")
        if not isinstance(required_review_count, int) or isinstance(required_review_count, bool) or not 1 <= required_review_count <= len(primary_reviewers): raise RegistryError("required_review_count must be between one and primary reviewer count")
        for pair in role_separation:
            if len(pair) != 2 or pair[0] == pair[1]: raise RegistryError("role separation pairs must name two distinct role labels")
        if self._events(workflow_id, review_ref): raise RegistryError("review_ref already exists")
        self._append(workflow_id,event_id,"REVIEW_OPENED",actor_ref,occurred_at,
            {"review_ref":review_ref,"subject_ref":subject_ref,"primary_reviewers":list(primary_reviewers),
             "backup_reviewers":list(backup_reviewers),"required_review_count":required_review_count,
             "due_at":due_at,"independent_verifier_ref":independent_verifier_ref,
             "role_separation":[list(x) for x in role_separation],"source_refs":list(source_refs)})

    def _active_reviewers(self, events):
        opened=self._payload(events[0])
        active=set(opened["primary_reviewers"])
        for event in events:
            if event["event_type"]=="REVIEW_REASSIGNED":
                p=self._payload(event)
                active.discard(p["from_reviewer"])
                active.add(p["to_reviewer"])
        return active

    def acknowledge(self, workflow_id, review_ref, event_id, actor_ref, occurred_at):
        events=self._events(workflow_id,review_ref)
        if not events or events[0]["event_type"]!="REVIEW_OPENED": raise RegistryError("review does not exist")
        opened=self._payload(events[0])
        if actor_ref not in self._active_reviewers(events): raise RegistryError("actor is not active; backups require reassignment")
        if _dt(occurred_at,"occurred_at") < _dt(events[0]["occurred_at"],"opened_at"): raise RegistryError("acknowledgment cannot precede review opening")
        if any(e["event_type"]=="REVIEW_ACKNOWLEDGED" and self._payload(e)["reviewer_ref"]==actor_ref for e in events): raise RegistryError("reviewer has already acknowledged")
        self._append(workflow_id,event_id,"REVIEW_ACKNOWLEDGED",actor_ref,occurred_at,
                     {"review_ref":review_ref,"reviewer_ref":actor_ref},events[0]["event_id"])

    def mark_unavailable(self, workflow_id, review_ref, event_id, actor_ref, occurred_at, reason_ref):
        events=self._events(workflow_id,review_ref)
        if not events: raise RegistryError("review does not exist")
        opened=self._payload(events[0])
        if actor_ref not in opened["primary_reviewers"] and actor_ref not in opened["backup_reviewers"]: raise RegistryError("actor is not assigned")
        if not reason_ref.strip(): raise RegistryError("reason_ref is required")
        if any(e["event_type"]=="REVIEW_UNAVAILABLE" and self._payload(e)["reviewer_ref"]==actor_ref for e in events): raise RegistryError("unavailability already recorded")
        self._append(workflow_id,event_id,"REVIEW_UNAVAILABLE",actor_ref,occurred_at,
                     {"review_ref":review_ref,"reviewer_ref":actor_ref,"reason_ref":reason_ref},events[0]["event_id"])

    def reassign(self, workflow_id, review_ref, event_id, actor_ref, occurred_at, from_reviewer, to_reviewer, reason_ref):
        events=self._events(workflow_id,review_ref)
        if not events: raise RegistryError("review does not exist")
        opened=self._payload(events[0])
        if to_reviewer not in opened["backup_reviewers"]: raise RegistryError("replacement must be a declared backup reviewer")
        if from_reviewer not in self._active_reviewers(events): raise RegistryError("from_reviewer is not active")
        if from_reviewer==to_reviewer or not reason_ref.strip(): raise RegistryError("reassignment requires distinct reviewers and a reason")
        if any(e["event_type"]=="REVIEW_REASSIGNED" and self._payload(e)["to_reviewer"]==to_reviewer for e in events): raise RegistryError("backup reviewer already assigned")
        self._append(workflow_id,event_id,"REVIEW_REASSIGNED",actor_ref,occurred_at,
                     {"review_ref":review_ref,"from_reviewer":from_reviewer,"to_reviewer":to_reviewer,"reason_ref":reason_ref},events[0]["event_id"])

    @staticmethod
    def current_deadline(events):
        due=_dt(ReviewAccountability._payload(events[0])["due_at"],"due_at")
        for e in events:
            if e["event_type"]=="REVIEW_DEADLINE_EXTENDED": due=_dt(ReviewAccountability._payload(e)["new_due_at"],"new_due_at")
        return due

    def extend_deadline(self, workflow_id, review_ref, event_id, actor_ref, occurred_at, new_due_at, reason_ref, approver_ref):
        events=self._events(workflow_id,review_ref)
        if not events: raise RegistryError("review does not exist")
        old=self.current_deadline(events); new=_dt(new_due_at,"new_due_at"); now=_dt(occurred_at,"occurred_at")
        if new<=old or new<=now: raise RegistryError("extension must move deadline forward and remain in future")
        if not reason_ref.strip() or not approver_ref.strip() or approver_ref==actor_ref: raise RegistryError("extension requires reason and distinct approver")
        self._append(workflow_id,event_id,"REVIEW_DEADLINE_EXTENDED",actor_ref,occurred_at,
            {"review_ref":review_ref,"previous_due_at":old.isoformat(),"new_due_at":new_due_at,
             "reason_ref":reason_ref,"approver_ref":approver_ref,"approval_recorded":True},events[0]["event_id"])

    def record_review(self, workflow_id, review_ref, event_id, actor_ref, occurred_at, outcome, evidence_refs, role_labels):
        events=self._events(workflow_id,review_ref)
        if not events: raise RegistryError("review does not exist")
        opened=self._payload(events[0])\n        if actor_ref not in self._active_reviewers(events): raise RegistryError("actor is not active reviewer")
        if outcome not in REVIEW_OUTCOMES: raise RegistryError("unsupported review outcome")
        if not evidence_refs: raise RegistryError("review outcome requires evidence or artifact reference")
        if any(e["event_type"]=="REVIEW_RECORDED" and self._payload(e)["reviewer_ref"]==actor_ref for e in events): raise RegistryError("review already recorded")
        labels=set(role_labels)
        for a,b in opened["role_separation"]:
            if a in labels and b in labels: raise RegistryError("declared role separation violated")
        ack=next((e for e in events if e["event_type"]=="REVIEW_ACKNOWLEDGED" and self._payload(e)["reviewer_ref"]==actor_ref),None)
        if not ack: raise RegistryError("reviewer must acknowledge first")
        self._append(workflow_id,event_id,"REVIEW_RECORDED",actor_ref,occurred_at,
            {"review_ref":review_ref,"reviewer_ref":actor_ref,"outcome":outcome,
             "evidence_refs":list(evidence_refs),"declared_role_labels":list(role_labels)},ack["event_id"])

    def open_dispute(self, workflow_id, review_ref, dispute_ref, event_id, actor_ref, occurred_at, reason_ref, affected_reviewers):
        events=self._events(workflow_id,review_ref)
        if not events or not reason_ref.strip() or not affected_reviewers: raise RegistryError("review, reason, and affected reviewers required")
        if any(e["event_type"]=="REVIEW_DISPUTE_OPENED" and self._payload(e)["dispute_ref"]==dispute_ref for e in events): raise RegistryError("duplicate dispute reference")
        self._append(workflow_id,event_id,"REVIEW_DISPUTE_OPENED",actor_ref,occurred_at,
            {"review_ref":review_ref,"dispute_ref":dispute_ref,"reason_ref":reason_ref,"affected_reviewers":list(affected_reviewers)},events[0]["event_id"])

    def resolve_dispute(self, workflow_id, review_ref, dispute_ref, event_id, actor_ref, occurred_at, resolution_ref):
        events=self._events(workflow_id,review_ref)
        opened=next((e for e in events if e["event_type"]=="REVIEW_DISPUTE_OPENED" and self._payload(e)["dispute_ref"]==dispute_ref),None)
        if not opened: raise RegistryError("dispute does not exist")
        if any(e["event_type"]=="REVIEW_DISPUTE_RESOLVED" and self._payload(e)["dispute_ref"]==dispute_ref for e in events): raise RegistryError("dispute already resolved")
        if actor_ref in self._payload(opened)["affected_reviewers"]: raise RegistryError("resolver must be independent of affected reviewers")
        if not resolution_ref.strip(): raise RegistryError("resolution_ref is required")
        self._append(workflow_id,event_id,"REVIEW_DISPUTE_RESOLVED",actor_ref,occurred_at,
            {"review_ref":review_ref,"dispute_ref":dispute_ref,"resolution_ref":resolution_ref},opened["event_id"])

    def verify_independently(self, workflow_id, review_ref, event_id, actor_ref, occurred_at, outcome, evidence_refs):
        events=self._events(workflow_id,review_ref)
        if not events: raise RegistryError("review does not exist")
        opened=self._payload(events[0])
        if actor_ref!=opened["independent_verifier_ref"]: raise RegistryError("not designated independent verifier")
        reviews=[e for e in events if e["event_type"]=="REVIEW_RECORDED"]
        if len(reviews)<opened["required_review_count"]: raise RegistryError("required reviews not recorded")
        unresolved=[e for e in events if e["event_type"]=="REVIEW_DISPUTE_OPENED" and not any(r["event_type"]=="REVIEW_DISPUTE_RESOLVED" and self._payload(r)["dispute_ref"]==self._payload(e)["dispute_ref"] for r in events)]
        if unresolved: raise RegistryError("unresolved dispute blocks verification")
        if not evidence_refs: raise RegistryError("verification evidence required")
        if outcome not in {"VERIFIED","NOT_VERIFIED","INCONCLUSIVE"}: raise RegistryError("unsupported verification outcome")
        if any(e["event_type"]=="REVIEW_INDEPENDENTLY_VERIFIED" for e in events): raise RegistryError("verification already recorded")
        if actor_ref in {self._payload(e)["reviewer_ref"] for e in reviews}: raise RegistryError("verifier cannot be reviewer")
        self._append(workflow_id,event_id,"REVIEW_INDEPENDENTLY_VERIFIED",actor_ref,occurred_at,
            {"review_ref":review_ref,"outcome":outcome,"evidence_refs":list(evidence_refs)},reviews[-1]["event_id"])

    def status(self, workflow_id, review_ref, evaluated_at):
        now=_dt(evaluated_at,"evaluated_at"); events=self._events(workflow_id,review_ref)
        if not events: raise RegistryError("review does not exist")
        opened=self._payload(events[0]); reviews=[e for e in events if e["event_type"]=="REVIEW_RECORDED"]
        verified=next((self._payload(e) for e in events if e["event_type"]=="REVIEW_INDEPENDENTLY_VERIFIED"),None)
        disputes=sum(1 for e in events if e["event_type"]=="REVIEW_DISPUTE_OPENED" and not any(r["event_type"]=="REVIEW_DISPUTE_RESOLVED" and self._payload(r)["dispute_ref"]==self._payload(e)["dispute_ref"] for r in events))
        due=self.current_deadline(events)
        if verified: state="INDEPENDENTLY_VERIFIED" if verified["outcome"]=="VERIFIED" else verified["outcome"]
        elif disputes: state="DISPUTED"
        elif len(reviews)>=opened["required_review_count"]: state="AWAITING_INDEPENDENT_VERIFICATION"
        elif now>=due: state="OVERDUE"
        else: state="IN_REVIEW"
        return {"review_ref":review_ref,"state":state,"required_review_count":opened["required_review_count"],
                "recorded_review_count":len(reviews),"current_due_at":due.isoformat(),
                "open_dispute_count":disputes,"independent_verification":verified,
                "event_count":len(events),"workflow_state_changed":False}

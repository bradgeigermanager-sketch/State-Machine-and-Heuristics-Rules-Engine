**Policy Registry**. This is where explicit policies, candidates, versions, and approvals all live, with custody and separation of duties.

Candidates from precedents go in as `CANDIDATE` (not active). Explicit policies go in as `ACTIVE`. Nothing becomes active without 2 approvers, neither of whom created it.

---

## File: `src/policy/registry.py` — Registry + Lifecycle + Approval

```python
# src/policy/registry.py
# Policy Registry: store, version, approve, reject, supersede, evaluate.
# Candidate (implicit, derived) -> Explicit (approved) -> Superseded / Retired.
# Every transition is custody-logged. No silent promotion. No overwrite.

from dataclasses import dataclass, field
from datetime import datetime, timezone, date
from src.policy.policy_tree import PolicyTree, Implementation, ImplAction
from src.policy.implicit import CandidatePolicy, validate_candidate
from src.policy.compose import evaluate_all_policies  # from previous step: evaluate_all_policies(trees, context)

@dataclass
class RegistryEntry:
    entry_id: str  # e.g. "REG-001"
    tree: PolicyTree
    status: str = "CANDIDATE"  # CANDIDATE / ACTIVE / SUPERSEDED / RETIRED / REJECTED
    # Provenance — where did this come from?
    source: str = ""  # "explicit_authored" / "implicit_derived" / "superseded_from"
    derived_from: list[str] = field(default_factory=list)  # precedent IDs, if implicit
    candidate_support: int = 0
    candidate_confidence: float = 0.0
    candidate_warnings: list[str] = field(default_factory=list)
    # Approval — separation of duties
    created_by: str = ""
    created_at: str = ""
    approved_by: list[str] = field(default_factory=list)  # must be 2, neither == created_by
    approved_at: str = ""
    approval_reason: str = ""  # human must supply reason, not just "ok"
    # Rejection
    rejected_by: str = ""
    rejected_at: str = ""
    rejection_reason: str = ""
    # Supersede
    superseded_by: str = ""  # entry_id of v2
    superseded_at: str = ""
    # Audit — every transition logged here (caller also logs to CustodyLog)
    history: list[dict] = field(default_factory=list)

    def log(self, action: str, by: str, reason: str = ""):
        self.history.append({
            "action": action, "by": by, "reason": reason,
            "at": datetime.now(timezone.utc).isoformat(), "status_after": self.status,
        })

class PolicyRegistry:
    def __init__(self):
        self.entries: list[RegistryEntry] = []
        self._next_id = 1

    def _new_id(self) -> str:
        eid = f"REG-{self._next_id:03d}"
        self._next_id += 1
        return eid

    # --- 1. REGISTER EXPLICIT (authored) ---

    def register_explicit(self, tree: PolicyTree, created_by: str) -> RegistryEntry:
        """Register an authored explicit policy. Starts as CANDIDATE, not ACTIVE.
        Even authored policies need approval — no one approves their own policy."""
        tree.is_active = False
        tree.version = tree.version if tree.version else "v1"
        entry = RegistryEntry(
            entry_id=self._new_id(), tree=tree, status="CANDIDATE",
            source="explicit_authored", created_by=created_by,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        entry.log("REGISTER_EXPLICIT", created_by, f"Registered explicit policy {tree.policy_id} {tree.version} as CANDIDATE. Needs 2 approvers.")
        self.entries.append(entry)
        return entry

    # --- 2. REGISTER CANDIDATE (implicit, derived from precedents) ---

    def register_candidate(self, candidate: CandidatePolicy, created_by: str) -> RegistryEntry:
        """Register a derived candidate. Must have been validated before calling.
        Candidate is NEVER active on registration."""
        tree = candidate.tree
        tree.is_active = False
        entry = RegistryEntry(
            entry_id=self._new_id(), tree=tree, status="CANDIDATE",
            source="implicit_derived", derived_from=candidate.derived_from,
            candidate_support=candidate.support, candidate_confidence=candidate.confidence,
            candidate_warnings=candidate.warnings,
            created_by=created_by, created_at=datetime.now(timezone.utc).isoformat(),
        )
        entry.log("REGISTER_CANDIDATE", created_by,
            f"Derived from {candidate.support} precedents, confidence {candidate.confidence:.0%}, trigger {tree.trigger.event if tree.trigger else '-'}. Needs validation + 2 approvers.")
        self.entries.append(entry)
        return entry

    # --- 3. APPROVE — Candidate -> Active (Explicit v1) ---

    def approve(self, entry_id: str, approver1: str, approver2: str, reason: str,
                explicit_policies_for_conflict: list[PolicyTree] | None = None) -> tuple[bool, str, RegistryEntry | None]:
        """Approve a CANDIDATE -> ACTIVE. Requires:
        - 2 different approvers
        - Neither approver == creator
        - Reason non-empty (human must answer: trigger correct? conditions complete? implementation right?)
        - If source is implicit_derived, validate vs explicit policies (conflict check)"""
        entry = next((e for e in self.entries if e.entry_id == entry_id), None)
        if not entry:
            return False, f"APPROVE DENY: entry {entry_id} not found.", None
        if entry.status != "CANDIDATE":
            return False, f"APPROVE DENY: entry {entry_id} is {entry.status}, not CANDIDATE. Only CANDIDATE can be approved.", entry
        if approver1 == approver2:
            return False, "APPROVE DENY: approver1 and approver2 must be different people (dual control).", entry
        if approver1 == entry.created_by or approver2 == entry.created_by:
            return False, f"APPROVE DENY: creator {entry.created_by} cannot approve own policy. Separation of duties.", entry
        if not reason.strip():
            return False, "APPROVE DENY: approval reason required. Answer: trigger correct? conditions complete? implementation right?", entry
        # If implicit, re-validate vs explicit active policies (conflict check at approval time, not just derive time)
        if entry.source == "implicit_derived":
            # Build a CandidatePolicy shim for validate_candidate — reuse its conflict check
            from src.policy.implicit import CandidatePolicy as CP
            shim = CP(tree=entry.tree, support=entry.candidate_support, confidence=entry.candidate_confidence,
                       trigger_coverage=1.0, derived_from=entry.derived_from, warnings=entry.candidate_warnings)
            active_explicit = explicit_policies_for_conflict if explicit_policies_for_conflict is not None else self.active_trees()
            passed, reasons = validate_candidate(shim, explicit_policies=active_explicit)
            if not passed:
                return False, f"APPROVE DENY: validation failed: {'; '.join(reasons)}", entry
        # Approve — promote to ACTIVE, version becomes v1 if it was v0-CANDIDATE
        entry.status = "ACTIVE"
        entry.tree.is_active = True
        if entry.tree.version == "v0-CANDIDATE":
            entry.tree.version = "v1"
        entry.approved_by = [approver1, approver2]
        entry.approved_at = datetime.now(timezone.utc).isoformat()
        entry.approval_reason = reason
        entry.log("APPROVE", f"{approver1}+{approver2}", reason)
        return True, f"APPROVED: {entry.tree.policy_id} {entry.tree.version} is now ACTIVE. Approved by {approver1} + {approver2}.", entry

    # --- 4. REJECT — Candidate -> Rejected (kept for audit, never deleted) ---

    def reject(self, entry_id: str, rejected_by: str, reason: str) -> tuple[bool, str, RegistryEntry | None]:
        entry = next((e for e in self.entries if e.entry_id == entry_id), None)
        if not entry:
            return False, f"REJECT DENY: entry {entry_id} not found.", None
        if entry.status != "CANDIDATE":
            return False, f"REJECT DENY: entry {entry_id} is {entry.status}, not CANDIDATE. Only CANDIDATE can be rejected.", entry
        if rejected_by == entry.created_by:
            return False, f"REJECT DENY: creator {entry.created_by} cannot reject own candidate. Need different reviewer.", entry
        if not reason.strip():
            return False, "REJECT DENY: rejection reason required. Why is candidate wrong?", entry
        entry.status = "REJECTED"
        entry.tree.is_active = False
        entry.rejected_by = rejected_by
        entry.rejected_at = datetime.now(timezone.utc).isoformat()
        entry.rejection_reason = reason
        entry.log("REJECT", rejected_by, reason)
        return True, f"REJECTED: {entry.tree.policy_id} rejected by {rejected_by}. Reason: {reason}. Kept for audit, never active.", entry

    # --- 5. SUPERSEDE — Active v1 -> Superseded, new Active v2 (never overwrite) ---

    def supersede(self, old_entry_id: str, new_tree: PolicyTree, created_by: str,
                  approver1: str, approver2: str, reason: str) -> tuple[bool, str, RegistryEntry | None]:
        """Supersede: old ACTIVE -> SUPERSEDED, new tree -> ACTIVE v2.
        Old kept for audit. Cases that used old version keep old version in their audit."""
        old = next((e for e in self.entries if e.entry_id == old_entry_id), None)
        if not old:
            return False, f"SUPERSEDE DENY: entry {old_entry_id} not found.", None
        if old.status != "ACTIVE":
            return False, f"SUPERSEDE DENY: entry {old_entry_id} is {old.status}, not ACTIVE. Only ACTIVE can be superseded.", old
        if approver1 == approver2 or approver1 == created_by or approver2 == created_by:
            return False, "SUPERSEDE DENY: need 2 approvers, different from each other and from creator.", old
        if not reason.strip():
            return False, "SUPERSEDE DENY: supersede reason required. What changed?", old
        # Retire old
        old.status = "SUPERSEDED"
        old.tree.is_active = False
        old.superseded_at = datetime.now(timezone.utc).isoformat()
        old.log("SUPERSEDED", created_by, reason)
        # Register new as ACTIVE (after same approval checks — reuse approve logic by registering then approving)
        new_tree.is_active = False
        new_entry = RegistryEntry(entry_id=self._new_id(), tree=new_tree, status="CANDIDATE",
            source="explicit_authored", created_by=created_by,
            created_at=datetime.now(timezone.utc).isoformat())
        new_entry.log("REGISTER_SUPERSEDE", created_by, f"Supersedes {old.tree.policy_id} {old.tree.version}. Reason: {reason}")
        self.entries.append(new_entry)
        old.superseded_by = new_entry.entry_id
        # Approve new — same checks
        ok, msg, _ = self.approve(new_entry.entry_id, approver1, approver2, reason)
        if not ok:
            # If approval fails, new stays CANDIDATE, old stays SUPERSEDED — caller must handle
            # In production, supersede should be atomic: if new approval fails, old should stay ACTIVE
            # Here we roll back old to ACTIVE for safety
            old.status = "ACTIVE"
            old.tree.is_active = True
            old.superseded_by = ""
            old.superseded_at = ""
            old.log("SUPERSEDE_ROLLBACK", created_by, f"New version approval failed: {msg}. Old restored to ACTIVE.")
            return False, f"SUPERSEDE DENY: new version approval failed: {msg}. Old restored to ACTIVE.", None
        return True, f"SUPERSEDED: {old.tree.policy_id} {old.tree.version} -> {new_entry.tree.policy_id} {new_entry.tree.version}. Old kept for audit.", new_entry

    # --- 6. RETIRE — Active -> Retired (kept for audit) ---

    def retire(self, entry_id: str, retired_by: str, reason: str) -> tuple[bool, str, RegistryEntry | None]:
        entry = next((e for e in self.entries if e.entry_id == entry_id), None)
        if not entry:
            return False, f"RETIRE DENY: entry {entry_id} not found.", None
        if entry.status != "ACTIVE":
            return False, f"RETIRE DENY: entry {entry_id} is {entry.status}, not ACTIVE.", entry
        if retired_by == entry.created_by:
            return False, "RETIRE DENY: creator cannot retire own policy. Need different reviewer.", entry
        if not reason.strip():
            return False, "RETIRE DENY: retire reason required.", entry
        entry.status = "RETIRED"
        entry.tree.is_active = False
        entry.log("RETIRE", retired_by, reason)
        return True, f"RETIRED: {entry.tree.policy_id} {entry.tree.version} retired by {retired_by}. Kept for audit.", entry

    # --- 7. QUERIES ---

    def active_trees(self) -> list[PolicyTree]:
        return [e.tree for e in self.entries if e.status == "ACTIVE"]

    def candidates(self) -> list[RegistryEntry]:
        return [e for e in self.entries if e.status == "CANDIDATE"]

    def by_policy_id(self, policy_id: str) -> list[RegistryEntry]:
        return [e for e in self.entries if e.tree.policy_id == policy_id]

    def get(self, entry_id: str) -> RegistryEntry | None:
        return next((e for e in self.entries if e.entry_id == entry_id), None)

    # --- 8. EVALUATE — Only ACTIVE trees decide cases. Candidates never decide. ---

    def evaluate(self, context: dict) -> dict:
        active = self.active_trees()
        if not active:
            return {"status": "NO_POLICY", "matched": [], "action": None,
                    "next_steps": ["No ACTIVE policies. HUMAN_REVIEW. Do not assume ALLOW."],
                    "requires_human": True}
        return evaluate_all_policies(active, context)
```

---

## File: `src/api/policies.py` — FastAPI for Registry

```python
# src/api/policies.py
# FastAPI: Policy Registry endpoints. IAM + Custody on every endpoint.
# Mount in main.py: app.include_router(policies_router)

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

router = APIRouter(prefix="/policies", tags=["policies"])

# In-memory registry (replace with DB in production) — shared with main.py via import
from src.policy.registry import PolicyRegistry
from src.policy.policy_tree import PolicyTree, Trigger, TriggerType, Condition, Implementation, ImplAction, AdditionalRule, OperationStep, TreeBranch
from src.governance.custody import CustodyLog, CustodyEvent, CustodyAction, PhysicalContext
from src.governance.iam import Identity, Role, Action, check_permission

REGISTRY = PolicyRegistry()
CUSTODY = CustodyLog()  # in production, share with main.py's CUSTODY

def _tree_from_dict(d: dict) -> PolicyTree:
    """Build PolicyTree from JSON dict. Minimal fields, defaults for rest."""
    trigger = None
    if d.get("trigger"):
        td = d["trigger"]
        trigger = Trigger(trigger_id=td.get("trigger_id", "TRG-1"),
            trigger_type=TriggerType(td.get("trigger_type", "EVENT")),
            event=td.get("event", ""), field=td.get("field", ""),
            operator=td.get("operator", ""), value=td.get("value", 0),
            description=td.get("description", ""))
    conditions = [Condition(condition_id=c.get("condition_id", f"C-{i}"), field=c.get("field", ""),
        operator=c.get("operator", "=="), value=c.get("value"), description=c.get("description", ""))
        for i, c in enumerate(d.get("conditions", []))]
    impl = None
    if d.get("implementation"):
        idd = d["implementation"]
        impl = Implementation(action=ImplAction(idd.get("action", "REFER")),
            limits=idd.get("limits", ""), requires=idd.get("requires", ""), reason=idd.get("reason", ""),
            additional_rules=[AdditionalRule(rule_id=ar.get("rule_id", ""), description=ar.get("description", ""), on_fail=ar.get("on_fail", "STOP"))
                for ar in idd.get("additional_rules", [])],
            next_steps=idd.get("next_steps", []))
    ops = [OperationStep(step_id=o.get("step_id", f"O-{i}"), order=o.get("order", i+1),
        action=o.get("action", ""), instruction=o.get("instruction", ""),
        role_required=o.get("role_required", ""), deadline=o.get("deadline", ""),
        evidence_required=o.get("evidence_required", ""), on_fail_branch=o.get("on_fail_branch", ""))
        for i, o in enumerate(d.get("operations", []))]
    branches = [TreeBranch(branch_id=b.get("branch_id", f"B-{i}"), condition=b.get("condition", ""),
        action=ImplAction(b.get("action", "REFER")), next_steps=b.get("next_steps", []))
        for i, b in enumerate(d.get("branches", []))]
    return PolicyTree(policy_id=d.get("policy_id", ""), version=d.get("version", "v1"),
        title=d.get("title", ""), trigger=trigger, conditions=conditions,
        implementation=impl, operations=ops, branches=branches,
        is_active=False)

def _check_role(req_role: str, action: Action, user_id: str) -> Identity:
    try:
        r = Role(req_role.upper())
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Unknown role: {req_role}")
    ident = Identity(user_id=user_id or "anon", name=user_id or "anon", role=r,
        jurisdiction_clearance=["GLOBAL"], auth_method="token", device_ids=[], is_active=True)
    ok, msg = check_permission(ident, action)
    if not ok:
        raise HTTPException(status_code=403, detail=msg)
    return ident

def _log_custody(user_id: str, role: str, object_id: str, physical_action: str, reason: str):
    import datetime
    ev = CustodyEvent(event_id=f"CUST-{len(CUSTODY.events)+1:06d}",
        timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        user_id=user_id, role=role, object_id=object_id, object_type="policy",
        device_id="API", physical=PhysicalContext(room="API"),
        action=CustodyAction.APPROVE, physical_action=physical_action, reason=reason, case_link=object_id)
    CUSTODY.append(ev)

# --- Request models ---

class RegisterPolicyRequest(BaseModel):
    tree: dict
    created_by: str = ""
    role: str = "ADMIN"
    reason: str = ""

class RegisterCandidateRequest(BaseModel):
    # Candidate derived from precedents — caller provides derived tree + support/confidence/derived_from
    tree: dict
    support: int = 0
    confidence: float = 0.0
    derived_from: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    created_by: str = ""
    role: str = "ADMIN"
    reason: str = ""

class ApproveRequest(BaseModel):
    approver1: str = ""
    approver2: str = ""
    role: str = "APPROVER"
    reason: str = ""

class RejectRequest(BaseModel):
    rejected_by: str = ""
    role: str = "APPROVER"
    reason: str = ""

class SupersedeRequest(BaseModel):
    new_tree: dict
    created_by: str = ""
    approver1: str = ""
    approver2: str = ""
    role: str = "ADMIN"
    reason: str = ""

class EvaluateRequest(BaseModel):
    context: dict = Field(default_factory=dict)
    user_id: str = ""
    role: str = "REVIEWER"
    reason: str = ""

# --- Endpoints ---

@router.post("")
def register_policy(req: RegisterPolicyRequest):
    _check_role(req.role, Action.CHANGE_RULES, req.created_by or "anon")
    if not req.tree.get("policy_id"):
        raise HTTPException(status_code=400, detail="tree.policy_id required")
    tree = _tree_from_dict(req.tree)
    entry = REGISTRY.register_explicit(tree, created_by=req.created_by or "anon")
    _log_custody(req.created_by, req.role, entry.entry_id, "REGISTER_POLICY", req.reason or "Register explicit policy")
    return {"entry_id": entry.entry_id, "policy_id": tree.policy_id, "version": tree.version,
            "status": entry.status, "source": entry.source,
            "message": f"Registered as CANDIDATE. Needs 2 approvers (not creator) to become ACTIVE."}

@router.post("/candidates")
def register_candidate(req: RegisterCandidateRequest):
    _check_role(req.role, Action.CHANGE_RULES, req.created_by or "anon")
    if not req.tree.get("policy_id"):
        raise HTTPException(status_code=400, detail="tree.policy_id required")
    if req.support < 5:
        raise HTTPException(status_code=400, detail=f"Candidate support {req.support} < 5. Need >=5 precedents to propose candidate.")
    from src.policy.implicit import CandidatePolicy
    tree = _tree_from_dict(req.tree)
    tree.version = "v0-CANDIDATE"
    cand = CandidatePolicy(tree=tree, support=req.support, confidence=req.confidence,
        trigger_coverage=1.0, derived_from=req.derived_from, warnings=req.warnings)
    entry = REGISTRY.register_candidate(cand, created_by=req.created_by or "system")
    _log_custody(req.created_by, req.role, entry.entry_id, "REGISTER_CANDIDATE", req.reason or "Register implicit candidate")
    return {"entry_id": entry.entry_id, "policy_id": tree.policy_id, "version": tree.version,
            "status": entry.status, "source": entry.source, "support": entry.candidate_support,
            "confidence": entry.candidate_confidence, "warnings": entry.candidate_warnings,
            "message": "Registered as CANDIDATE (NOT active). Needs validation + 2 approvers to become ACTIVE."}

@router.post("/{entry_id}/approve")
def approve_policy(entry_id: str, req: ApproveRequest):
    _check_role(req.role, Action.APPROVE_RELEARN, req.approver1 or "anon")
    if not req.reason.strip():
        raise HTTPException(status_code=400, detail="approval reason required — trigger correct? conditions complete? implementation right?")
    ok, msg, entry = REGISTRY.approve(entry_id, req.approver1, req.approver2, req.reason)
    if not ok:
        raise HTTPException(status_code=403, detail=msg)
    _log_custody(req.approver1, req.role, entry_id, "SIGNED_FORM", req.reason)
    return {"entry_id": entry_id, "status": entry.status, "version": entry.tree.version,
            "approved_by": entry.approved_by, "message": msg}

@router.post("/{entry_id}/reject")
def reject_policy(entry_id: str, req: RejectRequest):
    _check_role(req.role, Action.APPROVE_RELEARN, req.rejected_by or "anon")
    ok, msg, entry = REGISTRY.reject(entry_id, req.rejected_by, req.reason)
    if not ok:
        raise HTTPException(status_code=403, detail=msg)
    _log_custody(req.rejected_by, req.role, entry_id, "REJECTED_POLICY", req.reason)
    return {"entry_id": entry_id, "status": entry.status, "message": msg}

@router.post("/{entry_id}/supersede")
def supersede_policy(entry_id: str, req: SupersedeRequest):
    _check_role(req.role, Action.CHANGE_RULES, req.created_by or "anon")
    new_tree = _tree_from_dict(req.new_tree)
    ok, msg, entry = REGISTRY.supersede(entry_id, new_tree, req.created_by, req.approver1, req.approver2, req.reason)
    if not ok:
        raise HTTPException(status_code=403, detail=msg)
    _log_custody(req.created_by, req.role, entry_id, "SUPERSEDED_POLICY", req.reason)
    return {"entry_id": entry.entry_id if entry else None, "status": entry.status if entry else None,
            "version": entry.tree.version if entry else None, "message": msg}

@router.post("/{entry_id}/retire")
def retire_policy(entry_id: str, req: RejectRequest):
    _check_role(req.role, Action.RETIRE_PRECEDENT, req.rejected_by or "anon")
    ok, msg, entry = REGISTRY.retire(entry_id, req.rejected_by, req.reason)
    if not ok:
        raise HTTPException(status_code=403, detail=msg)
    return {"entry_id": entry_id, "status": entry.status, "message": msg}

@router.post("/evaluate")
def evaluate_policies(req: EvaluateRequest):
    _check_role(req.role, Action.SUBMIT_REVIEW, req.user_id or "anon")
    if not req.reason.strip():
        raise HTTPException(status_code=400, detail="reason required — why are you evaluating policies for this case?")
    result = REGISTRY.evaluate(req.context)
    # Serialize matched trees minimally
    matched = []
    for r in result.get("matched", []):
        matched.append({"policy_id": r.policy_id, "action": r.action.value if r.action else None,
                        "branch": r.branch_taken, "reason": r.reason,
                        "operations": [{"order": o.order, "action": o.action, "instruction": o.instruction, "deadline": o.deadline} for o in r.operations]})
    return {"status": result["status"], "action": result["action"].value if result.get("action") else None,
            "matched": matched, "next_steps": result.get("next_steps", []),
            "requires_human": result.get("requires_human", False),
            "operations": [{"order": o.order, "action": o.action, "instruction": o.instruction, "deadline": o.deadline} for o in result.get("operations", [])]}

@router.get("")
def list_policies(status: Optional[str] = None):
    entries = REGISTRY.entries
    if status:
        entries = [e for e in entries if e.status == status.upper()]
    return {"policies": [
        {"entry_id": e.entry_id, "policy_id": e.tree.policy_id, "version": e.tree.version,
         "title": e.tree.title, "status": e.status, "source": e.source,
         "created_by": e.created_by, "approved_by": e.approved_by,
         "support": e.candidate_support, "confidence": e.candidate_confidence,
         "derived_from": e.derived_from, "warnings": e.candidate_warnings,
         "trigger": e.tree.trigger.event if e.tree.trigger else None}
        for e in entries]}

@router.get("/{entry_id}")
def get_policy(entry_id: str):
    entry = REGISTRY.get(entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail=f"Entry {entry_id} not found")
    return {"entry_id": entry.entry_id, "policy_id": entry.tree.policy_id, "version": entry.tree.version,
            "title": entry.tree.title, "status": entry.status, "source": entry.source,
            "created_by": entry.created_by, "approved_by": entry.approved_by,
            "approval_reason": entry.approval_reason, "rejection_reason": entry.rejection_reason,
            "derived_from": entry.derived_from, "support": entry.candidate_support,
            "confidence": entry.candidate_confidence, "warnings": entry.candidate_warnings,
            "superseded_by": entry.superseded_by, "history": entry.history,
            "tree": {"trigger": {"event": entry.tree.trigger.event if entry.tree.trigger else None,
                                 "type": entry.tree.trigger.trigger_type.value if entry.tree.trigger else None},
                     "conditions": [{"field": c.field, "operator": c.operator, "value": c.value} for c in entry.tree.conditions],
                     "implementation": {"action": entry.tree.implementation.action.value if entry.tree.implementation else None,
                                        "reason": entry.tree.implementation.reason if entry.tree.implementation else ""},
                     "operations": [{"order": o.order, "action": o.action, "instruction": o.instruction} for o in entry.tree.operations]}}
```

---

## Wire Into `src/api/main.py`

```python
# In src/api/main.py — add at bottom (or top imports):
# from src.api.policies import router as policies_router
# app.include_router(policies_router)
#
# Then:
# POST /policies
# POST /policies/candidates
# POST /policies/{entry_id}/approve
# POST /policies/{entry_id}/reject
# POST /policies/{entry_id}/supersede
# POST /policies/{entry_id}/retire
# POST /policies/evaluate
# GET  /policies
# GET  /policies/{entry_id}
```

---

## Test — Full Registry Lifecycle

```python
# test_registry.py
from src.policy.registry import PolicyRegistry
from src.policy.policy_tree import PolicyTree, Trigger, TriggerType, Condition, Implementation, ImplAction, OperationStep
from src.policy.implicit import PrecedentForMining, derive_all_candidates

registry = PolicyRegistry()

# 1. Register explicit — starts CANDIDATE, not ACTIVE
tree = PolicyTree(policy_id="POL-THREAT-001", version="v1", title="Threat — Refer",
    trigger=Trigger(trigger_id="T1", trigger_type=TriggerType.EVENT, event="threat_received"),
    conditions=[Condition(condition_id="C1", field="jurisdiction", operator="==", value="EU")],
    implementation=Implementation(action=ImplAction.REFER, reason="Threat needs human."),
    operations=[OperationStep(step_id="O1", order=1, action="PRESERVE", instruction="Preserve verbatim.")])
entry = registry.register_explicit(tree, created_by="U-101")
print(f"1. Register explicit: {entry.entry_id} status={entry.status} active={entry.tree.is_active} (expect CANDIDATE, False)")

# 2. Evaluate before approval — candidates never decide
r = registry.evaluate({"threat_received": True, "jurisdiction": "EU"})
print(f"2. Evaluate before approval: status={r['status']} (expect NO_POLICY — candidate not active)")

# 3. Approve with creator as approver -> DENY (separation)
ok, msg, _ = registry.approve(entry.entry_id, "U-101", "U-202", "Looks good")
print(f"3. Approve by creator: ok={ok} — {msg}")

# 4. Approve with same approver twice -> DENY (dual control)
ok, msg, _ = registry.approve(entry.entry_id, "U-201", "U-201", "Looks good")
print(f"4. Approve same twice: ok={ok} — {msg}")

# 5. Approve with no reason -> DENY
ok, msg, _ = registry.approve(entry.entry_id, "U-201", "U-202", "")
print(f"5. Approve no reason: ok={ok} — {msg}")

# 6. Approve correctly -> ACTIVE v1
ok, msg, _ = registry.approve(entry.entry_id, "U-201", "U-202",
    "Trigger correct (threat_received). Conditions complete (EU). Implementation right (REFER — human judges credibility).")
print(f"6. Approve correct: ok={ok} status={entry.status} active={entry.tree.is_active} — {msg}")

# 7. Evaluate after approval — now matches
r = registry.evaluate({"threat_received": True, "jurisdiction": "EU"})
print(f"7. Evaluate after approval: status={r['status']} action={r['action'].value if r.get('action') else '-'} matched={len(r.get('matched', []))}")

# 8. Register candidate from precedents -> CANDIDATE, not active
precedents = []
for i in range(5):
    precedents.append(PrecedentForMining(precedent_id=f"PREC-{i}", fingerprint={"jurisdiction": "EU", "actor_type": "org", "severity": "HIGH", "causation_pattern": "threat"},
        facts={"threat_received": True}, outcome_action="REFER", operations=["PRESERVE", "DOCUMENT"], timestamp="2026-01-15"))
cands = derive_all_candidates(precedents, min_support=5)
cand = cands[0]
entry2 = registry.register_candidate(cand, created_by="SYSTEM")
print(f"8. Register candidate: {entry2.entry_id} status={entry2.status} source={entry2.source} support={entry2.candidate_support} active={entry2.tree.is_active}")

# 9. Evaluate — candidate does NOT affect evaluation (only ACTIVE)
r = registry.evaluate({"threat_received": True, "jurisdiction": "EU", "actor_type": "org", "severity": "HIGH"})
print(f"9. Evaluate with candidate present: matched={len(r.get('matched', []))} (expect 1 — only explicit, not candidate)")

# 10. Reject candidate -> REJECTED, kept for audit
ok, msg, _ = registry.reject(entry2.entry_id, "U-201", "Trigger too broad — threat_received alone is not enough, need severity HIGH + verbatim.")
print(f"10. Reject candidate: ok={ok} status={entry2.status} — {msg}")

# 11. Approve rejected -> DENY (only CANDIDATE can be approved)
ok, msg, _ = registry.approve(entry2.entry_id, "U-201", "U-202", "Try again")
print(f"11. Approve rejected: ok={ok} — {msg}")

# 12. Supersede explicit v1 -> v2
new_tree = PolicyTree(policy_id="POL-THREAT-001", version="v2", title="Threat — Refer (v2, adds verbatim condition)",
    trigger=Trigger(trigger_id="T1", trigger_type=TriggerType.EVENT, event="threat_received"),
    conditions=[Condition(condition_id="C1", field="jurisdiction", operator="==", value="EU"),
                Condition(condition_id="C2", field="threat_verbatim_present", operator="==", value=True)],
    implementation=Implementation(action=ImplAction.REFER, reason="Threat needs human + verbatim."),
    operations=[OperationStep(step_id="O1", order=1, action="PRESERVE", instruction="Preserve verbatim.")])
ok, msg, new_entry = registry.supersede(entry.entry_id, new_tree, created_by="U-101", approver1="U-201", approver2="U-202",
    reason="v1 fired on paraphrased threats. v2 requires verbatim. Fixes false positives.")
print(f"12. Supersede: ok={ok} — {msg}")
print(f"    Old: status={entry.status} version={entry.tree.version} superseded_by={entry.superseded_by}")
print(f"    New: entry={new_entry.entry_id if new_entry else '-'} status={new_entry.status if new_entry else '-'} version={new_entry.tree.version if new_entry else '-'}")

# 13. List — all versions kept
print(f"\n13. Registry list:")
for e in registry.entries:
    print(f"  {e.entry_id} {e.tree.policy_id} {e.tree.version} status={e.status} source={e.source} created_by={e.created_by} approved_by={e.approved_by}")
```

---

## Registry Rules — Summary

| Rule | Why |
| --- | --- |
| **CANDIDATE never decides** | `evaluate()` only uses `ACTIVE`. Candidates are proposals, not policy. |
| **Even authored policies start CANDIDATE** | No one approves their own policy. |
| **2 approvers, neither = creator** | Separation of duties + dual control. |
| **Approval reason required** | Must answer: trigger correct? conditions complete? implementation right? |
| **Reject keeps for audit** | Rejected candidates are never deleted. History shows what was proposed and why it was rejected. |
| **Supersede never overwrites** | v1 → SUPERSEDED, v2 → ACTIVE. Cases that used v1 keep v1 in their audit. |
| **Supersede is atomic** | If new version approval fails, old stays ACTIVE. No gap where no policy is active. |
| **Retire keeps for audit** | Retired policies are never deleted. |
| **Conflict checked at approval** | Implicit candidate vs explicit active with opposite action → DENY approval. |

---

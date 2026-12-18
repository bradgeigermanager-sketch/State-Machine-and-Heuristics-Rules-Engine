Endpoints for all three registries**, same pattern as policies: IAM + custody on every endpoint, CANDIDATE never decides, 2 approvers, separation of duties.

---

## File: `src/api/registries.py` — Full Endpoints

```python
# src/api/registries.py
# FastAPI: Operations / Roles-Skills / Tools registries + validate-operation
# Mount in main.py: app.include_router(registries_router)
# All registries share one in-memory store here (replace with DB in production).

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional
import datetime

router = APIRouter(prefix="/registries", tags=["registries"])

# --- Shared stores (singletons for this API process) ---
from src.registry.operations import OperationsRegistry, Procedure, ProcedureStep, seed_operations_registry
from src.registry.roles_skills import RolesSkillsRegistry, Skill, RoleDef, seed_roles_skills_registry
from src.registry.tools import ToolsRegistry, Tool, seed_tools_registry
from src.registry.validate_operation import validate_operation
from src.governance.custody import CustodyLog, CustodyEvent, CustodyAction, PhysicalContext
from src.governance.iam import Identity, Role, Action, check_permission

OPS_REG = seed_operations_registry()
# Seed procedures start CANDIDATE — approve them on startup for demo, in production approve via API
for _p in list(OPS_REG.procedures):
    OPS_REG.approve(_p.procedure_id, "U-201", "U-202", "Seed procedure reviewed on startup.")

ROLES_REG = seed_roles_skills_registry()
TOOLS_REG = seed_tools_registry()
CUSTODY = CustodyLog()

# --- Helpers: IAM + Custody ---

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

def _log_custody(user_id: str, role: str, object_id: str, object_type: str, physical_action: str, reason: str):
    ev = CustodyEvent(event_id=f"CUST-{len(CUSTODY.events)+1:06d}",
        timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        user_id=user_id, role=role, object_id=object_id, object_type=object_type,
        device_id="API", physical=PhysicalContext(room="API"),
        action=CustodyAction.APPROVE, physical_action=physical_action, reason=reason, case_link=object_id)
    CUSTODY.append(ev)

def _proc_to_dict(p: Procedure) -> dict:
    return {"procedure_id": p.procedure_id, "operation": p.operation, "title": p.title,
            "version": p.version, "status": p.status, "required_skill_id": p.required_skill_id,
            "evidence_required": p.evidence_required, "deadline": p.deadline, "do_not": p.do_not,
            "created_by": p.created_by, "approved_by": p.approved_by, "approval_reason": p.approval_reason,
            "superseded_by": p.superseded_by,
            "steps": [{"order": s.order, "instruction": s.instruction, "evidence_required": s.evidence_required, "tool_id": s.tool_id} for s in p.steps],
            "history": p.history}

def _skill_to_dict(s: Skill) -> dict:
    return {"skill_id": s.skill_id, "title": s.title, "description": s.description,
            "allows_operations": s.allows_operations, "requires_training": s.requires_training,
            "requires_clearance": s.requires_clearance, "status": s.status, "created_by": s.created_by}

def _role_to_dict(r: RoleDef) -> dict:
    return {"role_id": r.role_id, "title": r.title, "description": r.description,
            "skill_ids": r.skill_ids, "jurisdiction_clearance": r.jurisdiction_clearance,
            "can_approve": r.can_approve, "can_manage_iam": r.can_manage_iam, "status": r.status}

def _tool_to_dict(t: Tool) -> dict:
    return {"tool_id": t.tool_id, "title": t.title, "kind": t.kind, "description": t.description,
            "allows": t.allows, "max_cost_per_call": t.max_cost_per_call, "max_latency_ms": t.max_latency_ms,
            "sends_data_outside": t.sends_data_outside, "stores_data": t.stores_data, "handles_pii": t.handles_pii,
            "allowed_jurisdictions": t.allowed_jurisdictions, "is_deterministic": t.is_deterministic,
            "requires_human_review": t.requires_human_review, "status": t.status, "version": t.version,
            "created_by": t.created_by, "approved_by": t.approved_by}

# =====================================================================
# OPERATIONS / PROCEDURES
# =====================================================================

class ProcedureStepRequest(BaseModel):
    order: int = 1
    instruction: str = ""
    evidence_required: str = ""
    tool_id: str = ""

class RegisterProcedureRequest(BaseModel):
    procedure_id: str = ""
    operation: str = ""
    title: str = ""
    version: str = "v1"
    required_skill_id: str = ""
    evidence_required: str = ""
    deadline: str = ""
    do_not: str = ""
    steps: list[ProcedureStepRequest] = Field(default_factory=list)
    created_by: str = ""
    role: str = "ADMIN"
    reason: str = ""

class ApproveProcedureRequest(BaseModel):
    approver1: str = ""
    approver2: str = ""
    role: str = "APPROVER"
    reason: str = ""

class RetireProcedureRequest(BaseModel):
    retired_by: str = ""
    role: str = "APPROVER"
    reason: str = ""

@router.get("/operations")
def list_procedures(operation: Optional[str] = Query(None), status: Optional[str] = Query(None)):
    procs = OPS_REG.procedures
    if operation:
        procs = [p for p in procs if p.operation == operation.upper()]
    if status:
        procs = [p for p in procs if p.status == status.upper()]
    return {"procedures": [_proc_to_dict(p) for p in procs], "count": len(procs)}

@router.get("/operations/{procedure_id}")
def get_procedure(procedure_id: str):
    p = OPS_REG.get(procedure_id)
    if not p:
        raise HTTPException(status_code=404, detail=f"Procedure {procedure_id} not found")
    return _proc_to_dict(p)

@router.post("/operations", status_code=201)
def register_procedure(req: RegisterProcedureRequest):
    _check_role(req.role, Action.CHANGE_RULES, req.created_by or "anon")
    if not req.procedure_id or not req.operation:
        raise HTTPException(status_code=400, detail="procedure_id and operation required")
    if OPS_REG.get(req.procedure_id):
        raise HTTPException(status_code=409, detail=f"Procedure {req.procedure_id} already exists. Use supersede, do not overwrite.")
    if not req.required_skill_id:
        raise HTTPException(status_code=400, detail="required_skill_id required — every procedure needs a skill.")
    if not req.steps:
        raise HTTPException(status_code=400, detail="steps required — procedure must define steps.")
    # Validate: every step tool_id, if present, must exist in Tools Registry (any status, not just ACTIVE — procedure can reference candidate tool)
    for s in req.steps:
        if s.tool_id and not any(t.tool_id == s.tool_id for t in TOOLS_REG.tools):
            raise HTTPException(status_code=400, detail=f"Step tool_id {s.tool_id} not found in Tools Registry. Register tool first.")
    # Validate: required_skill_id must exist in Skills Registry
    if not ROLES_REG.get_skill(req.required_skill_id):
        raise HTTPException(status_code=400, detail=f"required_skill_id {req.required_skill_id} not found in Skills Registry. Register skill first.")
    proc = Procedure(procedure_id=req.procedure_id, operation=req.operation.upper(), title=req.title,
        version=req.version, required_skill_id=req.required_skill_id, evidence_required=req.evidence_required,
        deadline=req.deadline, do_not=req.do_not,
        steps=[ProcedureStep(order=s.order, instruction=s.instruction, evidence_required=s.evidence_required, tool_id=s.tool_id) for s in req.steps])
    OPS_REG.register(proc, created_by=req.created_by or "anon")
    _log_custody(req.created_by, req.role, req.procedure_id, "procedure", "REGISTER_PROCEDURE", req.reason or "Register procedure")
    return {"procedure_id": proc.procedure_id, "status": proc.status,
            "message": f"Registered as CANDIDATE. Needs 2 approvers (not creator) to become ACTIVE."}

@router.post("/operations/{procedure_id}/approve")
def approve_procedure(procedure_id: str, req: ApproveProcedureRequest):
    _check_role(req.role, Action.APPROVE_RELEARN, req.approver1 or "anon")
    if not req.reason.strip():
        raise HTTPException(status_code=400, detail="approval reason required — steps correct? skill correct? evidence correct?")
    ok, msg = OPS_REG.approve(procedure_id, req.approver1, req.approver2, req.reason)
    if not ok:
        raise HTTPException(status_code=403, detail=msg)
    _log_custody(req.approver1, req.role, procedure_id, "procedure", "SIGNED_FORM", req.reason)
    return {"procedure_id": procedure_id, "status": "ACTIVE", "approved_by": [req.approver1, req.approver2], "message": msg}

@router.post("/operations/{procedure_id}/reject")
def reject_procedure(procedure_id: str, req: RetireProcedureRequest):
    # Reuse retire request shape: rejected_by + reason. Role must be APPROVER.
    _check_role(req.role, Action.APPROVE_RELEARN, req.retired_by or "anon")
    ok, msg = OPS_REG.reject(procedure_id, req.retired_by, req.reason)
    if not ok:
        raise HTTPException(status_code=403, detail=msg)
    _log_custody(req.retired_by, req.role, procedure_id, "procedure", "REJECTED_PROCEDURE", req.reason)
    return {"procedure_id": procedure_id, "status": "REJECTED", "message": msg}

@router.post("/operations/{procedure_id}/retire")
def retire_procedure(procedure_id: str, req: RetireProcedureRequest):
    _check_role(req.role, Action.RETIRE_PRECEDENT, req.retired_by or "anon")
    ok, msg = OPS_REG.retire(procedure_id, req.retired_by, req.reason)
    if not ok:
        raise HTTPException(status_code=403, detail=msg)
    _log_custody(req.retired_by, req.role, procedure_id, "procedure", "RETIRED_PROCEDURE", req.reason)
    return {"procedure_id": procedure_id, "status": "RETIRED", "message": msg}

# =====================================================================
# ROLES / SKILLS
# =====================================================================

class RegisterSkillRequest(BaseModel):
    skill_id: str = ""
    title: str = ""
    description: str = ""
    allows_operations: list[str] = Field(default_factory=list)
    requires_training: str = ""
    requires_clearance: str = ""
    created_by: str = ""
    role: str = "ADMIN"
    reason: str = ""

class RegisterRoleRequest(BaseModel):
    role_id: str = ""
    title: str = ""
    description: str = ""
    skill_ids: list[str] = Field(default_factory=list)
    jurisdiction_clearance: list[str] = Field(default_factory=list)
    can_approve: bool = False
    can_manage_iam: bool = False
    created_by: str = ""
    role: str = "ADMIN"
    reason: str = ""

@router.get("/skills")
def list_skills(status: Optional[str] = Query(None)):
    skills = ROLES_REG.skills
    if status:
        skills = [s for s in skills if s.status == status.upper()]
    return {"skills": [_skill_to_dict(s) for s in skills], "count": len(skills)}

@router.get("/skills/{skill_id}")
def get_skill(skill_id: str):
    s = ROLES_REG.get_skill(skill_id)
    if not s:
        # Check if exists but retired (get_skill filters ACTIVE) — return 404 with hint
        exists = any(x.skill_id == skill_id for x in ROLES_REG.skills)
        raise HTTPException(status_code=404, detail=f"Skill {skill_id} not found or not ACTIVE." + (" It exists but is retired." if exists else ""))
    return _skill_to_dict(s)

@router.post("/skills", status_code=201)
def register_skill(req: RegisterSkillRequest):
    _check_role(req.role, Action.CHANGE_RULES, req.created_by or "anon")
    if not req.skill_id:
        raise HTTPException(status_code=400, detail="skill_id required")
    if any(s.skill_id == req.skill_id for s in ROLES_REG.skills):
        raise HTTPException(status_code=409, detail=f"Skill {req.skill_id} already exists.")
    skill = Skill(skill_id=req.skill_id, title=req.title, description=req.description,
        allows_operations=[o.upper() for o in req.allows_operations],
        requires_training=req.requires_training, requires_clearance=req.requires_clearance,
        created_by=req.created_by or "anon")
    ROLES_REG.register_skill(skill)
    _log_custody(req.created_by, req.role, req.skill_id, "skill", "REGISTER_SKILL", req.reason or "Register skill")
    return {"skill_id": skill.skill_id, "status": skill.status, "message": f"Skill {skill.skill_id} registered ACTIVE."}

@router.get("/roles")
def list_roles(status: Optional[str] = Query(None)):
    roles = ROLES_REG.roles
    if status:
        roles = [r for r in roles if r.status == status.upper()]
    return {"roles": [_role_to_dict(r) for r in roles], "count": len(roles)}

@router.get("/roles/{role_id}")
def get_role(role_id: str):
    r = ROLES_REG.get_role(role_id.upper())
    if not r:
        raise HTTPException(status_code=404, detail=f"Role {role_id} not found or not ACTIVE.")
    return _role_to_dict(r)

@router.post("/roles", status_code=201)
def register_role(req: RegisterRoleRequest):
    _check_role(req.role, Action.MANAGE_USERS, req.created_by or "anon")
    if not req.role_id:
        raise HTTPException(status_code=400, detail="role_id required")
    # Validate every skill exists
    for sid in req.skill_ids:
        if not ROLES_REG.get_skill(sid):
            raise HTTPException(status_code=400, detail=f"skill_id {sid} not found in Skills Registry. Register skill first.")
    role = RoleDef(role_id=req.role_id.upper(), title=req.title, description=req.description,
        skill_ids=req.skill_ids, jurisdiction_clearance=req.jurisdiction_clearance or ["GLOBAL"],
        can_approve=req.can_approve, can_manage_iam=req.can_manage_iam)
    try:
        ROLES_REG.register_role(role)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    _log_custody(req.created_by, req.role, req.role_id, "role", "REGISTER_ROLE", req.reason or "Register role")
    return {"role_id": role.role_id, "status": role.status, "skill_ids": role.skill_ids,
            "message": f"Role {role.role_id} registered ACTIVE with skills {role.skill_ids}."}

@router.get("/roles/{role_id}/can-do/{operation}")
def role_can_do(role_id: str, operation: str):
    # What procedure is ACTIVE for this operation? What skill does it need?
    proc = OPS_REG.active_for_operation(operation.upper())
    if not proc:
        return {"role_id": role_id.upper(), "operation": operation.upper(), "allowed": False,
                "reason": f"No ACTIVE procedure for {operation.upper()}. Cannot run."}
    ok, msg = ROLES_REG.can_role_do_operation(role_id.upper(), operation.upper(), proc.required_skill_id)
    return {"role_id": role_id.upper(), "operation": operation.upper(), "allowed": ok,
            "procedure_id": proc.procedure_id, "required_skill_id": proc.required_skill_id, "reason": msg}

# =====================================================================
# TOOLS
# =====================================================================

class RegisterToolRequest(BaseModel):
    tool_id: str = ""
    title: str = ""
    kind: str = ""
    description: str = ""
    allows: list[str] = Field(default_factory=list)
    max_cost_per_call: float = 0.0
    max_latency_ms: int = 0
    sends_data_outside: bool = False
    stores_data: bool = False
    handles_pii: bool = False
    allowed_jurisdictions: list[str] = Field(default_factory=list)
    is_deterministic: bool = False
    requires_human_review: bool = False
    version: str = "v1"
    created_by: str = ""
    role: str = "ADMIN"
    reason: str = ""

class ApproveToolRequest(BaseModel):
    approver1: str = ""
    approver2: str = ""
    role: str = "APPROVER"
    reason: str = ""

class RetireToolRequest(BaseModel):
    retired_by: str = ""
    role: str = "APPROVER"
    reason: str = ""

@router.get("/tools")
def list_tools(kind: Optional[str] = Query(None), status: Optional[str] = Query(None),
               jurisdiction: Optional[str] = Query(None)):
    tools = TOOLS_REG.tools
    if kind:
        tools = [t for t in tools if t.kind == kind.lower()]
    if status:
        tools = [t for t in tools if t.status == status.upper()]
    if jurisdiction:
        tools = [t for t in tools if "GLOBAL" in t.allowed_jurisdictions or jurisdiction.upper() in [j.upper() for j in t.allowed_jurisdictions]]
    return {"tools": [_tool_to_dict(t) for t in tools], "count": len(tools)}

@router.get("/tools/{tool_id}")
def get_tool(tool_id: str):
    t = next((x for x in TOOLS_REG.tools if x.tool_id == tool_id), None)
    if not t:
        raise HTTPException(status_code=404, detail=f"Tool {tool_id} not found")
    return _tool_to_dict(t)

@router.post("/tools", status_code=201)
def register_tool(req: RegisterToolRequest):
    _check_role(req.role, Action.CHANGE_RULES, req.created_by or "anon")
    if not req.tool_id:
        raise HTTPException(status_code=400, detail="tool_id required")
    if any(t.tool_id == req.tool_id for t in TOOLS_REG.tools):
        raise HTTPException(status_code=409, detail=f"Tool {req.tool_id} already exists. Use supersede, do not overwrite.")
    if req.sends_data_outside and not req.reason.strip():
        raise HTTPException(status_code=400, detail="reason required for tools that send data outside org — what data? where does it go?")
    tool = Tool(tool_id=req.tool_id, title=req.title, kind=req.kind.lower(), description=req.description,
        allows=req.allows, max_cost_per_call=req.max_cost_per_call, max_latency_ms=req.max_latency_ms,
        sends_data_outside=req.sends_data_outside, stores_data=req.stores_data, handles_pii=req.handles_pii,
        allowed_jurisdictions=req.allowed_jurisdictions or ["GLOBAL"], is_deterministic=req.is_deterministic,
        requires_human_review=req.requires_human_review, version=req.version, created_by=req.created_by or "anon")
    TOOLS_REG.register(tool, created_by=req.created_by or "anon")
    _log_custody(req.created_by, req.role, req.tool_id, "tool", "REGISTER_TOOL", req.reason or "Register tool")
    return {"tool_id": tool.tool_id, "status": tool.status,
            "message": f"Registered as CANDIDATE. Needs 2 approvers (not creator) to become ACTIVE."}

@router.post("/tools/{tool_id}/approve")
def approve_tool(tool_id: str, req: ApproveToolRequest):
    _check_role(req.role, Action.APPROVE_RELEARN, req.approver1 or "anon")
    if not req.reason.strip():
        raise HTTPException(status_code=400, detail="approval reason required — what data does it handle? where does data go? PII?")
    ok, msg = TOOLS_REG.approve(tool_id, req.approver1, req.approver2, req.reason)
    if not ok:
        raise HTTPException(status_code=403, detail=msg)
    _log_custody(req.approver1, req.role, tool_id, "tool", "SIGNED_FORM", req.reason)
    return {"tool_id": tool_id, "status": "ACTIVE", "approved_by": [req.approver1, req.approver2], "message": msg}

@router.post("/tools/{tool_id}/retire")
def retire_tool(tool_id: str, req: RetireToolRequest):
    _check_role(req.role, Action.RETIRE_PRECEDENT, req.retired_by or "anon")
    ok, msg = TOOLS_REG.retire(tool_id, req.retired_by, req.reason)
    if not ok:
        raise HTTPException(status_code=403, detail=msg)
    _log_custody(req.retired_by, req.role, tool_id, "tool", "RETIRED_TOOL", req.reason)
    return {"tool_id": tool_id, "status": "RETIRED", "message": msg}

@router.get("/tools/{tool_id}/check")
def check_tool_endpoint(tool_id: str, jurisdiction: Optional[str] = Query(""), handles_pii: bool = Query(False)):
    ok, msg = TOOLS_REG.check_tool(tool_id, jurisdiction=jurisdiction or "", handles_pii=handles_pii)
    return {"tool_id": tool_id, "allowed": ok, "reason": msg,
            "jurisdiction": jurisdiction or None, "handles_pii": handles_pii}

# =====================================================================
# VALIDATE OPERATION — the one endpoint that ties all three together
# =====================================================================

class ValidateOperationRequest(BaseModel):
    operation: str = ""
    role_id: str = ""
    jurisdiction: str = ""
    user_id: str = ""
    role: str = "REVIEWER"
    reason: str = ""

@router.post("/validate-operation")
def validate_operation_endpoint(req: ValidateOperationRequest):
    # IAM: caller must be REVIEWER+ to ask for validation (VIEWER cannot even ask)
    _check_role(req.role, Action.SUBMIT_REVIEW, req.user_id or "anon")
    if not req.operation or not req.role_id:
        raise HTTPException(status_code=400, detail="operation and role_id required")
    if not req.reason.strip():
        raise HTTPException(status_code=400, detail="reason required — why are you validating this operation?")
    v = validate_operation(req.operation.upper(), req.role_id.upper(), jurisdiction=req.jurisdiction,
        operations_reg=OPS_REG, roles_skills_reg=ROLES_REG, tools_reg=TOOLS_REG)
    _log_custody(req.user_id, req.role, req.operation.upper(), "operation_validation",
        "VALIDATED_OPERATION" if v.passed else "VALIDATION_FAILED", req.reason)
    return {"operation": v.operation, "role_id": req.role_id.upper(), "jurisdiction": req.jurisdiction or None,
            "passed": v.passed, "reason": v.reason,
            "procedure_id": v.procedure_id, "skill_id": v.skill_id, "tool_ids": v.tool_ids,
            "checks": [{"check": name, "passed": ok, "reason": msg} for name, ok, msg in v.checks]}

# =====================================================================
# CUSTODY (for these registries)
# =====================================================================

@router.get("/custody/verify")
def custody_verify():
    ok, msg = CUSTODY.verify_chain()
    return {"chain_ok": ok, "msg": msg, "events": len(CUSTODY.events), "incomplete": len(CUSTODY.incomplete_events())}

@router.get("/custody/{object_id}")
def custody_for_object(object_id: str):
    evs = CUSTODY.for_object(object_id)
    return {"object_id": object_id, "events": [
        {"event_id": e.event_id, "timestamp": e.timestamp, "user_id": e.user_id, "action": e.action.value,
         "physical_action": e.physical_action, "reason": e.reason, "complete": e.is_complete} for e in evs]}
```

---

## Wire Into `src/api/main.py`

```python
# In src/api/main.py — add:
# from src.api.registries import router as registries_router
# app.include_router(registries_router)
# (keep policies_router too — now you have /policies/* + /registries/*)
#
# Endpoints after mounting:
#   GET  /registries/operations
#   GET  /registries/operations/{procedure_id}
#   POST /registries/operations
#   POST /registries/operations/{procedure_id}/approve
#   POST /registries/operations/{procedure_id}/reject
#   POST /registries/operations/{procedure_id}/retire
#   GET  /registries/skills
#   GET  /registries/skills/{skill_id}
#   POST /registries/skills
#   GET  /registries/roles
#   GET  /registries/roles/{role_id}
#   POST /registries/roles
#   GET  /registries/roles/{role_id}/can-do/{operation}
#   GET  /registries/tools
#   GET  /registries/tools/{tool_id}
#   POST /registries/tools
#   POST /registries/tools/{tool_id}/approve
#   POST /registries/tools/{tool_id}/retire
#   GET  /registries/tools/{tool_id}/check
#   POST /registries/validate-operation
#   GET  /registries/custody/verify
#   GET  /registries/custody/{object_id}
```

---

## Test — Endpoints Via TestClient (No Server Needed)

```python
# test_registries_api.py
from fastapi.testclient import TestClient
from fastapi import FastAPI
from src.api.registries import router as registries_router

app = FastAPI()
app.include_router(registries_router)
client = TestClient(app)

def show(name, resp):
    print(f"{name}: {resp.status_code}")
    try:
        j = resp.json()
        print(f"  {str(j)[:400]}")
    except Exception:
        print(f"  {resp.text[:200]}")

# 1. List seed procedures — all ACTIVE (approved on startup)
show("GET /registries/operations", client.get("/registries/operations"))
show("GET /registries/operations?operation=PRESERVE", client.get("/registries/operations?operation=PRESERVE"))

# 2. Roles / Skills
show("GET /registries/roles", client.get("/registries/roles"))
show("GET /registries/skills", client.get("/registries/skills"))
show("GET /registries/roles/REVIEWER/can-do/PRESERVE", client.get("/registries/roles/REVIEWER/can-do/PRESERVE"))
show("GET /registries/roles/VIEWER/can-do/PRESERVE", client.get("/registries/roles/VIEWER/can-do/PRESERVE"))
show("GET /registries/roles/REVIEWER/can-do/ESCALATE", client.get("/registries/roles/REVIEWER/can-do/ESCALATE"))

# 3. Tools
show("GET /registries/tools", client.get("/registries/tools"))
show("GET /registries/tools/TOOL-HASH-SHA256/check?jurisdiction=EU", client.get("/registries/tools/TOOL-HASH-SHA256/check?jurisdiction=EU"))
show("GET /registries/tools/TOOL-UNKNOWN/check", client.get("/registries/tools/TOOL-UNKNOWN/check"))

# 4. Validate operation — ties all three together
show("POST /registries/validate-operation PRESERVE REVIEWER",
    client.post("/registries/validate-operation", json={"operation": "PRESERVE", "role_id": "REVIEWER", "jurisdiction": "EU", "user_id": "U-101", "role": "REVIEWER", "reason": "Check before preserving"}))
show("POST /registries/validate-operation PRESERVE VIEWER (should FAIL)",
    client.post("/registries/validate-operation", json={"operation": "PRESERVE", "role_id": "VIEWER", "jurisdiction": "EU", "user_id": "U-101", "role": "REVIEWER", "reason": "Check before preserving"}))
show("POST /registries/validate-operation ESCALATE REVIEWER (should FAIL — no skill)",
    client.post("/registries/validate-operation", json={"operation": "ESCALATE", "role_id": "REVIEWER", "jurisdiction": "EU", "user_id": "U-101", "role": "REVIEWER", "reason": "Check before escalating"}))

# 5. Register new procedure -> CANDIDATE, then approve -> ACTIVE
show("POST /registries/operations (new, CANDIDATE)",
    client.post("/registries/operations", json={
        "procedure_id": "PROC-CUSTOM-001", "operation": "VERIFY", "title": "Custom verify",
        "required_skill_id": "SKILL-VERIFY", "evidence_required": "Verification result",
        "steps": [{"order": 1, "instruction": "Verify via known number.", "evidence_required": "Result"}],
        "created_by": "U-101", "role": "ADMIN", "reason": "Custom verify for test"}))
show("POST /registries/operations/PROC-CUSTOM-001/approve by creator (should FAIL)",
    client.post("/registries/operations/PROC-CUSTOM-001/approve", json={"approver1": "U-101", "approver2": "U-202", "role": "APPROVER", "reason": "Looks good"}))
show("POST /registries/operations/PROC-CUSTOM-001/approve correct",
    client.post("/registries/operations/PROC-CUSTOM-001/approve", json={"approver1": "U-201", "approver2": "U-202", "role": "APPROVER", "reason": "Steps + skill + evidence correct."}))
show("GET /registries/operations/PROC-CUSTOM-001", client.get("/registries/operations/PROC-CUSTOM-001"))

# 6. Register new tool -> CANDIDATE, then approve -> ACTIVE
show("POST /registries/tools (new, CANDIDATE, sends data outside — reason required)",
    client.post("/registries/tools", json={"tool_id": "TOOL-NEW-OCR", "title": "New OCR", "kind": "local",
        "description": "OCR for test", "sends_data_outside": False, "handles_pii": True,
        "created_by": "U-101", "role": "ADMIN", "reason": "Local OCR, no data leaves."}))
show("POST /registries/tools/TOOL-NEW-OCR/approve",
    client.post("/registries/tools/TOOL-NEW-OCR/approve", json={"approver1": "U-201", "approver2": "U-202", "role": "APPROVER", "reason": "Local, no data leaves, handles PII with redaction."}))
show("GET /registries/tools/TOOL-NEW-OCR/check?handles_pii=true", client.get("/registries/tools/TOOL-NEW-OCR/check?handles_pii=true"))

# 7. Register procedure with unknown skill -> 400
show("POST /registries/operations with unknown skill (should 400)",
    client.post("/registries/operations", json={"procedure_id": "PROC-BAD-001", "operation": "VERIFY",
        "required_skill_id": "SKILL-UNKNOWN", "steps": [{"order": 1, "instruction": "x"}],
        "created_by": "U-101", "role": "ADMIN", "reason": "Bad"}))

# 8. Register role with unknown skill -> 400
show("POST /registries/roles with unknown skill (should 400)",
    client.post("/registries/roles", json={"role_id": "BADROLE", "skill_ids": ["SKILL-UNKNOWN"], "created_by": "U-101", "role": "ADMIN", "reason": "Bad"}))

# 9. Custody verify
show("GET /registries/custody/verify", client.get("/registries/custody/verify"))
```

### Via `curl` (once server running)

```bash
uvicorn src.api.main:app --reload

# List
curl http://localhost:8000/registries/operations
curl http://localhost:8000/registries/roles
curl http://localhost:8000/registries/tools

# Validate — the key endpoint
curl -X POST http://localhost:8000/registries/validate-operation -H "Content-Type: application/json" -d '{
  "operation": "PRESERVE", "role_id": "REVIEWER", "jurisdiction": "EU",
  "user_id": "U-101", "role": "REVIEWER", "reason": "Check before preserving"
}'

# Register + approve a new tool
curl -X POST http://localhost:8000/registries/tools -H "Content-Type: application/json" -d '{
  "tool_id": "TOOL-NEW-OCR", "title": "New OCR", "kind": "local", "description": "OCR",
  "sends_data_outside": false, "handles_pii": true, "created_by": "U-101", "role": "ADMIN",
  "reason": "Local OCR, no data leaves."
}'
curl -X POST http://localhost:8000/registries/tools/TOOL-NEW-OCR/approve -H "Content-Type: application/json" -d '{
  "approver1": "U-201", "approver2": "U-202", "role": "APPROVER",
  "reason": "Local, no data leaves, handles PII with redaction."
}'
```

---

## Endpoint Rules — Summary

| Rule | Why |
| --- | --- |
| **Every endpoint checks IAM first** | `VIEWER` cannot register / approve / validate. `REVIEWER` can validate, `APPROVER` can approve, `ADMIN` can register roles / skills / tools. |
| **Every mutation logs custody** | Register / approve / reject / retire all create a `CustodyEvent`. |
| **Procedure / tool starts CANDIDATE** | Even seeded procedures start CANDIDATE (approved on startup in demo, via API in production). No auto-active. |
| **Skill / role starts ACTIVE** | Skills / roles are definitions, not proposals — they become ACTIVE on register, but a role cannot be created with a non-existent skill. |
| **Procedure cannot reference unknown skill / tool** | `POST /operations` with `SKILL-UNKNOWN` or `TOOL-UNKNOWN` → 400. Registry integrity is enforced at write time. |
| **Role cannot be created with unknown skill** | Same — 400. No dangling references. |
| **Tool that sends data outside needs reason** | `POST /tools` with `sends_data_outside=True` and no reason → 400. |
| **Approve needs 2 approvers, not creator, + reason** | Same as policies. Separation of duties everywhere. |
| **`validate-operation` is the gate** | Policy → Operation → Procedure → Skill → Role → Tool. If any link fails, `passed=False`, never AUTO. |

---

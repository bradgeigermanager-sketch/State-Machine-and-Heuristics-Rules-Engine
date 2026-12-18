These three go alongside the Policy Registry — they answer the three questions every policy tree needs:

- **Operations / Procedures Registry** — *how* do we do this? What are the steps?
- **Roles / Skills Registry** — *who* can do this? What skill / clearance does it need?
- **Tools Registry** — *with what*? What tool / system / model is allowed, and what are its limits?

If any one is missing, a policy can say "VERIFY" but no one knows what VERIFY means, who can do it, or with what tool.

---

## The Three Registries — How They Link

```
Policy Tree
  → Operations (O1, O2...) — each OperationStep.action must exist in Operations Registry
      → Each Operation requires a Skill — Skill must exist in Roles/Skills Registry
          → Each Skill is held by a Role — Role must exist in Roles Registry
              → Each Operation may use a Tool — Tool must exist in Tools Registry
                  → Tool has limits: cost, latency, grounding, jurisdiction, audit

Example:
  Policy POL-THREAT-001
    Operation O2: PRESERVE
      → Procedure PROC-PRESERVE-001 (steps 1-5, evidence = hash + copy)
      → Requires Skill SKILL-PRESERVE (can hash + store evidence)
      → Held by Role REVIEWER, APPROVER, ADMIN
      → Uses Tool TOOL-HASH-SHA256 (allowed, no PII, local)
```

**Rule: No operation can run if its procedure, skill, or tool is not in a registry, or is retired / not approved.** Unknown procedure / skill / tool = HUMAN_REVIEW, never AUTO.

---

## File: `src/registry/operations.py` — Operations / Procedures Registry

```python
# src/registry/operations.py
# Operations / Procedures Registry: what does each operation mean, step by step?
# A policy says "PRESERVE" — this registry says what PRESERVE actually does.

from dataclasses import dataclass, field
from datetime import datetime, timezone

@dataclass
class ProcedureStep:
    order: int
    instruction: str
    evidence_required: str = ""  # what this step must produce
    # What tool, if any, does this step use? Must exist in Tools Registry.
    tool_id: str = ""  # e.g. "TOOL-HASH-SHA256" or "" if no tool

@dataclass
class Procedure:
    procedure_id: str  # e.g. "PROC-PRESERVE-001"
    operation: str = ""  # "PRESERVE" / "DOCUMENT" / "VERIFY" / "NOTIFY" / "ESCALATE" / "SAFETY" / "DO_NOT_ENGAGE" / "SUPPORT"
    title: str = ""
    version: str = "v1"
    # Steps in order
    steps: list[ProcedureStep] = field(default_factory=list)
    # Who can run this procedure? Skill required (must exist in Roles/Skills Registry)
    required_skill_id: str = ""  # e.g. "SKILL-PRESERVE"
    # What evidence must the whole procedure produce?
    evidence_required: str = ""
    # Safety / limits
    deadline: str = ""  # "NOW" / "SAME_DAY" / "24H"
    do_not: str = ""
    # Lifecycle
    status: str = "CANDIDATE"  # CANDIDATE / ACTIVE / SUPERSEDED / RETIRED / REJECTED
    created_by: str = ""
    approved_by: list[str] = field(default_factory=list)
    approval_reason: str = ""
    superseded_by: str = ""
    history: list[dict] = field(default_factory=list)

    def log(self, action: str, by: str, reason: str = ""):
        self.history.append({"action": action, "by": by, "reason": reason,
            "at": datetime.now(timezone.utc).isoformat(), "status_after": self.status})

class OperationsRegistry:
    def __init__(self):
        self.procedures: list[Procedure] = []

    def register(self, proc: Procedure, created_by: str) -> Procedure:
        proc.status = "CANDIDATE"
        proc.created_by = created_by
        proc.log("REGISTER", created_by, f"Registered {proc.procedure_id} for operation {proc.operation} as CANDIDATE.")
        self.procedures.append(proc)
        return proc

    def approve(self, procedure_id: str, approver1: str, approver2: str, reason: str) -> tuple[bool, str]:
        proc = next((p for p in self.procedures if p.procedure_id == procedure_id), None)
        if not proc:
            return False, f"APPROVE DENY: procedure {procedure_id} not found."
        if proc.status != "CANDIDATE":
            return False, f"APPROVE DENY: {procedure_id} is {proc.status}, not CANDIDATE."
        if approver1 == approver2 or approver1 == proc.created_by or approver2 == proc.created_by:
            return False, "APPROVE DENY: need 2 approvers, different from each other and from creator."
        if not reason.strip():
            return False, "APPROVE DENY: approval reason required."
        if not proc.required_skill_id:
            return False, f"APPROVE DENY: {procedure_id} has no required_skill_id. Every procedure needs a skill."
        if not proc.steps:
            return False, f"APPROVE DENY: {procedure_id} has no steps. Procedure must define steps."
        proc.status = "ACTIVE"
        proc.approved_by = [approver1, approver2]
        proc.approval_reason = reason
        proc.log("APPROVE", f"{approver1}+{approver2}", reason)
        return True, f"APPROVED: {procedure_id} is now ACTIVE."

    def reject(self, procedure_id: str, rejected_by: str, reason: str) -> tuple[bool, str]:
        proc = next((p for p in self.procedures if p.procedure_id == procedure_id), None)
        if not proc or proc.status != "CANDIDATE":
            return False, f"REJECT DENY: {procedure_id} not found or not CANDIDATE."
        if rejected_by == proc.created_by or not reason.strip():
            return False, "REJECT DENY: need different reviewer + reason."
        proc.status = "REJECTED"
        proc.log("REJECT", rejected_by, reason)
        return True, f"REJECTED: {procedure_id}. Kept for audit."

    def retire(self, procedure_id: str, retired_by: str, reason: str) -> tuple[bool, str]:
        proc = next((p for p in self.procedures if p.procedure_id == procedure_id), None)
        if not proc or proc.status != "ACTIVE":
            return False, f"RETIRE DENY: {procedure_id} not found or not ACTIVE."
        if retired_by == proc.created_by or not reason.strip():
            return False, "RETIRE DENY: need different reviewer + reason."
        proc.status = "RETIRED"
        proc.log("RETIRE", retired_by, reason)
        return True, f"RETIRED: {procedure_id}. Kept for audit."

    def active_for_operation(self, operation: str) -> Procedure | None:
        actives = [p for p in self.procedures if p.operation == operation and p.status == "ACTIVE"]
        if not actives:
            return None
        # Highest version wins — simplified: last registered active
        return actives[-1]

    def get(self, procedure_id: str) -> Procedure | None:
        return next((p for p in self.procedures if p.procedure_id == procedure_id), None)

# --- Seed: Core procedures for our primitives ---

def seed_operations_registry() -> OperationsRegistry:
    reg = OperationsRegistry()
    seeds = [
        Procedure(procedure_id="PROC-PRESERVE-001", operation="PRESERVE", title="Preserve original evidence",
            version="v1", required_skill_id="SKILL-PRESERVE", evidence_required="Original + SHA256 hash + independent copy ref",
            deadline="NOW", do_not="Do NOT edit, crop, or delete original.",
            steps=[
                ProcedureStep(order=1, instruction="Save original as-is (screenshot / export / download). Do not edit.", evidence_required="Original saved", tool_id=""),
                ProcedureStep(order=2, instruction="Hash original with SHA256. Record hash + timestamp.", evidence_required="SHA256 hash", tool_id="TOOL-HASH-SHA256"),
                ProcedureStep(order=3, instruction="Keep independent copy (not only on actor's device). Record where copy lives.", evidence_required="Independent copy ref"),
                ProcedureStep(order=4, instruction="Log custody: who has evidence now, where, badge if any.", evidence_required="Custody event"),
            ]),
        Procedure(procedure_id="PROC-DOCUMENT-001", operation="DOCUMENT", title="Document now — field note",
            version="v1", required_skill_id="SKILL-DOCUMENT", evidence_required="Field note (timestamp + verbatim + observer + where)",
            deadline="NOW", do_not="Do NOT paraphrase threats. Do NOT write from memory later.",
            steps=[
                ProcedureStep(order=1, instruction="Note exact time (device time + your watch).", evidence_required="Timestamp"),
                ProcedureStep(order=2, instruction="Write exact words in quotes. Verbatim first, summary second.", evidence_required="Verbatim"),
                ProcedureStep(order=3, instruction="Note who was present, where, device, badge if any.", evidence_required="Who/where/device"),
                ProcedureStep(order=4, instruction="Link evidence ref + hash if any.", evidence_required="Evidence ref + hash"),
            ]),
        Procedure(procedure_id="PROC-VERIFY-001", operation="VERIFY", title="Verify via independent channel",
            version="v1", required_skill_id="SKILL-VERIFY", evidence_required="Verification attempt + channel + result",
            deadline="SAME_DAY", do_not="Do NOT verify by asking the actor. Do NOT click link / call number in suspicious message.",
            steps=[
                ProcedureStep(order=1, instruction="Identify claim to verify (identity / request / pretext).", evidence_required="Claim"),
                ProcedureStep(order=2, instruction="Choose independent channel actor does NOT control (known number, trusted contact directly).", evidence_required="Channel"),
                ProcedureStep(order=3, instruction="Verify via that channel. Record result + timestamp.", evidence_required="Verification result"),
            ]),
        Procedure(procedure_id="PROC-NOTIFY-001", operation="NOTIFY", title="Notify trusted contact / reviewer",
            version="v1", required_skill_id="SKILL-NOTIFY", evidence_required="Who notified + when + what shared",
            deadline="SAME_DAY", do_not="Do NOT notify via actor's channel. Do NOT notify actor's friends if they may be involved.",
            steps=[
                ProcedureStep(order=1, instruction="Human decides who to notify (trusted contact / supervisor / safety contact).", evidence_required="Who (human decision)"),
                ProcedureStep(order=2, instruction="Share verbatim + timestamp + evidence, not paraphrase.", evidence_required="What shared"),
                ProcedureStep(order=3, instruction="Record who was notified + when + response.", evidence_required="Notify log"),
            ]),
        Procedure(procedure_id="PROC-ESCALATE-001", operation="ESCALATE", title="Escalate per decision tree",
            version="v1", required_skill_id="SKILL-ESCALATE", evidence_required="Incident report + escalation decision + custody log",
            deadline="SAME_DAY", do_not="Do NOT downgrade because 'it was just words'. Human judges credibility.",
            steps=[
                ProcedureStep(order=1, instruction="Run escalation tree. Record node + reason + deadline.", evidence_required="Escalation decision"),
                ProcedureStep(order=2, instruction="Create incident report from field notes.", evidence_required="Incident report"),
                ProcedureStep(order=3, instruction="Log custody for escalation.", evidence_required="Custody event"),
                ProcedureStep(order=4, instruction="Hand to human reviewer / authority. Record handoff.", evidence_required="Handoff"),
            ]),
        Procedure(procedure_id="PROC-SAFETY-001", operation="SAFETY", title="Safety first",
            version="v1", required_skill_id="SKILL-SAFETY", evidence_required="Safety action + timestamp + where",
            deadline="NOW", do_not="Do NOT stay to document if unsafe. Do NOT confront if unsafe.",
            steps=[
                ProcedureStep(order=1, instruction="If anyone unsafe now, get to safety. Leave, go to safe place, call for help via human.", evidence_required="Safety action"),
                ProcedureStep(order=2, instruction="After safe, document what happened with timestamp + verbatim.", evidence_required="Field note after safe"),
            ]),
        Procedure(procedure_id="PROC-DO_NOT_ENGAGE-001", operation="DO_NOT_ENGAGE", title="Do not engage / debate",
            version="v1", required_skill_id="SKILL-DOCUMENT", evidence_required="No reply sent + reason",
            deadline="NOW", do_not="Do NOT reply to threat to test it. Do NOT argue about what happened.",
            steps=[
                ProcedureStep(order=1, instruction="Do not reply / debate / explain. Document instead.", evidence_required="No reply"),
                ProcedureStep(order=2, instruction="Preserve + document + escalate.", evidence_required="Preserve + document"),
            ]),
        Procedure(procedure_id="PROC-SUPPORT-001", operation="SUPPORT", title="Support target",
            version="v1", required_skill_id="SKILL-SUPPORT", evidence_required="Support offered + target's decision",
            deadline="SAME_DAY", do_not="Do NOT blame target. Do NOT prescribe legal / medical advice.",
            steps=[
                ProcedureStep(order=1, instruction="Listen, believe, do not blame.", evidence_required="Support note"),
                ProcedureStep(order=2, instruction="Offer resources via human (safety, legal, counseling — human provides). Let target decide next steps.", evidence_required="Resources offered (human) + target decision"),
            ]),
    ]
    for s in seeds:
        reg.register(s, created_by="SYSTEM-SEED")
    return reg
```

---

## File: `src/registry/roles_skills.py` — Roles / Skills Registry

```python
# src/registry/roles_skills.py
# Roles / Skills Registry: who can do what, and what skill does it need?
# Role = who. Skill = what they can do. A role holds skills. A procedure requires a skill.

from dataclasses import dataclass, field
from datetime import datetime, timezone

@dataclass
class Skill:
    skill_id: str  # e.g. "SKILL-PRESERVE"
    title: str = ""
    description: str = ""
    # What does holding this skill allow? (operation names)
    allows_operations: list[str] = field(default_factory=list)
    # Clearance / training required to hold this skill
    requires_training: str = ""  # e.g. "Evidence handling training" / "" if none
    requires_clearance: str = ""  # e.g. "EU" / "" if none
    # Lifecycle
    status: str = "ACTIVE"  # ACTIVE / RETIRED
    created_by: str = ""

@dataclass
class RoleDef:
    role_id: str  # "VIEWER" / "REVIEWER" / "APPROVER" / "ADMIN" / "AUDITOR" / "SYSTEM"
    title: str = ""
    description: str = ""
    # Skills this role holds — must exist in Skills Registry
    skill_ids: list[str] = field(default_factory=list)
    # Jurisdiction clearance for this role (can be overridden per user)
    jurisdiction_clearance: list[str] = field(default_factory=list)
    # Can this role approve? Can it manage IAM?
    can_approve: bool = False
    can_manage_iam: bool = False
    status: str = "ACTIVE"

class RolesSkillsRegistry:
    def __init__(self):
        self.skills: list[Skill] = []
        self.roles: list[RoleDef] = []

    def register_skill(self, skill: Skill) -> Skill:
        if any(s.skill_id == skill.skill_id for s in self.skills):
            raise ValueError(f"Skill {skill.skill_id} already exists.")
        self.skills.append(skill)
        return skill

    def register_role(self, role: RoleDef) -> RoleDef:
        # Validate: every skill_id must exist
        for sid in role.skill_ids:
            if not self.get_skill(sid):
                raise ValueError(f"Role {role.role_id} requires skill {sid} which does not exist in Skills Registry.")
        if any(r.role_id == role.role_id for r in self.roles):
            raise ValueError(f"Role {role.role_id} already exists.")
        self.roles.append(role)
        return role

    def get_skill(self, skill_id: str) -> Skill | None:
        return next((s for s in self.skills if s.skill_id == skill_id and s.status == "ACTIVE"), None)

    def get_role(self, role_id: str) -> RoleDef | None:
        return next((r for r in self.roles if r.role_id == role_id and r.status == "ACTIVE"), None)

    def role_has_skill(self, role_id: str, skill_id: str) -> tuple[bool, str]:
        role = self.get_role(role_id)
        if not role:
            return False, f"Role {role_id} not found or not ACTIVE."
        if skill_id not in role.skill_ids:
            return False, f"Role {role_id} does not hold skill {skill_id}. Skills: {role.skill_ids}"
        if not self.get_skill(skill_id):
            return False, f"Skill {skill_id} not found or not ACTIVE."
        return True, f"Role {role_id} holds skill {skill_id}."

    def can_role_do_operation(self, role_id: str, operation: str, procedure_required_skill: str) -> tuple[bool, str]:
        """Check: role -> skill -> procedure -> operation. All three must link."""
        ok, msg = self.role_has_skill(role_id, procedure_required_skill)
        if not ok:
            return False, f"OPERATION DENY: {operation} requires skill {procedure_required_skill}. {msg}"
        skill = self.get_skill(procedure_required_skill)
        if operation not in skill.allows_operations:
            return False, f"OPERATION DENY: skill {procedure_required_skill} does not allow operation {operation}. Allows: {skill.allows_operations}"
        return True, f"OPERATION ALLOW: role {role_id} via skill {procedure_required_skill} can do {operation}."

def seed_roles_skills_registry() -> RolesSkillsRegistry:
    reg = RolesSkillsRegistry()
    skills = [
        Skill(skill_id="SKILL-PRESERVE", title="Preserve evidence", description="Save original, hash, independent copy, custody log.", allows_operations=["PRESERVE"]),
        Skill(skill_id="SKILL-DOCUMENT", title="Document field notes", description="Write timestamp + verbatim + observer + where.", allows_operations=["DOCUMENT", "DO_NOT_ENGAGE"]),
        Skill(skill_id="SKILL-VERIFY", title="Verify via independent channel", description="Verify identity / claim via channel actor does not control.", allows_operations=["VERIFY"]),
        Skill(skill_id="SKILL-NOTIFY", title="Notify trusted contact / reviewer", description="Notify human reviewer / safety contact.", allows_operations=["NOTIFY"]),
        Skill(skill_id="SKILL-ESCALATE", title="Escalate per decision tree", description="Run escalation tree, create incident report, hand to human.", allows_operations=["ESCALATE"]),
        Skill(skill_id="SKILL-SAFETY", title="Safety first", description="Ensure safety, then document.", allows_operations=["SAFETY"]),
        Skill(skill_id="SKILL-SUPPORT", title="Support target", description="Listen, believe, do not blame, offer resources via human.", allows_operations=["SUPPORT"]),
        Skill(skill_id="SKILL-APPROVE", title="Approve policy / precedent / re-learn", description="Approve with separation of duties.", allows_operations=["APPROVE"]),
        Skill(skill_id="SKILL-AUDIT", title="Audit chain + custody", description="Read audit, verify chain, read IAM log. No writes.", allows_operations=["AUDIT"]),
        Skill(skill_id="SKILL-MANAGE-IAM", title="Manage IAM / devices", description="Manage roles, users, devices.", allows_operations=["MANAGE_IAM"]),
    ]
    for s in skills:
        reg.register_skill(s)
    roles = [
        RoleDef(role_id="VIEWER", title="Viewer", description="Read pattern only.", skill_ids=[], jurisdiction_clearance=["GLOBAL"]),
        RoleDef(role_id="REVIEWER", title="Reviewer", description="Read verbose (if clearance), document, preserve, verify, notify.", skill_ids=["SKILL-PRESERVE", "SKILL-DOCUMENT", "SKILL-VERIFY", "SKILL-NOTIFY", "SKILL-SUPPORT"], jurisdiction_clearance=["GLOBAL"]),
        RoleDef(role_id="APPROVER", title="Approver", description="Reviewer + approve, escalate, safety.", skill_ids=["SKILL-PRESERVE", "SKILL-DOCUMENT", "SKILL-VERIFY", "SKILL-NOTIFY", "SKILL-SUPPORT", "SKILL-ESCALATE", "SKILL-SAFETY", "SKILL-APPROVE"], jurisdiction_clearance=["GLOBAL"], can_approve=True),
        RoleDef(role_id="ADMIN", title="Admin", description="Approver + manage IAM / devices / policies.", skill_ids=["SKILL-PRESERVE", "SKILL-DOCUMENT", "SKILL-VERIFY", "SKILL-NOTIFY", "SKILL-SUPPORT", "SKILL-ESCALATE", "SKILL-SAFETY", "SKILL-APPROVE", "SKILL-MANAGE-IAM"], jurisdiction_clearance=["GLOBAL"], can_approve=True, can_manage_iam=True),
        RoleDef(role_id="AUDITOR", title="Auditor", description="Read everything, verify chain. No writes.", skill_ids=["SKILL-AUDIT"], jurisdiction_clearance=["GLOBAL"]),
        RoleDef(role_id="SYSTEM", title="System", description="Automated: grounding, rules, extraction. No approve, no human actions.", skill_ids=["SKILL-DOCUMENT"], jurisdiction_clearance=["GLOBAL"]),
    ]
    for r in roles:
        reg.register_role(r)
    return reg
```

---

## File: `src/registry/tools.py` — Tools Registry

```python
# src/registry/tools.py
# Tools Registry: what tools are allowed, what are their limits, what do they cost / leak?
# A procedure step may use a tool — tool must be ACTIVE, allowed for jurisdiction, and within limits.

from dataclasses import dataclass, field

@dataclass
class Tool:
    tool_id: str  # e.g. "TOOL-HASH-SHA256" / "TOOL-LLM-EXTRACTOR" / "TOOL-SEARCH"
    title: str = ""
    kind: str = ""  # "local" / "api" / "llm" / "search" / "storage" / "hash" / "ocr"
    description: str = ""
    # What does it do? What does it NOT do?
    allows: list[str] = field(default_factory=list)  # e.g. ["hash", "verify"]
    # Limits — hard limits, enforced by caller
    max_cost_per_call: float = 0.0  # 0 = free / local
    max_latency_ms: int = 0  # 0 = no limit
    # Data handling — critical for confidentiality
    sends_data_outside: bool = False  # True = data leaves org (API / cloud LLM) — needs extra approval
    stores_data: bool = False  # True = tool stores input
    handles_pii: bool = False  # True = tool may see PII — needs redaction before use
    # Jurisdiction / clearance
    allowed_jurisdictions: list[str] = field(default_factory=list)  # ["GLOBAL"] or ["EU"]
    # Grounding / reliability
    is_deterministic: bool = False  # True = same input -> same output (hash). False = LLM / search
    requires_human_review: bool = False  # True = output must be human-reviewed before use
    # Lifecycle
    status: str = "CANDIDATE"  # CANDIDATE / ACTIVE / RETIRED / REJECTED
    version: str = "v1"
    created_by: str = ""
    approved_by: list[str] = field(default_factory=list)

class ToolsRegistry:
    def __init__(self):
        self.tools: list[Tool] = []

    def register(self, tool: Tool, created_by: str) -> Tool:
        tool.status = "CANDIDATE"
        tool.created_by = created_by
        self.tools.append(tool)
        return tool

    def approve(self, tool_id: str, approver1: str, approver2: str, reason: str) -> tuple[bool, str]:
        tool = next((t for t in self.tools if t.tool_id == tool_id), None)
        if not tool:
            return False, f"APPROVE DENY: tool {tool_id} not found."
        if tool.status != "CANDIDATE":
            return False, f"APPROVE DENY: {tool_id} is {tool.status}, not CANDIDATE."
        if approver1 == approver2 or approver1 == tool.created_by or approver2 == tool.created_by:
            return False, "APPROVE DENY: need 2 approvers, different from each other and from creator."
        if not reason.strip():
            return False, "APPROVE DENY: approval reason required. What data does it handle? Where does data go?"
        tool.status = "ACTIVE"
        tool.approved_by = [approver1, approver2]
        return True, f"APPROVED: {tool_id} is now ACTIVE."

    def retire(self, tool_id: str, retired_by: str, reason: str) -> tuple[bool, str]:
        tool = next((t for t in self.tools if t.tool_id == tool_id), None)
        if not tool or tool.status != "ACTIVE":
            return False, f"RETIRE DENY: {tool_id} not found or not ACTIVE."
        if retired_by == tool.created_by or not reason.strip():
            return False, "RETIRE DENY: need different reviewer + reason."
        tool.status = "RETIRED"
        return True, f"RETIRED: {tool_id}. Kept for audit."

    def get(self, tool_id: str) -> Tool | None:
        return next((t for t in self.tools if t.tool_id == tool_id and t.status == "ACTIVE"), None)

    def check_tool(self, tool_id: str, jurisdiction: str = "", handles_pii: bool = False) -> tuple[bool, str]:
        tool = next((t for t in self.tools if t.tool_id == tool_id), None)
        if not tool:
            return False, f"TOOL DENY: tool {tool_id} not found in registry."
        if tool.status != "ACTIVE":
            return False, f"TOOL DENY: tool {tool_id} is {tool.status}, not ACTIVE. Cannot use."
        if jurisdiction and tool.allowed_jurisdictions and "GLOBAL" not in tool.allowed_jurisdictions and jurisdiction.upper() not in [j.upper() for j in tool.allowed_jurisdictions]:
            return False, f"TOOL DENY: tool {tool_id} not allowed for jurisdiction {jurisdiction}. Allowed: {tool.allowed_jurisdictions}"
        if handles_pii and not tool.handles_pii:
            return False, f"TOOL DENY: tool {tool_id} does not handle PII. Redact PII before use, or use a PII-approved tool."
        if tool.sends_data_outside:
            return True, f"TOOL ALLOW WITH WARNING: {tool_id} sends data outside org. Human must approve each use. Requires_human_review={tool.requires_human_review}."
        return True, f"TOOL ALLOW: {tool_id} ({tool.kind}) active, jurisdiction OK."

def seed_tools_registry() -> ToolsRegistry:
    reg = ToolsRegistry()
    seeds = [
        Tool(tool_id="TOOL-HASH-SHA256", title="SHA256 Hash", kind="local", description="Hash evidence. Deterministic, local, no data leaves.",
            allows=["hash"], is_deterministic=True, sends_data_outside=False, stores_data=False, handles_pii=False, allowed_jurisdictions=["GLOBAL"]),
        Tool(tool_id="TOOL-LLM-EXTRACTOR", title="LLM Claim Extractor", kind="llm", description="Extract claims from LLM output for grounding. Non-deterministic, must be human-reviewed.",
            allows=["extract_claims"], max_cost_per_call=0.02, sends_data_outside=True, stores_data=False, handles_pii=False, allowed_jurisdictions=["GLOBAL"], is_deterministic=False, requires_human_review=True),
        Tool(tool_id="TOOL-SEARCH", title="Search / Grounding Lookup", kind="search", description="Look up observed sources for grounding. May see PII if query has PII — redact first.",
            allows=["search"], sends_data_outside=True, stores_data=False, handles_pii=True, allowed_jurisdictions=["GLOBAL"], is_deterministic=False, requires_human_review=False),
        Tool(tool_id="TOOL-STORAGE-ENCRYPTED", title="Encrypted Storage", kind="storage", description="Store verbose / evidence encrypted. Local / org-controlled.",
            allows=["store", "retrieve"], sends_data_outside=False, stores_data=True, handles_pii=True, allowed_jurisdictions=["GLOBAL"], is_deterministic=True),
        Tool(tool_id="TOOL-OCR", title="OCR (Image to Text)", kind="local", description="OCR for screenshots / photos. Local, deterministic-ish.",
            allows=["ocr"], sends_data_outside=False, stores_data=False, handles_pii=True, allowed_jurisdictions=["GLOBAL"], is_deterministic=False, requires_human_review=True),
        Tool(tool_id="TOOL-CUSTODY-LOG", title="Custody Log (Hash Chain)", kind="local", description="Append-only hash-chained custody log. No data leaves.",
            allows=["log_custody", "verify_chain"], sends_data_outside=False, stores_data=True, handles_pii=False, allowed_jurisdictions=["GLOBAL"], is_deterministic=True),
    ]
    for s in seeds:
        reg.register(s, created_by="SYSTEM-SEED")
        # Seed tools are approved by system seed — in production, approve via 2 humans
        s.status = "ACTIVE"
        s.approved_by = ["SYSTEM-SEED", "SYSTEM-SEED"]
    return reg
```

---

## File: `src/registry/validate_operation.py` — Check All Three Before Running an Operation

```python
# src/registry/validate_operation.py
# Validate Operation: Policy says O -> Procedure exists? Skill exists? Role holds skill? Tool exists + allowed?
# ALL must pass. Any fail = HUMAN_REVIEW, never AUTO.

from dataclasses import dataclass, field

@dataclass
class OperationValidation:
    operation: str
    passed: bool
    reason: str
    checks: list[tuple[str, bool, str]] = field(default_factory=list)
    procedure_id: str = ""
    skill_id: str = ""
    tool_ids: list[str] = field(default_factory=list)

def validate_operation(
    operation: str, role_id: str, jurisdiction: str = "",
    operations_reg=None, roles_skills_reg=None, tools_reg=None,
) -> OperationValidation:
    checks: list[tuple[str, bool, str]] = []
    # 1. Procedure exists + ACTIVE for this operation
    proc = operations_reg.active_for_operation(operation) if operations_reg else None
    if not proc:
        checks.append(("procedure", False, f"No ACTIVE procedure for operation {operation}. Cannot run."))
        return OperationValidation(operation=operation, passed=False, reason=f"No ACTIVE procedure for {operation}. HUMAN_REVIEW.", checks=checks)
    checks.append(("procedure", True, f"Procedure {proc.procedure_id} {proc.version} ACTIVE for {operation}."))
    # 2. Skill exists + role holds it + skill allows operation
    ok, msg = roles_skills_reg.can_role_do_operation(role_id, operation, proc.required_skill_id) if roles_skills_reg else (False, "No roles registry")
    checks.append(("skill_role", ok, msg))
    if not ok:
        return OperationValidation(operation=operation, passed=False, reason=msg, checks=checks, procedure_id=proc.procedure_id, skill_id=proc.required_skill_id)
    # 3. Tools for each step exist + ACTIVE + allowed for jurisdiction
    tool_ids = [s.tool_id for s in proc.steps if s.tool_id]
    for tid in tool_ids:
        ok2, msg2 = tools_reg.check_tool(tid, jurisdiction=jurisdiction) if tools_reg else (False, "No tools registry")
        checks.append((f"tool:{tid}", ok2, msg2))
        if not ok2:
            return OperationValidation(operation=operation, passed=False, reason=msg2, checks=checks, procedure_id=proc.procedure_id, skill_id=proc.required_skill_id, tool_ids=tool_ids)
    return OperationValidation(operation=operation, passed=True,
        reason=f"Operation {operation} validated: procedure {proc.procedure_id} + skill {proc.required_skill_id} + role {role_id} + tools {tool_ids or 'none'}.",
        checks=checks, procedure_id=proc.procedure_id, skill_id=proc.required_skill_id, tool_ids=tool_ids)
```

---

## Test — All Three Registries Together

```python
# test_registries.py
from src.registry.operations import seed_operations_registry
from src.registry.roles_skills import seed_roles_skills_registry
from src.registry.tools import seed_tools_registry
from src.registry.validate_operation import validate_operation

ops_reg = seed_operations_registry()
roles_reg = seed_roles_skills_registry()
tools_reg = seed_tools_registry()

# Approve seed procedures (they start CANDIDATE)
for proc in ops_reg.procedures:
    ok, msg = ops_reg.approve(proc.procedure_id, "U-201", "U-202", "Seed procedure reviewed. Steps + skill + evidence correct.")
    print(f"Approve {proc.procedure_id}: {ok} — {msg}")

print("\n--- Validate Operations ---")
cases = [
    ("PRESERVE", "REVIEWER", "EU"),
    ("PRESERVE", "VIEWER", "EU"),   # VIEWER has no skills -> DENY
    ("VERIFY", "REVIEWER", "EU"),   # REVIEWER has VERIFY -> ALLOW
    ("ESCALATE", "REVIEWER", "EU"), # REVIEWER does NOT have ESCALATE skill -> DENY
    ("ESCALATE", "APPROVER", "EU"), # APPROVER has ESCALATE -> ALLOW
    ("SUPPORT", "AUDITOR", "EU"),   # AUDITOR only has AUDIT -> DENY
    ("SAFETY", "APPROVER", "EU"),   # APPROVER has SAFETY -> ALLOW
    ("UNKNOWN_OP", "APPROVER", "EU"), # No procedure -> DENY
]
for op, role, juris in cases:
    v = validate_operation(op, role, jurisdiction=juris, operations_reg=ops_reg, roles_skills_reg=roles_reg, tools_reg=tools_reg)
    print(f"{op:15} role={role:10} -> {'PASS' if v.passed else 'FAIL'} — {v.reason}")
    for name, ok, msg in v.checks:
        print(f"    [{name}] {'OK' if ok else 'FAIL'} {msg}")

print("\n--- Tools ---")
for tid, juris, pii in [("TOOL-HASH-SHA256", "EU", False), ("TOOL-LLM-EXTRACTOR", "EU", False), ("TOOL-UNKNOWN", "EU", False), ("TOOL-HASH-SHA256", "RU", False)]:
    ok, msg = tools_reg.check_tool(tid, jurisdiction=juris, handles_pii=pii)
    print(f"Tool {tid} juris={juris} -> {'ALLOW' if ok else 'DENY'} — {msg}")

print("\n--- Retire a tool, then operation using it fails ---")
ok, msg = tools_reg.retire("TOOL-HASH-SHA256", "U-201", "Hash tool superseded by new version.")
print(f"Retire TOOL-HASH-SHA256: {ok} — {msg}")
v = validate_operation("PRESERVE", "REVIEWER", jurisdiction="EU", operations_reg=ops_reg, roles_skills_reg=roles_reg, tools_reg=tools_reg)
print(f"PRESERVE after tool retire: {'PASS' if v.passed else 'FAIL'} — {v.reason}")
```

---

## FastAPI — Three Registries (Add to `src/api/policies.py` pattern)

```python
# src/api/registries.py — sketch, same pattern as policies.py
# GET  /registries/operations — list procedures, filter by operation / status
# GET  /registries/operations/{procedure_id}
# POST /registries/operations — register procedure (ADMIN, CANDIDATE)
# POST /registries/operations/{id}/approve — 2 approvers, not creator
# POST /registries/operations/{id}/retire
# GET  /registries/roles — list roles + skills they hold
# GET  /registries/skills — list skills
# POST /registries/skills — register skill (ADMIN)
# GET  /registries/tools — list tools, filter by status / kind / jurisdiction
# POST /registries/tools — register tool (ADMIN, CANDIDATE)
# POST /registries/tools/{id}/approve — 2 approvers, reason must answer: what data? where does it go?
# POST /registries/validate-operation — {operation, role_id, jurisdiction} -> validate_operation()
#   Returns: passed, reason, checks (procedure / skill_role / tool:*), procedure_id, skill_id, tool_ids
```

---

## What This Gives You

| Before | After |
| --- | --- |
| Policy says "PRESERVE" — no one knows what that means | `PROC-PRESERVE-001` — 4 steps, evidence = hash + copy, skill = SKILL-PRESERVE, tool = TOOL-HASH-SHA256 |
| Policy says "VERIFY" — anyone can do it? | No — `VERIFY` needs `SKILL-VERIFY`, held by REVIEWER+ only. VIEWER / AUDITOR cannot. |
| Tool used with no check | Every tool checked: ACTIVE? Jurisdiction allowed? Handles PII? Sends data outside? |
| Procedure / skill / tool retired silently | Retire keeps for audit. Operations using retired tool / procedure **fail validation** — they don't silently run with old tool. |
| Unknown operation | No ACTIVE procedure = HUMAN_REVIEW, never AUTO. |

**Four registries, one rule: Policy → Operation → Procedure → Skill → Role → Tool. If any link is missing, retired, or not approved, the operation does not run.**

---

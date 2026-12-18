---

## Playbook Composition — The Idea

```
Playbook = Primitives + Rules + Context

Primitives (atomic, reusable, safe):
  PRESERVE, PAUSE, VERIFY, DOCUMENT, ISOLATE, NOTIFY, SAFETY, ESCALATE, DO_NOT_ENGAGE

Rules (when to use which):
  Tactic (RECON / EXECUTION / EVASION ...) + Escalation (LOG / DOCUMENT / REVIEW / ESCALATE / SAFETY_FIRST)
    + Context (minor? remote? in-person? evidence at risk?)

Context (what changes the playbook):
  safety_now, threat_imminent, evidence_at_risk, contact_channel, who_is_present, jurisdiction

Compose:
  playbook = select_primitives(tactic, escalation, context)
                          + order them (safety first, preserve before verify, document before notify)
                          + fill templates (who to notify, what to preserve, what verbatim to save)
                          + attach do-not list (what NOT to do for this tactic)
```

**Same primitive, different playbook.** `PRESERVE` in RECON = save probing messages. `PRESERVE` in EVASION = save before deletion + hash + independent copy. Same primitive, different instructions.

---

## File: `src/behavioral/playbook.py` — Primitives + Composition Engine

```python
# src/behavioral/playbook.py
# Generalized Playbook Composition: Primitives + Tactic + Escalation + Context -> Playbook
# DEFENSIVE ONLY. No instructions for carrying out deception / violence.

from dataclasses import dataclass, field
from enum import Enum
from src.behavioral.ttp import MitreTactic
from src.behavioral.escalation import EscalationLevel

# --- 1. Primitives — atomic defensive actions ---

class Primitive(str, Enum):
    SAFETY = "SAFETY"                # Ensure safety NOW
    PAUSE = "PAUSE"                  # Do not act under urgency / pressure
    PRESERVE = "PRESERVE"            # Save original, hash, independent copy, do not edit
    DOCUMENT = "DOCUMENT"            # Write field note: timestamp + verbatim + observer + where
    VERIFY = "VERIFY"                # Verify via INDEPENDENT channel, not via actor
    ISOLATE = "ISOLATE"              # Limit access / disclosure, do not share codes / schedule
    NOTIFY = "NOTIFY"                # Notify trusted contact / supervisor / safety contact (human decides who)
    ESCALATE = "ESCALATE"            # Escalate per decision tree, create incident report
    DO_NOT_ENGAGE = "DO_NOT_ENGAGE"  # Do not debate / confront / reply to test threat
    SUPPORT = "SUPPORT"              # Support target: listen, believe, do not blame, offer resources via human

@dataclass
class PrimitiveStep:
    primitive: Primitive
    order: int  # execution order — safety first, preserve before verify
    title: str
    instruction: str  # plain language, what to do
    do_not: str = ""  # what NOT to do for this step
    evidence: str = ""  # what evidence this step produces
    requires_human: bool = False
    deadline: str = ""  # NOW / SAME_DAY / 24H / NONE

# --- 2. Primitive definitions — one definition, reused everywhere ---

PRIMITIVE_DEFS: dict[Primitive, dict] = {
    Primitive.SAFETY: {
        "title": "Safety first",
        "instruction": "If anyone is unsafe now, get to safety. Leave, go to safe place, call for help via human. Do not stay to collect evidence if unsafe.",
        "do_not": "Do NOT stay to document if unsafe. Do NOT confront if unsafe.",
        "evidence": "Safety action + timestamp + where you went",
        "requires_human": True, "deadline": "NOW",
    },
    Primitive.PAUSE: {
        "title": "Pause — do not act under urgency",
        "instruction": "Do not send money, share codes, sign, agree, or meet under urgency / pressure. Pause. Urgency is a tactic — slowing down defeats it.",
        "do_not": "Do NOT act to 'stop' urgency. Do NOT reply 'ok' to a pressured request.",
        "evidence": "Paused request + timestamp + verbatim of pressured request",
        "requires_human": False, "deadline": "NOW",
    },
    Primitive.PRESERVE: {
        "title": "Preserve original evidence",
        "instruction": "Save original as-is. Screenshot / export / download. Hash it (SHA256). Keep independent copy (not only on actor's device). Do not edit original.",
        "do_not": "Do NOT edit, crop, or delete original. Do NOT rely on memory — save verbatim.",
        "evidence": "Original + hash + ref + custodian",
        "requires_human": False, "deadline": "NOW",
    },
    Primitive.DOCUMENT: {
        "title": "Document now",
        "instruction": "Write field note: exact time, exact words in quotes, who was present, where, device, badge if any. Verbatim first, summary second.",
        "do_not": "Do NOT paraphrase threats. Do NOT write from memory later — write now.",
        "evidence": "Field note (timestamp + verbatim + observer)",
        "requires_human": False, "deadline": "NOW",
    },
    Primitive.VERIFY: {
        "title": "Verify via independent channel",
        "instruction": "Verify identity / claim / request via a channel the actor does NOT control. Call known number, not number in message. Check with trusted contact directly.",
        "do_not": "Do NOT verify by asking the actor ('are you really X?'). Do NOT click link / call number in suspicious message.",
        "evidence": "Verification attempt + channel + result",
        "requires_human": True, "deadline": "SAME_DAY",
    },
    Primitive.ISOLATE: {
        "title": "Limit access / disclosure",
        "instruction": "Do not share schedule, codes, passwords, finances, location, or who you trust. Limit what actor can access. Change codes if shared.",
        "do_not": "Do NOT share codes / passwords to 'prove' trust. Do NOT share schedule to 'reassure'.",
        "evidence": "What was NOT shared + codes changed (if any)",
        "requires_human": False, "deadline": "NOW",
    },
    Primitive.NOTIFY: {
        "title": "Notify trusted contact",
        "instruction": "Tell a trusted person / supervisor / safety contact (human decides who) what happened, with verbatim + timestamp. Do not carry this alone.",
        "do_not": "Do NOT notify via actor's channel. Do NOT notify actor's friends if they may be involved.",
        "evidence": "Who notified + when + what shared",
        "requires_human": True, "deadline": "SAME_DAY",
    },
    Primitive.ESCALATE: {
        "title": "Escalate per decision tree",
        "instruction": "Run escalation tree. If REVIEW / ESCALATE / SAFETY_FIRST, create incident report, log custody, hand to human reviewer. Do not decide alone for high levels.",
        "do_not": "Do NOT downgrade escalation because 'it was just words'. Human judges credibility.",
        "evidence": "Incident report + escalation decision + custody log",
        "requires_human": True, "deadline": "SAME_DAY",
    },
    Primitive.DO_NOT_ENGAGE: {
        "title": "Do not engage / debate",
        "instruction": "Do not debate, explain, or reply to test a threat / manipulation. Engagement gives more data to actor and risks escalation. Document, preserve, escalate.",
        "do_not": "Do NOT reply to threat to see if it's real. Do NOT argue about what happened.",
        "evidence": "No reply sent + reason",
        "requires_human": False, "deadline": "NOW",
    },
    Primitive.SUPPORT: {
        "title": "Support target",
        "instruction": "Listen, believe, do not blame. Offer resources via human (safety, legal, counseling — human provides, system does not prescribe). Let target decide next steps.",
        "do_not": "Do NOT blame target. Do NOT say 'you should have known'. Do NOT prescribe legal / medical advice.",
        "evidence": "Support offered + target's decision",
        "requires_human": True, "deadline": "SAME_DAY",
    },
}

# --- 3. Tactic -> Primitives (base playbook per tactic) ---

# Order matters: list is in execution order for that tactic
TACTIC_PLAYBOOK: dict[MitreTactic, list[Primitive]] = {
    MitreTactic.RECON: [Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.ISOLATE, Primitive.VERIFY],
    MitreTactic.RESOURCE_DEV: [Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.VERIFY, Primitive.DO_NOT_ENGAGE],
    MitreTactic.INITIAL_ACCESS: [Primitive.PAUSE, Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.VERIFY, Primitive.DO_NOT_ENGAGE],
    MitreTactic.EXECUTION: [Primitive.PAUSE, Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.VERIFY, Primitive.DO_NOT_ENGAGE, Primitive.NOTIFY],
    MitreTactic.PERSISTENCE: [Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.DO_NOT_ENGAGE, Primitive.NOTIFY, Primitive.ESCALATE],
    MitreTactic.PRIV_ESC: [Primitive.PAUSE, Primitive.ISOLATE, Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.VERIFY, Primitive.NOTIFY],
    MitreTactic.DEFENSE_EVASION: [Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.DO_NOT_ENGAGE, Primitive.VERIFY, Primitive.NOTIFY],
    MitreTactic.CRED_ACCESS: [Primitive.PAUSE, Primitive.ISOLATE, Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.VERIFY, Primitive.NOTIFY],
    MitreTactic.DISCOVERY: [Primitive.ISOLATE, Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.DO_NOT_ENGAGE],
    MitreTactic.LATERAL: [Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.NOTIFY, Primitive.VERIFY, Primitive.DO_NOT_ENGAGE],
    MitreTactic.COLLECTION: [Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.ISOLATE, Primitive.NOTIFY],
    MitreTactic.EXFIL_IMPACT: [Primitive.SAFETY, Primitive.PRESERVE, Primitive.DOCUMENT, Primitive.NOTIFY, Primitive.ESCALATE, Primitive.SUPPORT],
}

# --- 4. Escalation -> Primitives to ADD (escalation augments, not replaces) ---

ESCALATION_ADD: dict[EscalationLevel, list[Primitive]] = {
    EscalationLevel.LOG_ONLY: [],
    EscalationLevel.DOCUMENT: [Primitive.DOCUMENT, Primitive.PRESERVE],
    EscalationLevel.REVIEW: [Primitive.NOTIFY, Primitive.ESCALATE, Primitive.SUPPORT],
    EscalationLevel.ESCALATE: [Primitive.NOTIFY, Primitive.ESCALATE, Primitive.SUPPORT, Primitive.SAFETY],
    EscalationLevel.ESCALATE_IMMEDIATE: [Primitive.SAFETY, Primitive.NOTIFY, Primitive.ESCALATE, Primitive.SUPPORT],
    EscalationLevel.SAFETY_FIRST: [Primitive.SAFETY, Primitive.NOTIFY, Primitive.ESCALATE, Primitive.SUPPORT],
}

# --- 5. Context modifiers — what changes the playbook ---

@dataclass
class PlaybookContext:
    # Who / where / how
    is_minor_involved: bool = False
    is_remote: bool = False  # remote vs in-person
    is_in_person: bool = False
    evidence_at_risk: bool = False  # messages may be deleted, actor may delete
    contact_channel: str = ""  # "message" / "in_person" / "phone" / "email"
    actor_has_access: bool = False  # actor has access to home / accounts / child?
    target_isolated: bool = False  # target has no trusted contacts nearby?
    jurisdiction: str = ""
    # What to fill in templates
    notify_who: str = ""  # filled by human, not system
    safety_contact: str = ""

@dataclass
class ComposedPlaybook:
    playbook_id: str
    tactics: list[MitreTactic] = field(default_factory=list)
    escalation: EscalationLevel = EscalationLevel.LOG_ONLY
    steps: list[PrimitiveStep] = field(default_factory=list)
    do_not_list: list[str] = field(default_factory=list)
    context_notes: list[str] = field(default_factory=list)
    # Trace: why each step was included
    trace: list[str] = field(default_factory=list)

def compose_playbook(
    tactics: list[MitreTactic],
    escalation: EscalationLevel,
    context: PlaybookContext | None = None,
    playbook_id: str = "",
) -> ComposedPlaybook:
    context = context or PlaybookContext()
    # 1. Collect primitives from tactics (union, keep first occurrence order)
    ordered_primitives: list[Primitive] = []
    trace: list[str] = []
    for tactic in tactics:
        for p in TACTIC_PLAYBOOK.get(tactic, []):
            if p not in ordered_primitives:
                ordered_primitives.append(p)
                trace.append(f"{p.value} from tactic {tactic.value}")
    # 2. Add escalation primitives (escalation augments)
    for p in ESCALATION_ADD.get(escalation, []):
        if p not in ordered_primitives:
            ordered_primitives.append(p)
            trace.append(f"{p.value} from escalation {escalation.value}")
        else:
            trace.append(f"{p.value} already present, escalation {escalation.value} confirms it")
    # 3. Context modifiers — add / reorder / annotate
    context_notes: list[str] = []
    # Safety always first if present
    if Primitive.SAFETY in ordered_primitives:
        ordered_primitives.remove(Primitive.SAFETY)
        ordered_primitives.insert(0, Primitive.SAFETY)
        trace.append("SAFETY moved to first — safety beats everything")
    # Evidence at risk -> PRESERVE moves up (right after SAFETY)
    if context.evidence_at_risk and Primitive.PRESERVE in ordered_primitives:
        ordered_primitives.remove(Primitive.PRESERVE)
        insert_at = 1 if Primitive.SAFETY in ordered_primitives else 0
        ordered_primitives.insert(insert_at, Primitive.PRESERVE)
        trace.append("PRESERVE moved up — evidence at risk (may be deleted)")
        context_notes.append("Evidence at risk: preserve NOW before it can be deleted. Hash + independent copy.")
    # Minor involved -> SUPPORT + NOTIFY become mandatory, VERIFY via trusted adult
    if context.is_minor_involved:
        for p in (Primitive.SUPPORT, Primitive.NOTIFY, Primitive.ESCALATE):
            if p not in ordered_primitives:
                ordered_primitives.append(p)
                trace.append(f"{p.value} added — minor involved")
        context_notes.append("Minor involved: human reviewer + trusted adult required. Do not interview minor alone. System does not prescribe legal/medical steps.")
    # Actor has access -> ISOLATE becomes mandatory
    if context.actor_has_access and Primitive.ISOLATE not in ordered_primitives:
        ordered_primitives.append(Primitive.ISOLATE)
        trace.append("ISOLATE added — actor has access to home/accounts/child")
        context_notes.append("Actor has access: limit access NOW. Change codes if shared. Human decides access changes.")
    # Target isolated -> NOTIFY + SUPPORT become mandatory
    if context.target_isolated:
        for p in (Primitive.NOTIFY, Primitive.SUPPORT):
            if p not in ordered_primitives:
                ordered_primitives.append(p)
                trace.append(f"{p.value} added — target isolated")
        context_notes.append("Target isolated: do not leave target alone with this. Notify trusted contact (human decides who).")
    # Remote vs in-person
    if context.is_remote:
        context_notes.append("Remote: verify via independent channel is critical — do not trust channel actor controls.")
    if context.is_in_person:
        context_notes.append("In-person: safety + witness matter. Do not meet alone if pretext unverified. Bring witness if safe.")
    # 4. Build steps with order + definitions
    steps: list[PrimitiveStep] = []
    for i, p in enumerate(ordered_primitives, start=1):
        d = PRIMITIVE_DEFS[p]
        # Tactic-specific instruction tweak — same primitive, different wording per tactic
        instruction = d["instruction"]
        if p == Primitive.PRESERVE and MitreTactic.DEFENSE_EVASION in tactics:
            instruction = "Save BEFORE deletion. Screenshot + export + hash + independent copy NOW. Actor may delete messages / deny event. Original + hash is your proof."
        if p == Primitive.VERIFY and MitreTactic.EXECUTION in tactics:
            instruction = "Verify the pressured request via independent channel BEFORE acting. Call known number, not number in message. If request is 'send money / share code / sign now', pause + verify + do not act."
        if p == Primitive.PAUSE and MitreTactic.EXECUTION in tactics:
            instruction = "PAUSE the pressured action. Do not send, share, sign, or meet under urgency. Urgency is the tactic. Slowing down defeats it."
        steps.append(PrimitiveStep(
            primitive=p, order=i, title=d["title"], instruction=instruction,
            do_not=d["do_not"], evidence=d["evidence"],
            requires_human=d["requires_human"], deadline=d["deadline"],
        ))
    # 5. Do-not list — union of all steps' do-not + tactic-specific
    do_not_list = [s.do_not for s in steps if s.do_not]
    if MitreTactic.DEFENSE_EVASION in tactics:
        do_not_list.append("Do NOT argue about what happened — document, preserve, escalate. Arguing gives actor more to deny.")
    if MitreTactic.EXECUTION in tactics:
        do_not_list.append("Do NOT act to 'make urgency go away'. Acting under urgency is the goal of the tactic.")
    return ComposedPlaybook(
        playbook_id=playbook_id or f"PB-{escalation.value}-{'+'.join(t.value for t in tactics) or 'NONE'}",
        tactics=tactics, escalation=escalation, steps=steps,
        do_not_list=do_not_list, context_notes=context_notes, trace=trace,
    )

# --- 6. Render — plain language, no codes ---

def render_playbook(pb: ComposedPlaybook) -> str:
    lines = [f"Playbook: {pb.playbook_id}", f"Escalation: {pb.escalation.value}",
             f"Tactics: {', '.join(t.value for t in pb.tactics) or 'None'}", ""]
    if pb.context_notes:
        lines.append("Context:")
        for n in pb.context_notes:
            lines.append(f"  - {n}")
        lines.append("")
    lines.append("Steps (in order):")
    for s in pb.steps:
        lines.append(f"  {s.order}. {s.title} [{s.deadline}] {'(human)' if s.requires_human else ''}")
        lines.append(f"     Do: {s.instruction}")
        lines.append(f"     Do NOT: {s.do_not}")
        lines.append(f"     Evidence: {s.evidence}")
    if pb.do_not_list:
        lines.append("")
        lines.append("Do NOT (overall):")
        for d in pb.do_not_list:
            lines.append(f"  - {d}")
    return "\n".join(lines)
```

---

## Test — Compose for 4 Very Different Cases

```python
# test_playbook.py
from src.behavioral.playbook import compose_playbook, render_playbook, PlaybookContext
from src.behavioral.ttp import MitreTactic
from src.behavioral.escalation import EscalationLevel

# Case 1: RECON only, LOG_ONLY — light playbook, no escalation
pb1 = compose_playbook([MitreTactic.RECON], EscalationLevel.LOG_ONLY, PlaybookContext())
print("=== Case 1: RECON + LOG_ONLY ===")
print(render_playbook(pb1))

# Case 2: EXECUTION + EVASION, ESCALATE — heavy, pause + preserve + verify + notify + escalate
pb2 = compose_playbook([MitreTactic.EXECUTION, MitreTactic.DEFENSE_EVASION], EscalationLevel.ESCALATE,
    PlaybookContext(evidence_at_risk=True, actor_has_access=True))
print("\n=== Case 2: EXECUTION+EVASION + ESCALATE, evidence at risk, actor has access ===")
print(render_playbook(pb2))

# Case 3: IMPACT, SAFETY_FIRST, minor + isolated — safety first, support + notify mandatory
pb3 = compose_playbook([MitreTactic.EXFIL_IMPACT], EscalationLevel.SAFETY_FIRST,
    PlaybookContext(is_minor_involved=True, target_isolated=True, is_in_person=True))
print("\n=== Case 3: IMPACT + SAFETY_FIRST, minor + isolated ===")
print(render_playbook(pb3))

# Case 4: PERSISTENCE x3, REVIEW — document + do-not-engage + notify + escalate
pb4 = compose_playbook([MitreTactic.PERSISTENCE], EscalationLevel.REVIEW,
    PlaybookContext(contact_channel="message", is_remote=True))
print("\n=== Case 4: PERSISTENCE + REVIEW, remote ===")
print(render_playbook(pb4))

# Trace check — prove composition is not hardcoded
print("\n=== Trace for Case 2 ===")
for t in pb2.trace:
    print(f"  {t}")
```

Expected shape:

```
Case 1: 4 steps — PRESERVE, DOCUMENT, ISOLATE, VERIFY. No SAFETY, no ESCALATE, no NOTIFY.
Case 2: SAFETY? No (escalation ESCALATE adds SAFETY) -> SAFETY first, then PRESERVE (moved up, evidence at risk),
        PAUSE, DOCUMENT, VERIFY (execution wording), DO_NOT_ENGAGE, NOTIFY, ESCALATE, ISOLATE (actor has access)
Case 3: SAFETY first, PRESERVE, DOCUMENT, NOTIFY, ESCALATE, SUPPORT + context notes for minor + isolated
Case 4: PRESERVE, DOCUMENT, DO_NOT_ENGAGE, NOTIFY, ESCALATE + remote note
```

---

## Wire It Into the Full Pipeline

```
Field Note
  → TTP Mapping (ttp.py)
  → Detection (detection.py: sequence?)
  → Escalation (escalation.py: LOG / DOCUMENT / REVIEW / ESCALATE / SAFETY_FIRST)
  → Playbook Composition (playbook.py: tactics + escalation + context -> steps)
  → Incident Report (field_protocol.py: report + playbook attached)
  → Custody (governance/custody.py: who got playbook, who acted, badge, hash)
```

```python
# compose_from_pipeline.py
from src.behavioral.playbook import compose_playbook, PlaybookContext, render_playbook
from src.behavioral.escalation import EscalationLevel

def playbook_for_case(tactics, escalation_level: EscalationLevel, context: PlaybookContext, case_id: str = ""):
    pb = compose_playbook(tactics, escalation_level, context, playbook_id=f"PB-{case_id or 'CASE'}")
    # Attach playbook to incident report — caller does this
    return pb, render_playbook(pb)
```

---

## Why Generalized Beats 12 Separate Playbooks

| 12 separate playbooks | Generalized composition |
| --- | --- |
| Change `PRESERVE` wording → edit 12 files | Change `PRIMITIVE_DEFS[PRESERVE]` → all playbooks update |
| New tactic → write new playbook from scratch | New tactic → add one row to `TACTIC_PLAYBOOK` |
| New escalation level → rewrite all playbooks | New level → add one row to `ESCALATION_ADD` |
| New context (minor, remote) → edit every playbook | New context → add one modifier in `compose_playbook` |
| Can't prove why a step is in playbook | `trace` lists: "PRESERVE from tactic EVASION + moved up because evidence at risk" |
| Playbook is a document, human must remember it | Playbook is code, rendered per case, logged in custody |

**One primitive, one definition, reused everywhere. Composition is the playbook.**

---

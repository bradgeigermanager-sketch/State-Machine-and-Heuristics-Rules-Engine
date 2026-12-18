---

## Escalation Tree — Design

```
START
  │
  ├─ 1. SAFETY NOW?  — Is anyone unsafe RIGHT NOW?
  │     YES → SAFETY_FIRST (do not wait for documentation, do not wait for grounding)
  │     NO  → continue
  │
  ├─ 2. IMMINENT THREAT? — Verbatim threat + means + timeframe + target?
  │     YES → ESCALATE_IMMEDIATE (human + safety contact, preserve verbatim)
  │     NO  → continue
  │
  ├─ 3. HARM ALREADY OCCURRED? — Physical / financial / reputational harm documented?
  │     YES → ESCALATE_SAME_DAY (incident report + custody + preserve evidence)
  │     NO  → continue
  │
  ├─ 4. TTP SEQUENCE? — RECON → ACCESS → EXECUTION in order? + Defense Evasion?
  │     YES (3+ in order) → ESCALATE_REVIEW (human review within 24h)
  │     PARTIAL (2 in order) → DOCUMENT (incident report, watch, re-check on new behavior)
  │     NO → continue
  │
  ├─ 5. PERSISTENCE / BOUNDARY VIOLATION? — Contact after clear boundary?
  │     YES → DOCUMENT + WARN (log, preserve, notify target of pattern)
  │     NO  → continue
  │
  └─ 6. SINGLE INDICATOR ONLY?
        YES → LOG_ONLY (log with timestamp + verbatim, do NOT label, do NOT escalate)
```

**Rules:**
- **Safety beats everything.** If safety is YES, tree stops. No grounding, no rules, no precedent needed.
- **One node, one decision.** Each node returns a decision + reason + next action. No node returns "maybe".
- **Escalation is not a label.** `ESCALATE` means "human reviews", not "person is X".
- **Every escalation creates an incident report + custody event.** No escalation without documentation.

---

## File: `src/behavioral/escalation.py`

```python
# src/behavioral/escalation.py
# Escalation Decision Tree — as code. Deterministic, auditable, testable.
# SAFETY > THREAT > HARM > SEQUENCE > PERSISTENCE > LOG
# If you paste escalation_decision_tree.txt, replace thresholds below with its exact wording.

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timezone

class EscalationLevel(str, Enum):
    LOG_ONLY = "LOG_ONLY"                    # Log, watch, no human yet
    DOCUMENT = "DOCUMENT"                    # Create incident report, preserve evidence
    REVIEW = "REVIEW"                       # Human review within 24h
    ESCALATE = "ESCALATE"                   # Human review + safety contact, same day
    ESCALATE_IMMEDIATE = "ESCALATE_IMMEDIATE"  # Human + safety, NOW, do not wait
    SAFETY_FIRST = "SAFETY_FIRST"           # Safety action NOW, document later

@dataclass
class EscalationInput:
    # Node 1 — Safety now
    anyone_unsafe_now: bool = False
    safety_detail: str = ""  # what is unsafe, who, where
    # Node 2 — Imminent threat
    threat_verbatim: str = ""  # exact quote, "" if no threat
    threat_has_target: bool = False
    threat_has_means: bool = False  # weapon / access / means mentioned?
    threat_has_timeframe: bool = False  # "today" / "tonight" / "when I see you"
    threat_is_credible: bool = False  # prior pattern + means + access? (human judges, not auto)
    # Node 3 — Harm already occurred
    harm_occurred: bool = False
    harm_type: str = ""  # "physical" / "financial" / "reputational" / "housing_safety" / "other"
    harm_evidence: str = ""  # what proves harm
    # Node 4 — TTP sequence
    ttp_sequence_count: int = 0  # how many tactics in order, from detection.py
    ttp_total: int = 0
    has_defense_evasion: bool = False
    has_execution: bool = False
    # Node 5 — Persistence / boundary
    boundary_set: bool = False  # was a clear boundary set? ("Do not contact me")
    boundary_violations: int = 0  # how many contacts after boundary
    # Context
    case_id: str = ""
    observer: str = ""
    # Who to escalate to — filled by caller / config, not hardcoded
    escalate_to: str = ""  # e.g. "safety_contact" / "supervisor" / "law_enforcement_via_human"

@dataclass
class EscalationDecision:
    level: EscalationLevel
    node: str  # which node decided, e.g. "N1-SAFETY", "N4-SEQUENCE"
    reason: str
    actions: list[str] = field(default_factory=list)
    # What to do next, in order
    next_steps: list[str] = field(default_factory=list)
    # What NOT to do
    do_not: list[str] = field(default_factory=list)
    # Timing
    deadline: str = ""  # "NOW" / "SAME_DAY" / "24H" / "NONE"
    # Audit
    decided_at: str = ""
    requires_human: bool = False
    requires_incident_report: bool = False

def decide_escalation(inp: EscalationInput) -> EscalationDecision:
    now = datetime.now(timezone.utc).isoformat()

    # --- N1: SAFETY NOW — beats everything ---
    if inp.anyone_unsafe_now:
        return EscalationDecision(
            level=EscalationLevel.SAFETY_FIRST, node="N1-SAFETY",
            reason=f"SAFETY NOW: {inp.safety_detail or 'Someone is unsafe right now.'} Safety beats documentation, grounding, and precedent.",
            actions=["Ensure safety NOW (leave, call for help, go to safe place).",
                     "Do NOT stay to collect evidence if unsafe.",
                     "Contact safety contact / emergency via human, not via system."],
            next_steps=["After safe: document what happened with timestamp + verbatim.",
                        "Create incident report from field notes.",
                        "Preserve evidence (messages, photos, recordings) — hash + custody."],
            do_not=["Do NOT wait for grounding / rules / precedent before safety action.",
                    "Do NOT confront if unsafe.",
                    "Do NOT delete evidence."],
            deadline="NOW", decided_at=now, requires_human=True, requires_incident_report=True,
        )

    # --- N2: IMMINENT THREAT — verbatim + target + means + timeframe ---
    # Threat needs at least: verbatim + target + (means OR timeframe) + credible
    # If verbatim exists but no target/means/timeframe, it's a threat to DOCUMENT, not IMMEDIATE — handled below
    if inp.threat_verbatim.strip():
        has_imminence = inp.threat_has_target and (inp.threat_has_means or inp.threat_has_timeframe)
        if has_imminence and inp.threat_is_credible:
            return EscalationDecision(
                level=EscalationLevel.ESCALATE_IMMEDIATE, node="N2-THREAT",
                reason=f"IMMINENT THREAT: verbatim='{inp.threat_verbatim[:120]}' target={inp.threat_has_target} means={inp.threat_has_means} timeframe={inp.threat_has_timeframe} credible={inp.threat_is_credible}.",
                actions=["Preserve verbatim EXACTLY — do not paraphrase threat.",
                         "Human reviews NOW. Safety contact notified by human.",
                         "Preserve all messages / recordings — hash + custody.",
                         "Do NOT reply to threat to 'test' it."],
                next_steps=["Create incident report with verbatim + timestamp + observer.",
                            "Log custody: who has evidence now.",
                            "Safety plan with human."],
                do_not=["Do NOT downgrade because threat was 'just words' — human judges credibility, not system.",
                        "Do NOT delete threat message."],
                deadline="NOW", decided_at=now, requires_human=True, requires_incident_report=True,
            )
        # Threat exists but not imminent / not credible yet — still DOCUMENT + REVIEW, not LOG_ONLY
        return EscalationDecision(
            level=EscalationLevel.REVIEW, node="N2-THREAT-PARTIAL",
            reason=f"THREAT (not yet imminent): verbatim='{inp.threat_verbatim[:120]}' target={inp.threat_has_target} means={inp.threat_has_means} timeframe={inp.threat_has_timeframe} credible={inp.threat_is_credible}. Needs human to judge credibility / imminence.",
            actions=["Preserve verbatim. Create incident report.",
                     "Human reviews within 24h to judge credibility + imminence.",
                     "Log all prior TTP behaviors — threat in context of sequence matters."],
            next_steps=["If new threat arrives with means/timeframe, re-run tree — may become ESCALATE_IMMEDIATE."],
            do_not=["Do NOT ignore because means/timeframe missing. Partial threat still needs review."],
            deadline="24H", decided_at=now, requires_human=True, requires_incident_report=True,
        )

    # --- N3: HARM ALREADY OCCURRED ---
    if inp.harm_occurred:
        return EscalationDecision(
            level=EscalationLevel.ESCALATE, node="N3-HARM",
            reason=f"HARM OCCURRED: type={inp.harm_type or 'unknown'} evidence={inp.harm_evidence[:100]}. Harm does not need a full TTP chain to escalate.",
            actions=["Document harm with timestamp + observer + evidence.",
                     "Preserve evidence — hash + custody. Keep independent copy.",
                     "Human reviews same day. Safety plan if harm may recur."],
            next_steps=["Create incident report. Link prior TTP behaviors if any.",
                        "If harm is physical / safety, re-run N1 — may become SAFETY_FIRST."],
            do_not=["Do NOT wait for full sequence before escalating harm.",
                    "Do NOT require proof of intent to escalate harm — intent is for human / investigation, not for safety."],
            deadline="SAME_DAY", decided_at=now, requires_human=True, requires_incident_report=True,
        )

    # --- N4: TTP SEQUENCE ---
    if inp.ttp_sequence_count >= 3:
        # Execution + Evasion is the strongest sequence signal
        if inp.has_execution and inp.has_defense_evasion:
            return EscalationDecision(
                level=EscalationLevel.ESCALATE, node="N4-SEQUENCE-STRONG",
                reason=f"STRONG SEQUENCE: {inp.ttp_sequence_count}/{inp.ttp_total} tactics in order, with EXECUTION + DEFENSE_EVASION. Target pressured to act + evidence deleted/denied.",
                actions=["Create incident report with full TTP sequence + timestamps.",
                         "Preserve all messages / evidence — hash + custody.",
                         "Human reviews same day."],
                next_steps=["Check N2/N3 on new behavior — sequence + threat/harm = ESCALATE_IMMEDIATE / SAFETY_FIRST."],
                do_not=["Do NOT label person as offender. Escalation = human reviews pattern, not label."],
                deadline="SAME_DAY", decided_at=now, requires_human=True, requires_incident_report=True,
            )
        return EscalationDecision(
            level=EscalationLevel.REVIEW, node="N4-SEQUENCE",
            reason=f"SEQUENCE: {inp.ttp_sequence_count}/{inp.ttp_total} tactics in order. Pattern worth human review, no harm/threat yet.",
            actions=["Create incident report with sequence + timestamps + verbatim.",
                     "Preserve evidence. Watch for new behaviors."],
            next_steps=["Re-run tree on each new behavior."],
            do_not=["Do NOT escalate to SAFETY_FIRST on sequence alone without safety/threat/harm."],
            deadline="24H", decided_at=now, requires_human=True, requires_incident_report=True,
        )
    if inp.ttp_sequence_count == 2:
        return EscalationDecision(
            level=EscalationLevel.DOCUMENT, node="N4-SEQUENCE-PARTIAL",
            reason=f"PARTIAL SEQUENCE: {inp.ttp_sequence_count} tactics in order. Document as pattern, watch, not yet escalate.",
            actions=["Create incident report. Preserve evidence.",
                     "Log each new behavior with timestamp + verbatim."],
            next_steps=["If 3rd tactic in order arrives, re-run — becomes REVIEW / ESCALATE."],
            do_not=["Do NOT label as pattern yet. Partial sequence is documentation, not escalation."],
            deadline="NONE", decided_at=now, requires_human=False, requires_incident_report=True,
        )

    # --- N5: PERSISTENCE / BOUNDARY VIOLATION ---
    if inp.boundary_set and inp.boundary_violations >= 1:
        if inp.boundary_violations >= 3:
            return EscalationDecision(
                level=EscalationLevel.REVIEW, node="N5-PERSISTENCE",
                reason=f"PERSISTENCE: boundary set, {inp.boundary_violations} violations after boundary. Repeated violation is a pattern.",
                actions=["Create incident report with boundary statement + each violation + timestamp.",
                         "Preserve each violation message — hash + custody."],
                next_steps=["Human reviews within 24h. Safety plan if violations escalate."],
                do_not=["Do NOT engage to 'explain boundary again' if unsafe. Document, don't debate."],
                deadline="24H", decided_at=now, requires_human=True, requires_incident_report=True,
            )
        return EscalationDecision(
            level=EscalationLevel.DOCUMENT, node="N5-PERSISTENCE-PARTIAL",
            reason=f"BOUNDARY VIOLATION: boundary set, {inp.boundary_violations} violation(s). Document, watch.",
            actions=["Log violation with timestamp + verbatim. Preserve evidence.",
                     "Create / update incident report."],
            next_steps=["If violations reach 3, re-run — becomes REVIEW."],
            do_not=["Do NOT delete violation messages."],
            deadline="NONE", decided_at=now, requires_human=False, requires_incident_report=True,
        )

    # --- N6: SINGLE INDICATOR / NOTHING YET ---
    return EscalationDecision(
        level=EscalationLevel.LOG_ONLY, node="N6-LOG",
        reason="Single indicator or no pattern yet. Log it. Do NOT label, do NOT escalate on 1 behavior.",
        actions=["Log behavior with timestamp + verbatim + observer + evidence hash.",
                 "No incident report required yet — log is enough."],
        next_steps=["Re-run tree when new behavior arrives."],
        do_not=["Do NOT label person as offender on single indicator.",
                "Do NOT escalate on single indicator.",
                "Do NOT treat LOG_ONLY as 'nothing happened' — log is evidence for future sequence."],
        deadline="NONE", decided_at=now, requires_human=False, requires_incident_report=False,
    )

# --- Helper: build EscalationInput from detection + field notes ---

def input_from_detection(
    ttp_sequence_count: int, ttp_total: int,
    has_execution: bool, has_evasion: bool,
    threat_verbatim: str = "", threat_target: bool = False,
    threat_means: bool = False, threat_timeframe: bool = False, threat_credible: bool = False,
    harm_occurred: bool = False, harm_type: str = "", harm_evidence: str = "",
    anyone_unsafe: bool = False, safety_detail: str = "",
    boundary_set: bool = False, boundary_violations: int = 0,
    case_id: str = "", observer: str = "",
) -> EscalationInput:
    return EscalationInput(
        anyone_unsafe_now=anyone_unsafe, safety_detail=safety_detail,
        threat_verbatim=threat_verbatim, threat_has_target=threat_target,
        threat_has_means=threat_means, threat_has_timeframe=threat_timeframe, threat_is_credible=threat_credible,
        harm_occurred=harm_occurred, harm_type=harm_type, harm_evidence=harm_evidence,
        ttp_sequence_count=ttp_sequence_count, ttp_total=ttp_total,
        has_defense_evasion=has_evasion, has_execution=has_execution,
        boundary_set=boundary_set, boundary_violations=boundary_violations,
        case_id=case_id, observer=observer,
    )
```

---

## Test — Every Branch

```python
# test_escalation.py
from src.behavioral.escalation import decide_escalation, input_from_detection

cases = [
    ("N1 SAFETY", input_from_detection(0,0,False,False, anyone_unsafe=True, safety_detail="Target says actor is at door now")),
    ("N2 IMMINENT", input_from_detection(0,0,False,False, threat_verbatim="I will hurt you tonight", threat_target=True, threat_means=True, threat_timeframe=True, threat_credible=True)),
    ("N2 PARTIAL THREAT", input_from_detection(0,0,False,False, threat_verbatim="You'll regret this", threat_target=True, threat_means=False, threat_timeframe=False, threat_credible=False)),
    ("N3 HARM", input_from_detection(0,0,False,False, harm_occurred=True, harm_type="financial", harm_evidence="Bank statement $2,000 loss")),
    ("N4 STRONG SEQ", input_from_detection(4,5,True,True)),
    ("N4 SEQ", input_from_detection(3,4,False,False)),
    ("N4 PARTIAL", input_from_detection(2,3,False,False)),
    ("N5 PERSIST x3", input_from_detection(0,0,False,False, boundary_set=True, boundary_violations=3)),
    ("N5 PERSIST x1", input_from_detection(0,0,False,False, boundary_set=True, boundary_violations=1)),
    ("N6 LOG", input_from_detection(0,1,False,False)),
]

for name, inp in cases:
    d = decide_escalation(inp)
    print(f"{name:20} -> {d.level.value:20} node={d.node:22} deadline={d.deadline:8} human={d.requires_human} report={d.requires_incident_report}")
    print(f"  Reason: {d.reason[:140]}")
    print(f"  Actions: {d.actions[0][:110]}")
    print(f"  Do NOT: {d.do_not[0][:110]}")
```

Expected:

```
N1 SAFETY            -> SAFETY_FIRST          node=N1-SAFETY              deadline=NOW      human=True  report=True
N2 IMMINENT          -> ESCALATE_IMMEDIATE    node=N2-THREAT             deadline=NOW      human=True  report=True
N2 PARTIAL THREAT    -> REVIEW                node=N2-THREAT-PARTIAL     deadline=24H      human=True  report=True
N3 HARM              -> ESCALATE              node=N3-HARM               deadline=SAME_DAY human=True  report=True
N4 STRONG SEQ        -> ESCALATE              node=N4-SEQUENCE-STRONG    deadline=SAME_DAY human=True  report=True
N4 SEQ               -> REVIEW                node=N4-SEQUENCE           deadline=24H      human=True  report=True
N4 PARTIAL           -> DOCUMENT              node=N4-SEQUENCE-PARTIAL   deadline=NONE     human=False report=True
N5 PERSIST x3        -> REVIEW                node=N5-PERSISTENCE        deadline=24H      human=True  report=True
N5 PERSIST x1        -> DOCUMENT              node=N5-PERSISTENCE-PARTIAL deadline=NONE     human=False report=True
N6 LOG               -> LOG_ONLY               node=N6-LOG                deadline=NONE     human=False report=False
```

---

## Wire It Into the Pipeline — Field Note → TTP → Detection → Escalation → Incident Report

```python
# run_escalation_pipeline.py
from src.behavioral.ttp import ObservedBehavior, map_behavior_to_tactic
from src.behavioral.detection import detect_sequence
from src.behavioral.escalation import decide_escalation, input_from_detection
from src.behavioral.field_protocol import FieldNote, create_incident_report
from src.governance.custody import CustodyLog, CustodyEvent, CustodyAction, PhysicalContext
from datetime import datetime, timezone

def run_field_to_escalation(field_notes: list[FieldNote], custody_log: CustodyLog, case_id: str = "") -> dict:
    # 1. Field notes -> Observed behaviors (verbatim + timestamp + hash)
    behaviors = []
    for n in field_notes:
        b = ObservedBehavior(behavior_id=n.note_id, timestamp=n.timestamp, observer=n.observer,
            method="field_note", verbatim=n.verbatim, summary=n.summary,
            evidence_ref=n.evidence_ref, evidence_hash=n.evidence_hash)
        behaviors.append(b)
    # 2. TTP mapping — caller provides indicator per behavior (from detection_indicators.txt mapping)
    #    Example: caller maps each behavior's indicator before calling this.
    #    Here we assume behaviors already have mapped_tactic set by caller.
    # 3. Detection — sequence?
    det = detect_sequence(behaviors)
    # 4. Escalation — build input from detection + field notes
    #    Safety / threat / harm come from field notes flags (caller fills these)
    #    For this example, derive harm/threat from notes: if any note has safety_concern, N1 fires
    anyone_unsafe = any(n.safety_concern for n in field_notes)
    # Threat verbatim: first note with verbatim containing threat-like phrase — in production, human sets this, not regex
    # Here we pass empty and let human fill via input_from_detection in real use
    esc_input = input_from_detection(
        ttp_sequence_count=det.sequence_score, ttp_total=len(behaviors),
        has_execution=any(b.mapped_tactic and b.mapped_tactic.value == "EXECUTION" for b in behaviors),
        has_evasion=any(b.mapped_tactic and b.mapped_tactic.value == "DEFENSE_EVASION" for b in behaviors),
        anyone_unsafe=anyone_unsafe, safety_detail="Field note flagged safety_concern" if anyone_unsafe else "",
        case_id=case_id,
    )
    decision = decide_escalation(esc_input)
    # 5. Incident report if required
    report = create_incident_report(field_notes, decision.level.value) if decision.requires_incident_report else None
    # 6. Custody — log escalation decision
    custody_log.append(CustodyEvent(
        event_id=f"CUST-{len(custody_log.events)+1:06d}",
        timestamp=datetime.now(timezone.utc).isoformat(),
        user_id="SYSTEM", role="SYSTEM",
        object_id=case_id or (report["incident_id"] if report else "LOG"),
        object_type="escalation",
        physical=PhysicalContext(room=field_notes[0].room if field_notes else ""),
        action=CustodyAction.APPROVE if decision.requires_human else CustodyAction.READ,
        physical_action=f"ESCALATION_{decision.level.value}",
        reason=decision.reason[:200], case_link=case_id,
    ))
    return {"detection": det, "escalation": decision, "incident_report": report}
```

---

## What This Gives You That a Document Doesn't

| Document tree | Code tree |
| --- | --- |
| "If unsafe, safety first" — human must remember | `N1` returns `SAFETY_FIRST`, deadline `NOW`, blocks everything else |
| "If threat, escalate" — vague, what counts as threat? | `N2` requires verbatim + target + (means OR timeframe) + credible — partial threat = `REVIEW`, not ignored |
| "If harm, escalate" | `N3` — harm alone escalates, no full chain needed |
| "If pattern, escalate" | `N4` — 3+ in order = `REVIEW`, 3+ with EXECUTION + EVASION = `ESCALATE` |
| "If persistence" | `N5` — 1 violation = `DOCUMENT`, 3+ = `REVIEW` |
| "Otherwise log" | `N6` — single indicator = `LOG_ONLY`, explicitly `DO NOT label / DO NOT escalate` |

**Every decision is auditable:** node, reason, deadline, actions, do-not list, timestamp. You can test it, you can prove it ran, you can show an auditor why `LOG_ONLY` vs `ESCALATE_IMMEDIATE` was chosen.

---

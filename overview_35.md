---

## The Core Idea: MITRE ATT&CK Tactics → Behavioral TTPs → Our Grounding

MITRE ATT&CK is a cyber framework: Recon → Resource Dev → Initial Access → Execution → Persistence → Privilege Escalation → Defense Evasion → Credential Access → Discovery → Lateral Movement → Collection → Exfiltration → Impact.

The translation layer in that repo is presumably: **same tactics, but the "system" being attacked is a person / relationship / organization, not a computer.**

| MITRE Tactic | Cyber example | Behavioral equivalent (defensive reading) |
| --- | --- | --- |
| **Reconnaissance** | Scan ports, gather OSINT | Asking probing questions, checking routines, testing boundaries, gathering personal info |
| **Resource Development** | Buy domains, create accounts | Building a false persona, creating pretext, recruiting helpers |
| **Initial Access** | Phishing | Gaining trust, entering a space / relationship under false pretext |
| **Execution** | Run malware | Getting target to take an action: send money, share info, meet, sign |
| **Persistence** | Backdoor, scheduled task | Staying in contact, creating dependency, repeated check-ins |
| **Privilege Escalation** | Exploit to admin | Moving from acquaintance → confidant → authority / gatekeeper |
| **Defense Evasion** | Delete logs, masquerade | Lying, gaslighting, deleting messages, isolating target from others who would check |
| **Credential Access** | Dump passwords | Extracting passwords, PINs, codes, secrets, access to accounts / home |
| **Discovery** | Enumerate network | Learning who target trusts, schedules, finances, vulnerabilities |
| **Lateral Movement** | Move to other hosts | Reaching target's family / coworkers / friends to influence target |
| **Collection** | Collect files | Collecting photos, messages, documents, recordings |
| **Exfiltration / Impact** | Steal data, encrypt | Financial loss, reputational harm, physical harm, loss of safety / housing / custody |

**This is not a diagnosis.** One indicator = nothing. A *sequence* + *timing* + *grounding* = a pattern worth documenting and escalating.

---

## File: `src/behavioral/ttp.py` — Behavioral TTP Layer

```python
# src/behavioral/ttp.py
# Behavioral TTP: Observed behavior -> MITRE tactic -> detection indicator -> defensive action
# DEFENSIVE ONLY. No instructions for carrying out deception / violence.
# Every TTP claim must be grounded in Observed, with evidence, timestamp, observer.

from dataclasses import dataclass, field
from enum import Enum

class MitreTactic(str, Enum):
    RECON = "RECON"
    RESOURCE_DEV = "RESOURCE_DEV"
    INITIAL_ACCESS = "INITIAL_ACCESS"
    EXECUTION = "EXECUTION"
    PERSISTENCE = "PERSISTENCE"
    PRIV_ESC = "PRIV_ESC"
    DEFENSE_EVASION = "DEFENSE_EVASION"
    CRED_ACCESS = "CRED_ACCESS"
    DISCOVERY = "DISCOVERY"
    LATERAL = "LATERAL"
    COLLECTION = "COLLECTION"
    EXFIL_IMPACT = "EXFIL_IMPACT"

# Tactic -> what to look for (detection indicators), what NOT to infer
TACTIC_INDICATORS: dict[MitreTactic, dict] = {
    MitreTactic.RECON: {
        "indicators": ["probing_questions_about_routine", "checking_schedule", "testing_boundary_then_retreating",
                       "gathering_personal_info_early", "monitoring_social_posts"],
        "do_not_infer": "One curious question is NOT recon. Pattern = repeated + targeted + timed before access attempt.",
        "defensive": "Log questions + timestamps. Do not disclose routine / schedule. Preserve messages.",
    },
    MitreTactic.RESOURCE_DEV: {
        "indicators": ["new_persona_or_account", "pretext_story_inconsistent", "recruiting_third_party_to_vouch"],
        "do_not_infer": "New account alone is NOT resource dev. Need inconsistency + pretext + timing.",
        "defensive": "Verify identity via independent channel. Save pretext messages verbatim.",
    },
    MitreTactic.INITIAL_ACCESS: {
        "indicators": ["entry_under_false_pretext", "urgency_to_meet_or_share", "trust_bypass_via_authority_claim"],
        "do_not_infer": "Meeting someone is NOT initial access. Need false pretext + evidence.",
        "defensive": "Do not meet alone if pretext unverified. Bring witness. Log pretext verbatim.",
    },
    MitreTactic.EXECUTION: {
        "indicators": ["target_asked_to_send_money", "target_asked_to_share_code", "target_asked_to_sign_or_agree_under_pressure"],
        "do_not_infer": "A request alone is NOT execution. Need pressure + timing + prior recon pattern.",
        "defensive": "Pause. Verify via independent channel. Do not act under urgency. Document request verbatim.",
    },
    MitreTactic.PERSISTENCE: {
        "indicators": ["repeated_contact_after_boundary", "creating_dependency", "reappearing_after_block"],
        "do_not_infer": "Contact after breakup is NOT persistence without boundary + repetition + dependency attempt.",
        "defensive": "Log every contact + timestamp. Preserve boundary statement + violations.",
    },
    MitreTactic.PRIV_ESC: {
        "indicators": ["moving_from_acquaintance_to_confidant_fast", "seeking_access_to_home_or_accounts", "positioning_as_gatekeeper"],
        "do_not_infer": "Becoming friends is NOT priv esc. Need speed + access-seeking + isolation.",
        "defensive": "Slow access. Require independent verification for home / account / child access.",
    },
    MitreTactic.DEFENSE_EVASION: {
        "indicators": ["deleting_messages", "contradicting_prior_statement", "isolating_target_from_checkers",
                       "shifting_blame_to_target", "denying_documented_event"],
        "do_not_infer": "One forgotten detail is NOT evasion. Need deletion + contradiction + isolation pattern.",
        "defensive": "Preserve originals before they can be deleted. Screenshot + hash + timestamp. Keep independent copy.",
    },
    MitreTactic.CRED_ACCESS: {
        "indicators": ["asking_for_password_or_pin", "asking_to_unlock_phone", "shoulder_surfing_codes"],
        "do_not_infer": "Asking to borrow phone is NOT cred access without code / password seeking.",
        "defensive": "Never share codes / passwords. Change codes if shared. Log request verbatim.",
    },
    MitreTactic.DISCOVERY: {
        "indicators": ["mapping_who_target_trusts", "asking_about_finances_or_vulnerabilities", "probing_for_fear_or_shame"],
        "do_not_infer": "Caring questions are NOT discovery. Need systematic mapping + use for leverage.",
        "defensive": "Limit disclosure. Note what was asked, when, and what was later used as leverage.",
    },
    MitreTactic.LATERAL: {
        "indicators": ["contacting_family_or_coworkers_about_target", "turning_others_against_target", "using_third_party_to_deliver_message"],
        "do_not_infer": "Talking to family is NOT lateral movement without influence attempt + timing.",
        "defensive": "Alert trusted contacts. Log third-party messages verbatim. Preserve chain.",
    },
    MitreTactic.COLLECTION: {
        "indicators": ["saving_photos_or_messages_without_consent", "recording_calls", "copying_documents"],
        "do_not_infer": "Saving a photo is NOT collection without non-consent + volume + later use.",
        "defensive": "Preserve evidence of collection. Note what was taken, when, how you learned.",
    },
    MitreTactic.EXFIL_IMPACT: {
        "indicators": ["financial_loss", "reputational_harm", "loss_of_housing_or_safety", "physical_harm_or_threat_of_harm", "loss_of_custody_or_access"],
        "do_not_infer": "Harm alone does not prove intent or TTP. Need prior TTP sequence + causation evidence.",
        "defensive": "Safety first. Document harm with timestamp + observer + evidence. Escalate per decision tree.",
    },
}

@dataclass
class ObservedBehavior:
    """One observed behavior — must be grounded, not inferred."""
    behavior_id: str
    timestamp: str
    observer: str  # who saw it — "target" / "witness" / "system"
    method: str  # "message" / "in_person" / "recording" / "document"
    verbatim: str = ""  # exact quote, if message / spoken — never paraphrase as fact
    summary: str = ""  # observer's summary, marked as summary, not verbatim
    evidence_ref: str = ""  # where original lives
    evidence_hash: str = ""
    # TTP mapping — filled by mapper, with confidence
    mapped_tactic: MitreTactic | None = None
    mapping_confidence: float = 0.0
    mapping_reason: str = ""

def map_behavior_to_tactic(behavior: ObservedBehavior, indicator: str) -> ObservedBehavior:
    """Map one observed behavior to ONE tactic, if indicator matches. No multi-tactic guessing."""
    for tactic, info in TACTIC_INDICATORS.items():
        if indicator in info["indicators"]:
            behavior.mapped_tactic = tactic
            behavior.mapping_confidence = 0.7  # single indicator = moderate, not high
            behavior.mapping_reason = f"Indicator '{indicator}' matches {tactic.value}. Single indicator only — needs sequence to raise confidence."
            return behavior
    behavior.mapping_reason = f"Indicator '{indicator}' matches no known TTP indicator. Do NOT force a mapping."
    return behavior
```

---

## File: `src/behavioral/detection.py` — Detection Indicators → Sequence → Escalation

```python
# src/behavioral/detection.py
# Detection: single indicator = log. Sequence = pattern. Pattern + harm/threat = escalate.
# NEVER escalate on a single indicator. NEVER label a person as "offender" on one behavior.

from dataclasses import dataclass, field
from src.behavioral.ttp import ObservedBehavior, MitreTactic

@dataclass
class DetectionResult:
    pattern_found: bool
    tactics_in_sequence: list[MitreTactic] = field(default_factory=list)
    sequence_score: int = 0  # how many tactics in order
    escalation: str = "LOG_ONLY"  # LOG_ONLY / DOCUMENT / REVIEW / ESCALATE / SAFETY_FIRST
    reason: str = ""
    warnings: list[str] = field(default_factory=list)

# Order matters: RECON before INITIAL_ACCESS before EXECUTION before IMPACT is a chain.
# Random order is NOT a chain.
TACTIC_ORDER = {
    MitreTactic.RECON: 1, MitreTactic.RESOURCE_DEV: 2, MitreTactic.INITIAL_ACCESS: 3,
    MitreTactic.EXECUTION: 4, MitreTactic.PERSISTENCE: 5, MitreTactic.PRIV_ESC: 6,
    MitreTactic.DEFENSE_EVASION: 7, MitreTactic.CRED_ACCESS: 8, MitreTactic.DISCOVERY: 9,
    MitreTactic.LATERAL: 10, MitreTactic.COLLECTION: 11, MitreTactic.EXFIL_IMPACT: 12,
}

def detect_sequence(behaviors: list[ObservedBehavior]) -> DetectionResult:
    # Sort by timestamp (caller should provide ISO timestamps — simplified here by list order)
    tactics = [b.mapped_tactic for b in behaviors if b.mapped_tactic]
    if len(tactics) < 2:
        return DetectionResult(pattern_found=False, tactics_in_sequence=tactics,
            reason="Single indicator only. Log it. Do NOT label as pattern. Do NOT escalate on 1 behavior.")
    # Check if tactics are in increasing order (chain) — at least 2 in order
    ordered = sorted(tactics, key=lambda t: TACTIC_ORDER.get(t, 99))
    # Count how many are in order in the observed sequence
    in_order = sum(1 for i in range(len(tactics)-1) if TACTIC_ORDER.get(tactics[i], 99) < TACTIC_ORDER.get(tactics[i+1], 99))
    has_impact = MitreTactic.EXFIL_IMPACT in tactics
    has_evasion = MitreTactic.DEFENSE_EVASION in tactics
    has_execution = MitreTactic.EXECUTION in tactics

    # Escalation rules — mirrors escalation_decision_tree.txt intent
    if has_impact:
        return DetectionResult(pattern_found=True, tactics_in_sequence=tactics, sequence_score=in_order+1,
            escalation="SAFETY_FIRST",
            reason="Impact / harm indicator present. Safety first. Document harm + preserve evidence + escalate immediately per SOP. Do not wait for full chain.",
            warnings=["Harm present — do not delay for more evidence."])
    if has_execution and has_evasion:
        return DetectionResult(pattern_found=True, tactics_in_sequence=tactics, sequence_score=in_order+1,
            escalation="ESCALATE",
            reason="Execution + Defense Evasion in sequence. Target was pressured to act + evidence was deleted / denied. Escalate for review.")
    if in_order >= 2 and len(tactics) >= 3:
        return DetectionResult(pattern_found=True, tactics_in_sequence=tactics, sequence_score=in_order+1,
            escalation="DOCUMENT",
            reason=f"Sequence of {len(tactics)} tactics in order ({in_order} in-order steps). Document as pattern, preserve evidence, review. Not yet escalate unless harm / threat appears.")
    return DetectionResult(pattern_found=False, tactics_in_sequence=tactics, sequence_score=in_order,
        escalation="LOG_ONLY",
        reason="Behaviors present but not in a clear chain. Log each with timestamp + verbatim. Re-check if new behaviors arrive.",
        warnings=["Do not label person as offender on unordered / single indicators."])

# --- Offender profiles: as PATTERN CHECKLISTS, not labels ---
# From offender_profile_* files: use them as "what to document", not "who someone is".

DECEPTIVE_MANIPULATOR_CHECKS = [
    "inconsistent_pretext_across_messages",
    "isolating_target_from_checkers",
    "shifting_blame_to_target",
    "urgency_to_act_before_verification",
    "deleting_or_denying_documented_events",
]
VIOLENT_ACTOR_CHECKS = [
    "threat_of_harm_verbatim",
    "escalating_intensity_over_time",
    "harm_after_boundary_set",
    "access_to_weapons_or_means_mentioned",
    "target_fear_statement_verbatim",
]

def profile_checklist(profile: str, observed_indicators: list[str]) -> dict:
    """Returns which checklist items are observed, which are missing. Never returns a label."""
    checks = DECEPTIVE_MANIPULATOR_CHECKS if profile == "deceptive_manipulator" else VIOLENT_ACTOR_CHECKS if profile == "violent_or_aggressive" else []
    observed = [c for c in checks if c in observed_indicators]
    return {
        "profile": profile,
        "observed_count": len(observed),
        "total_checks": len(checks),
        "observed": observed,
        "missing": [c for c in checks if c not in observed_indicators],
        # Explicit: this is NOT a diagnosis / label. It's a documentation checklist.
        "label": "DO_NOT_LABEL — checklist only. Use for documentation completeness, not for calling someone an offender.",
    }
```

---

## File: `src/behavioral/field_protocol.py` — Field Documentation + SOP + Incident Report

This is where the repo's `field_protocol`, `documentation_sop`, `incident_report`, `rapid-action_checklist` map directly to our system:

```python
# src/behavioral/field_protocol.py
# Field Protocol: document NOW, in order, with custody. What you write in the field becomes Observed.
# If you don't document it now, it becomes Known (memory) — and Known is not evidence.

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib, json

@dataclass
class FieldNote:
    note_id: str
    timestamp: str  # when observed, NOT when written (if different, note both)
    written_at: str = ""
    observer: str = ""
    # Where / device / physical — paired, like custody
    device_id: str = ""
    room: str = ""
    badge_tap: str = ""
    # What happened — verbatim first, summary second
    verbatim: str = ""
    summary: str = ""
    # Who was present
    persons_present: list[str] = field(default_factory=list)
    # Evidence
    evidence_ref: str = ""
    evidence_hash: str = ""
    # Safety
    safety_concern: bool = False
    safety_note: str = ""

    def to_observed_behavior(self) -> dict:
        return {"behavior_id": self.note_id, "timestamp": self.timestamp, "observer": self.observer,
                "method": "field_note", "verbatim": self.verbatim, "summary": self.summary,
                "evidence_ref": self.evidence_ref, "evidence_hash": self.evidence_hash}

# Rapid-action checklist — when time matters, do these FIRST, in order
RAPID_CHECKLIST = [
    "1. SAFETY: Are you / target safe right now? If not, safety first, document later.",
    "2. TIMESTAMP: Note exact time (device time + your watch). Do not rely on memory later.",
    "3. VERBATIM: Write exact words, in quotes. Do not paraphrase threats.",
    "4. WHO: Who was present? Who said what? Names + roles.",
    "5. WHERE: Room, address, device. Badge tap if available.",
    "6. EVIDENCE: Photo / screenshot / recording? Hash it, preserve original, keep independent copy.",
    "7. CUSTODY: Who has the evidence now? Log transfer if you hand it to someone.",
    "8. DO NOT: Do not delete, do not edit original, do not confront if unsafe.",
]

# Incident report template — mirrors incident_report fillable template
INCIDENT_REPORT_TEMPLATE = {
    "incident_id": "",
    "reported_at": "",
    "reporter": "",
    "incident_time": "",
    "location": "",
    "persons_involved": [],
    "verbatim_statements": [],  # list of {who, verbatim, timestamp}
    "observed_behaviors": [],  # list of FieldNote / ObservedBehavior
    "ttp_sequence": [],  # filled by detection.py
    "harm_or_threat": "",
    "evidence_list": [],  # list of {ref, hash, custodian}
    "escalation": "LOG_ONLY",  # from detection.py
    "custody_log_ref": "",
    "safety_plan": "",
}

def create_incident_report(field_notes: list[FieldNote], escalation: str) -> dict:
    report = dict(INCIDENT_REPORT_TEMPLATE)
    report["incident_id"] = f"INC-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"
    report["reported_at"] = datetime.now(timezone.utc).isoformat()
    report["verbatim_statements"] = [{"who": n.observer, "verbatim": n.verbatim, "timestamp": n.timestamp} for n in field_notes if n.verbatim]
    report["observed_behaviors"] = [n.to_observed_behavior() for n in field_notes]
    report["escalation"] = escalation
    report["evidence_list"] = [{"ref": n.evidence_ref, "hash": n.evidence_hash} for n in field_notes if n.evidence_ref]
    return report
```

---

## How It Wires Into Our System — No New Theory

```
Field Note (field_protocol + rapid checklist)
  → ObservedBehavior (verbatim + timestamp + observer + hash)
  → TTP Mapping (behavioral_threat_modeling_translation_layer)
  → Detection (detection_indicators: sequence? in order?)
  → Escalation (escalation_decision_tree: LOG / DOCUMENT / ESCALATE / SAFETY_FIRST)
  → Grounding (15 types: is verbatim accurate? is timestamp correct? is scope ONE vs MOST?)
  → Rules (R1 Safety: if threat/harm -> STOP / REFER, never AUTO)
  → Adversarial (CA2-CAUSATION: could harm have another cause?)
  → Precedent (pattern: same TTP sequence + same outcome in past?)
  → Custody (IAM + device + physical: who documented, where, badge, hash chain)
  → Incident Report (incident_report template, filled from above, not from memory)
```

**The repo's docs become *operations*, not just reading:**
- `translation_layer` → `ttp.py` mapper
- `detection_indicators` → `detection.py` sequence check
- `defensive_playbooks` → defensive field per tactic (pause, verify via independent channel, preserve, don't act under urgency)
- `escalation_decision_tree` → `escalation` field (LOG_ONLY → DOCUMENT → ESCALATE → SAFETY_FIRST)
- `offender_profiles` → checklists for documentation completeness, **never labels**
- `field_protocol + SOP + checklist + incident_template + training` → `field_protocol.py` + `create_incident_report()`

---

## Safety Guardrails — Critical for This Repo

| Guardrail | Why |
| --- | --- |
| **No labeling on single indicator** | One behavior ≠ a person is a manipulator / violent actor. Labeling on 1 indicator is defamation + false positive. |
| **Verbatim > paraphrase** | Paraphrase is Known. Verbatim is Observed. Threats must be quoted exactly, with timestamp. |
| **Sequence > count** | 5 random behaviors ≠ 5 behaviors in RECON → ACCESS → EXECUTION order. Order is the pattern. |
| **Safety > documentation** | If unsafe, safety first, document later. Never tell someone to stay to collect evidence. |
| **Preserve, don't confront** | Defensive playbook is preserve + verify via independent channel + escalate, not confront / retaliate. |
| **No protected-attribute grounding** | TTP mapping never uses race, gender, religion, etc. Fingerprint never includes them. |

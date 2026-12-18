---

## Policy Match / Mismatch — Model

```
Policy = { id, version, jurisdiction, effective_from, effective_to, scope, rules }
Rule inside policy = { condition (fingerprint), action (ALLOW / DENY / REQUIRE / REFER / LIMIT), priority, evidence_required }

Match = Case fingerprint vs Policy rule condition
  MATCH     -> Policy applies, run its action
  MISMATCH  -> Policy does NOT apply, or case violates policy
  NO_POLICY -> No policy covers this case -> HUMAN_REVIEW (never assume ALLOW)
  CONFLICT  -> Two policies match, with opposite actions -> HUMAN_REVIEW (never pick one silently)
```

### Mismatch Types

| Mismatch | Meaning | Example |
| --- | --- | --- |
| **P-JURIS** | Jurisdiction not covered by policy | Policy is EU-only, case is RU |
| **P-TIME** | Policy not in effect at incident time | Policy effective 2026-01-01, incident 2025-12-15 |
| **P-SCOPE** | Case scope outside policy scope | Policy covers ONE case, case is ALL / systemic |
| **P-ACTOR** | Actor type not covered | Policy covers org, case is individual |
| **P-SEVERITY** | Severity above policy limit | Policy allows up to MEDIUM, case is HIGH |
| **P-CONDITION** | Condition not met | Policy allows X if Y present, Y missing |
| **P-VERSION** | Policy version mismatch | Case used v1, current is v2, v1 retired |
| **P-CONFLICT** | Two policies, opposite actions | EU policy ALLOW, Org policy DENY |

---

## File: `src/policy/policy.py` — Policy Engine

```python
# src/policy/policy.py
# Policy Match / Mismatch: Case fingerprint vs Policy rules.
# MATCH -> action + next steps. MISMATCH -> block + fix-it. NO_POLICY / CONFLICT -> HUMAN_REVIEW.

from dataclasses import dataclass, field
from enum import Enum
from datetime import date

class PolicyAction(str, Enum):
    ALLOW = "ALLOW"                    # Policy allows, proceed to next gate
    ALLOW_WITH_LIMITS = "ALLOW_WITH_LIMITS"  # Allow, but with limits (e.g. max amount, need witness)
    DENY = "DENY"                      # Policy denies, STOP
    REQUIRE = "REQUIRE"                # Policy requires extra evidence / approval before proceeding
    REFER = "REFER"                    # Policy says refer to human / authority, do not auto-decide
    LIMIT = "LIMIT"                    # Policy limits scope / amount / duration

class MatchStatus(str, Enum):
    MATCH = "MATCH"
    MISMATCH = "MISMATCH"
    NO_POLICY = "NO_POLICY"
    CONFLICT = "CONFLICT"

@dataclass
class PolicyRule:
    rule_id: str  # e.g. "POL-EU-001-R1"
    # Condition — fingerprint fields. None = any (wildcard)
    jurisdiction: str | None = None
    actor_type: str | None = None
    severity_max: str | None = None  # "LOW" / "MEDIUM" / "HIGH" / "CRITICAL" — max allowed
    severity_min: str | None = None
    causation_pattern: str | None = None
    modality: str | None = None
    scope: str | None = None  # "ONE" / "SOME" / "MOST" / "ALL"
    # Condition — extra facts, e.g. {"duty_exists": True, "witness_present": True}
    requires_facts: dict[str, bool] = field(default_factory=dict)
    # Action
    action: PolicyAction = PolicyAction.ALLOW
    priority: int = 100  # lower = higher priority, wins on conflict check
    # What ALLOW_WITH_LIMITS / REQUIRE means in plain language
    limits: str = ""  # e.g. "Max $1,000, need witness, 24h hold"
    requires: str = ""  # e.g. "Need 2 approvers + independent verification"
    reason: str = ""  # why this rule exists, plain language
    # Next steps if this rule matches
    next_steps: list[str] = field(default_factory=list)

@dataclass
class Policy:
    policy_id: str  # e.g. "POL-EU-001"
    version: str = "v1"  # "v1" / "v2"
    jurisdiction: str = ""  # policy's jurisdiction, "" = global
    effective_from: date | None = None
    effective_to: date | None = None  # None = no expiry
    title: str = ""
    rules: list[PolicyRule] = field(default_factory=list)
    is_active: bool = True

@dataclass
class CaseFingerprint:
    jurisdiction: str = ""
    law_version_date: date | None = None  # incident date, for P-TIME
    actor_type: str = ""
    severity: str = ""  # "LOW" / "MEDIUM" / "HIGH" / "CRITICAL"
    causation_pattern: str = ""
    modality: str = ""
    scope: str = ""
    facts: dict[str, bool] = field(default_factory=dict)  # e.g. {"duty_exists": True}

SEVERITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}

@dataclass
class PolicyMatchResult:
    status: MatchStatus
    matched_rule: PolicyRule | None = None
    matched_policy: Policy | None = None
    action: PolicyAction | None = None
    # What happens next — this is the key output you asked for
    next_steps: list[str] = field(default_factory=list)
    # Mismatch details
    mismatch_types: list[str] = field(default_factory=list)
    mismatch_reasons: list[str] = field(default_factory=list)
    # Conflict details
    conflicting_rules: list[PolicyRule] = field(default_factory=list)
    # Audit
    reason: str = ""
    requires_human: bool = False

def _rule_matches(rule: PolicyRule, case: CaseFingerprint, policy: Policy) -> tuple[bool, list[str]]:
    """Check if rule condition matches case. Returns (matches, mismatch_types)."""
    mismatches = []
    if rule.jurisdiction and rule.jurisdiction.upper() != case.jurisdiction.upper():
        mismatches.append("P-JURIS")
    if rule.actor_type and rule.actor_type.lower() != case.actor_type.lower():
        mismatches.append("P-ACTOR")
    if rule.severity_max and SEVERITY_RANK.get(case.severity.upper(), 0) > SEVERITY_RANK.get(rule.severity_max.upper(), 99):
        mismatches.append("P-SEVERITY")
    if rule.severity_min and SEVERITY_RANK.get(case.severity.upper(), 0) < SEVERITY_RANK.get(rule.severity_min.upper(), 0):
        mismatches.append("P-SEVERITY")
    if rule.causation_pattern and rule.causation_pattern.lower() != case.causation_pattern.lower():
        mismatches.append("P-CONDITION")
    if rule.modality and rule.modality.upper() != case.modality.upper():
        mismatches.append("P-CONDITION")
    if rule.scope and rule.scope.upper() != case.scope.upper():
        mismatches.append("P-SCOPE")
    for fact, expected in rule.requires_facts.items():
        actual = case.facts.get(fact)
        if actual != expected:
            mismatches.append("P-CONDITION")
    # Policy-level: jurisdiction + time
    if policy.jurisdiction and policy.jurisdiction.upper() != case.jurisdiction.upper():
        if "P-JURIS" not in mismatches:
            mismatches.append("P-JURIS")
    if policy.effective_from and case.law_version_date and case.law_version_date < policy.effective_from:
        mismatches.append("P-TIME")
    if policy.effective_to and case.law_version_date and case.law_version_date > policy.effective_to:
        mismatches.append("P-TIME")
    return len(mismatches) == 0, mismatches

def evaluate_policy(case: CaseFingerprint, policies: list[Policy]) -> PolicyMatchResult:
    # 1. Filter to active policies
    active = [p for p in policies if p.is_active]
    if not active:
        return PolicyMatchResult(status=MatchStatus.NO_POLICY, requires_human=True,
            reason="NO_POLICY: No active policies. Never assume ALLOW. Human must decide which policy applies.",
            next_steps=["Human: identify applicable policy for this case.",
                        "Human: if no policy exists, create / approve policy before proceeding.",
                        "Do NOT proceed on AUTO with no policy."])
    # 2. Find all matching rules across all policies
    matched: list[tuple[Policy, PolicyRule]] = []
    all_mismatches: list[str] = []
    for policy in active:
        for rule in policy.rules:
            ok, mismatches = _rule_matches(rule, case, policy)
            all_mismatches.extend(mismatches)
            if ok:
                matched.append((policy, rule))
    # 3. No match -> MISMATCH (or NO_POLICY if no policy even close)
    if not matched:
        # If every policy mismatched on jurisdiction, it's P-JURIS — no policy covers this jurisdiction
        uniq = sorted(set(all_mismatches))
        return PolicyMatchResult(status=MatchStatus.MISMATCH, mismatch_types=uniq, requires_human=True,
            reason=f"MISMATCH: No policy rule matches this case. Mismatches: {', '.join(uniq) or 'unknown'}.",
            mismatch_reasons=[f"{m}: case does not satisfy policy condition. See mismatch_types." for m in uniq],
            next_steps=["Human: check if case should be covered by a different policy / version.",
                        "Human: if policy should cover this case, update policy (with approval) — do not bypass policy.",
                        "Do NOT proceed on AUTO. Mismatch = STOP / HUMAN_REVIEW."])
    # 4. Multiple matches — check for conflict (opposite actions)
    # Conflict = two matched rules with DENY vs ALLOW, or DENY vs ALLOW_WITH_LIMITS, at same priority level
    # Higher priority (lower number) wins if priorities differ. Same priority + opposite = CONFLICT.
    matched_sorted = sorted(matched, key=lambda x: x[1].priority)
    top_priority = matched_sorted[0][1].priority
    top_matches = [m for m in matched_sorted if m[1].priority == top_priority]
    actions = {r.action for _, r in top_matches}
    # DENY conflicts with any ALLOW / ALLOW_WITH_LIMITS / LIMIT at same priority
    if PolicyAction.DENY in actions and len(actions) > 1:
        return PolicyMatchResult(status=MatchStatus.CONFLICT,
            conflicting_rules=[r for _, r in top_matches], requires_human=True,
            reason=f"CONFLICT: {len(top_matches)} rules at priority {top_priority} with opposite actions: {', '.join(a.value for a in actions)}. System cannot pick one silently.",
            next_steps=["Human: resolve conflict — which policy / rule governs?",
                        "Human: document resolution + reason. Update policy priority if needed (with approval).",
                        "Do NOT proceed until conflict resolved."])
    # 5. MATCH — use highest priority rule
    policy, rule = matched_sorted[0]
    next_steps = _next_steps_for_action(rule)
    return PolicyMatchResult(status=MatchStatus.MATCH, matched_rule=rule, matched_policy=policy,
        action=rule.action, next_steps=next_steps, requires_human=(rule.action in (PolicyAction.REQUIRE, PolicyAction.REFER)),
        reason=f"MATCH: Policy {policy.policy_id} {policy.version} rule {rule.rule_id} matches. Action={rule.action.value}. {rule.reason}")

def _next_steps_for_action(rule: PolicyRule) -> list[str]:
    """If matches policy, what is the result / next steps? — the core you asked for."""
    if rule.action == PolicyAction.ALLOW:
        steps = [
            "RESULT: Policy allows this. Proceed to next gate (Rules / Adversarial / Behavioral).",
            "NEXT: Continue pipeline — policy match does NOT mean verdict is AUTO, it means policy does not block it.",
        ]
        steps.extend(rule.next_steps or ["NEXT: Log policy match in audit (policy_id, version, rule_id)."])
        return steps
    if rule.action == PolicyAction.ALLOW_WITH_LIMITS:
        steps = [
            f"RESULT: Policy allows WITH LIMITS: {rule.limits or 'see limits'}",
            "NEXT: Apply limits before proceeding. Limits are mandatory, not suggestions.",
            "NEXT: Log limits applied + how they were enforced.",
        ]
        steps.extend(rule.next_steps or [])
        return steps
    if rule.action == PolicyAction.DENY:
        return [
            "RESULT: Policy DENIES this. STOP. Do not proceed.",
            "NEXT: Create incident report with policy denial reason.",
            "NEXT: Human reviews denial. If policy is wrong, human updates policy (with approval) — do not bypass.",
            "NEXT: Notify affected party with plain-language reason (no codes).",
        ]
    if rule.action == PolicyAction.REQUIRE:
        return [
            f"RESULT: Policy REQUIRES extra before proceeding: {rule.requires or 'see requires'}",
            "NEXT: Collect required evidence / approvals. Do not proceed until requirements met.",
            "NEXT: Re-run policy check after requirements met.",
            "NEXT: If requirements cannot be met, action becomes HUMAN_REVIEW / REFER.",
        ]
    if rule.action == PolicyAction.REFER:
        return [
            "RESULT: Policy says REFER — do not auto-decide this case.",
            "NEXT: Hand to human / authority named in policy (see rule.next_steps).",
            "NEXT: Create incident report + custody log for referral.",
        ]
    if rule.action == PolicyAction.LIMIT:
        return [
            f"RESULT: Policy LIMITS this: {rule.limits or 'see limits'}",
            "NEXT: Proceed only within limits. Anything outside limits = DENY.",
            "NEXT: Log limits + enforcement.",
        ]
    return ["NEXT: Continue pipeline."]
```

---

## What Happens If It MATCHES — The Full Next-Steps Table

| Policy Action | Result | Next Steps (in order) | Final Action |
| --- | --- | --- | --- |
| **ALLOW** | Policy does not block | Log match → Continue to Rules → Adversarial → Behavioral → Verdict | Depends on other gates — policy ALLOW ≠ AUTO |
| **ALLOW_WITH_LIMITS** | Allow, but capped | Apply limits (max amount, witness, hold) → Log limits + enforcement → Continue | AUTO only if limits enforced + other gates pass |
| **REQUIRE** | Need more before proceeding | Collect required evidence / approvals → Re-run policy → If met, continue; if not, HUMAN_REVIEW | HUMAN_REVIEW until requirements met |
| **REFER** | Policy says human / authority decides | Create incident report → Custody log → Hand to human / authority | REFER, never AUTO |
| **LIMIT** | Proceed only within limits | Check case is within limits → If outside, DENY → If inside, continue with limits logged | Depends on limits |
| **DENY** | Policy blocks | STOP → Incident report → Human reviews denial → Notify with plain reason | STOP, never AUTO |
| **MISMATCH** | No rule matches | STOP / HUMAN_REVIEW → Human checks if wrong policy / version → Update policy with approval, don't bypass | HUMAN_REVIEW |
| **NO_POLICY** | No policy covers case | HUMAN_REVIEW → Human identifies / creates policy → Do not proceed on AUTO | HUMAN_REVIEW |
| **CONFLICT** | Two policies, opposite | HUMAN_REVIEW → Human resolves, documents, updates priority → Re-run | HUMAN_REVIEW until resolved |

**Critical: Policy ALLOW does NOT mean AUTO.** Policy is one gate. A case can match policy ALLOW and still be STOP because Rules R1 failed, or Adversarial survived, or Grounding <90. Policy ALLOW means "policy doesn't block you" — not "you can go".

---

## Test — Match, Mismatch, Conflict, No Policy

```python
# test_policy.py
from datetime import date
from src.policy.policy import Policy, PolicyRule, PolicyAction, CaseFingerprint, evaluate_policy

# Policies
eu_policy = Policy(
    policy_id="POL-EU-001", version="v2", jurisdiction="EU",
    effective_from=date(2026,1,1), effective_to=None, title="EU Standard",
    rules=[
        PolicyRule(rule_id="POL-EU-001-R1", jurisdiction="EU", severity_max="MEDIUM",
            action=PolicyAction.ALLOW, priority=100, reason="EU standard cases up to MEDIUM are allowed.",
            next_steps=["Continue to Rules. Log match."]),
        PolicyRule(rule_id="POL-EU-001-R2", jurisdiction="EU", severity_min="HIGH",
            action=PolicyAction.REQUIRE, priority=90, reason="HIGH+ cases need extra approval.",
            requires="Need 2 approvers + independent verification",
            next_steps=["Collect 2 approvers. Verify via independent channel."]),
        PolicyRule(rule_id="POL-EU-001-R3", jurisdiction="EU", actor_type="org",
            requires_facts={"duty_exists": False},
            action=PolicyAction.DENY, priority=80, reason="Org with no duty cannot be liable under EU policy.",
            next_steps=["STOP. Notify with plain reason."]),
    ],
)
org_policy = Policy(
    policy_id="POL-ORG-001", version="v1", jurisdiction="EU",
    effective_from=date(2026,1,1), title="Org Internal — stricter",
    rules=[
        PolicyRule(rule_id="POL-ORG-001-R1", jurisdiction="EU", severity_min="HIGH",
            action=PolicyAction.DENY, priority=90, reason="Org internal: HIGH+ cases are denied for auto-processing, must be manual.",
            next_steps=["STOP auto. Refer to human."]),
    ],
)

cases = [
    ("MATCH ALLOW — EU, MEDIUM, org, duty True", CaseFingerprint(jurisdiction="EU", law_version_date=date(2026,3,1), actor_type="org", severity="MEDIUM", facts={"duty_exists": True}), [eu_policy]),
    ("MATCH REQUIRE — EU, HIGH", CaseFingerprint(jurisdiction="EU", law_version_date=date(2026,3,1), actor_type="org", severity="HIGH", facts={"duty_exists": True}), [eu_policy]),
    ("MATCH DENY — EU, org, no duty", CaseFingerprint(jurisdiction="EU", law_version_date=date(2026,3,1), actor_type="org", severity="MEDIUM", facts={"duty_exists": False}), [eu_policy]),
    ("MISMATCH P-JURIS — RU case, EU policy", CaseFingerprint(jurisdiction="RU", law_version_date=date(2026,3,1), actor_type="org", severity="MEDIUM"), [eu_policy]),
    ("MISMATCH P-TIME — incident before policy effective", CaseFingerprint(jurisdiction="EU", law_version_date=date(2025,12,15), actor_type="org", severity="MEDIUM"), [eu_policy]),
    ("CONFLICT — EU REQUIRE vs Org DENY, same priority 90, HIGH", CaseFingerprint(jurisdiction="EU", law_version_date=date(2026,3,1), actor_type="org", severity="HIGH", facts={"duty_exists": True}), [eu_policy, org_policy]),
    ("NO_POLICY — no policies", CaseFingerprint(jurisdiction="EU", law_version_date=date(2026,3,1), actor_type="org", severity="MEDIUM"), []),
    ("MATCH ALLOW_WITH_LIMITS — custom", CaseFingerprint(jurisdiction="EU", law_version_date=date(2026,3,1), actor_type="individual", severity="LOW"), [
        Policy(policy_id="POL-EU-002", version="v1", jurisdiction="EU", effective_from=date(2026,1,1),
            rules=[PolicyRule(rule_id="R1", jurisdiction="EU", severity_max="LOW", action=PolicyAction.ALLOW_WITH_LIMITS,
                priority=100, limits="Max $1,000, need witness, 24h hold", reason="Low cases allowed with limits.",
                next_steps=["Apply $1,000 cap. Require witness. Hold 24h before final."])])
    ]),
]

for name, case, policies in cases:
    r = evaluate_policy(case, policies)
    print(f"{name}")
    print(f"  Status: {r.status.value} Action: {r.action.value if r.action else '-'} Rule: {r.matched_rule.rule_id if r.matched_rule else '-'} Human: {r.requires_human}")
    print(f"  Reason: {r.reason[:130]}")
    if r.mismatch_types:
        print(f"  Mismatches: {r.mismatch_types}")
    if r.conflicting_rules:
        print(f"  Conflicting: {[x.rule_id for x in r.conflicting_rules]}")
    for s in r.next_steps:
        print(f"    -> {s}")
    print()
```

---

## Wire Into `run_full_case()` — Policy Is Gate 2.5 (After Grounding, Before Rules)

```python
# In src/pipeline/run_full_case.py — insert after G1-GROUNDING, before G3-RULES:

# === GATE 2.5: POLICY ===
# if inp.policy_case is not None and inp.policies:
#     from src.policy.policy import evaluate_policy
#     pol = evaluate_policy(inp.policy_case, inp.policies)
#     _log(audit, "G2.5-POLICY", pol.status.value == "MATCH" and pol.action not in ("DENY",),
#          pol.action.value if pol.action else pol.status.value, pol.reason,
#          {"policy": pol.matched_policy.policy_id if pol.matched_policy else None,
#           "rule": pol.matched_rule.rule_id if pol.matched_rule else None,
#           "mismatches": pol.mismatch_types, "next_steps": pol.next_steps})
#     gates.append(GateResult("G2.5-POLICY", pol.status.value == "MATCH", pol.action.value if pol.action else pol.status.value, pol.reason))
#     if pol.status in ("MISMATCH", "NO_POLICY", "CONFLICT"):
#         result.final_action = "HUMAN_REVIEW"
#         result.verdict = f"HUMAN_REVIEW: Policy {pol.status.value}. {pol.reason}"
#     elif pol.action == PolicyAction.DENY:
#         result.final_action = "STOP"
#         result.verdict = f"STOP: Policy DENY. {pol.reason}"
#     elif pol.action in (PolicyAction.REQUIRE, PolicyAction.REFER):
#         result.final_action = "HUMAN_REVIEW" if pol.action == PolicyAction.REQUIRE else "REFER"
#         result.verdict = f"{result.final_action}: Policy {pol.action.value}. {pol.reason}"
#     # ALLOW / ALLOW_WITH_LIMITS / LIMIT: continue — policy does NOT mean AUTO
#     # Store next steps for audit + human
#     result.policy_next_steps = pol.next_steps
```

**Order matters:** Grounding → Precedent → **Policy** → Rules → Adversarial → LLM → Behavioral. Policy before Rules because policy is org-specific — if policy DENIES, you don't need to run Rules. If policy REQUIRES, you know what to collect before running Rules.

---

## Operations — Policy Lifecycle

```
Policy Lifecycle
  CREATE (draft, with reason + effective_from)
    → APPROVE (2 approvers, separation of duties, custody log)
    → ACTIVE (effective_from <= today <= effective_to)
    → EVALUATE (every case: match / mismatch / conflict / no_policy)
    → DRIFT CHECK (weekly: does policy still match law? does new observed contradict policy?)
        → If law changed and policy not updated -> QUARANTINE policy, HUMAN_REVIEW all cases using it
    → SUPERSEDE (new version v2, old v1 kept for audit, never overwrite)
    → RETIRE (effective_to passed, or superseded, or found wrong — kept for audit)
```

| Operation | Who | What happens |
| --- | --- | --- |
| `POST /policies` | ADMIN + 2 approvers | Create draft, log custody, need approval to become ACTIVE |
| `POST /policies/{id}/approve` | APPROVER (not creator) | Activate, log custody, set effective_from |
| `GET /policies/{id}/versions` | VIEWER+ | All versions, with which cases used which version |
| `POST /evaluate` (with policies) | REVIEWER+ | Runs G2.5-POLICY, returns match + next_steps |
| `POST /policies/{id}/supersede` | ADMIN + 2 approvers | Create v2, retire v1, log, re-check cases that used v1 |

---

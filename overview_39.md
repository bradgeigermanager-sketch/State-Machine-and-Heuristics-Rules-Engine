A policy is not a flat list. Every policy is:

```
TRIGGER (X)  — "when this happens"
  UNDER CONDITIONS (C1, C2, C3...) — "and these are true"
    THEN IMPLEMENT (Y) — "do this"
      WITH ADDITIONAL RULES (R1, R2...) — "and enforce these"
        VIA OPERATIONS (O1, O2...) — "by running these steps"
          WITH DECISION TREE (D) — "and if Y fails / is blocked / needs approval, branch here"
```

If you don't make the tree explicit, it's still there — just hidden in someone's head, in prose, in "everyone knows". Hidden trees are where mismatches, conflicts, and bypasses live.

Let's make it explicit, composable, and testable.

---

## Policy as Decision Tree — The Formal Model

```
Policy
├── Trigger (X) — what starts the policy?
│   ├── Event trigger — "threat received", "harm occurred", "boundary violated"
│   ├── State trigger — "case is HIGH severity", "precedent drifted"
│   ├── Time trigger — "24h passed since incident", "policy effective date"
│   └── Threshold trigger — "3 violations", "score <90", "base rate <0.3"
│
├── Conditions (C) — all must be true for policy to fire
│   ├── Jurisdiction, Actor, Severity, Scope, Modality
│   ├── Facts — duty_exists, witness_present, evidence_preserved
│   └── Time — incident within effective window, not expired
│
├── Implementation (Y) — what to do when triggered + conditions met
│   ├── Action — ALLOW / DENY / REQUIRE / REFER / LIMIT / ALLOW_WITH_LIMITS
│   └── With additional rules — "and also enforce R1, R2..."
│
├── Operations (O) — how to implement Y, step by step
│   ├── Steps — preserve, document, notify, verify, escalate, log custody
│   ├── Who — role required for each step
│   ├── Deadline — NOW / SAME_DAY / 24H
│   └── Evidence — what each step must produce
│
└── Decision Tree (D) — what if Y is blocked / fails / needs approval?
    ├── If REQUIRE not met → branch to HUMAN_REVIEW
    ├── If DENY appealed → branch to APPROVER review
    ├── If CONFLICT → branch to HUMAN resolve
    └── If timeout → branch to HUMAN_REVIEW (never AUTO)
```

**One policy = one tree. One tree = one testable path.** You can walk the tree for a case and prove *which* branch was taken, *why*, and *what* happened next.

---

## File: `src/policy/policy_tree.py` — Triggers, Conditions, Implementation, Operations, Decision Tree

```python
# src/policy/policy_tree.py
# Policy as Decision Tree: Trigger X under Conditions C -> Implement Y
#   with Additional Rules R via Operations O, with Decision Tree D for branches.
# Every policy is explicit. No hidden trees.

from dataclasses import dataclass, field
from enum import Enum
from datetime import date, datetime, timezone

# --- 1. TRIGGERS (X) ---

class TriggerType(str, Enum):
    EVENT = "EVENT"          # "threat_received", "harm_occurred", "boundary_violated"
    STATE = "STATE"          # "severity=HIGH", "precedent_drifted", "grounding<90"
    TIME = "TIME"            # "24h_since_incident", "policy_effective"
    THRESHOLD = "THRESHOLD"  # "violations>=3", "score<90", "base_rate<0.3"

@dataclass
class Trigger:
    trigger_id: str  # e.g. "TRG-THREAT"
    trigger_type: TriggerType
    event: str = ""  # what event, e.g. "threat_received"
    # Threshold triggers: field + operator + value, e.g. violations >= 3
    field: str = ""
    operator: str = ""  # ">=" / "<=" / "==" / ">" / "<"
    value: float | str = 0
    description: str = ""

def trigger_fires(trigger: Trigger, context: dict) -> tuple[bool, str]:
    """Check if trigger fires given context dict. Context = case + behavioral + grounding."""
    if trigger.trigger_type == TriggerType.EVENT:
        # Context has event flag, e.g. {"threat_received": True}
        fired = bool(context.get(trigger.event, False))
        return fired, f"Event '{trigger.event}' = {fired}"
    if trigger.trigger_type == TriggerType.STATE:
        fired = bool(context.get(trigger.event, False))
        return fired, f"State '{trigger.event}' = {fired}"
    if trigger.trigger_type == TriggerType.TIME:
        # e.g. {"hours_since_incident": 30} vs trigger value 24, operator ">="
        actual = context.get(trigger.field, 0)
        fired = _compare(actual, trigger.operator, trigger.value)
        return fired, f"Time '{trigger.field}' {actual} {trigger.operator} {trigger.value} = {fired}"
    if trigger.trigger_type == TriggerType.THRESHOLD:
        actual = context.get(trigger.field, 0)
        fired = _compare(actual, trigger.operator, trigger.value)
        return fired, f"Threshold '{trigger.field}' {actual} {trigger.operator} {trigger.value} = {fired}"
    return False, "Unknown trigger type"

def _compare(actual, operator: str, expected) -> bool:
    try:
        if operator == ">=": return float(actual) >= float(expected)
        if operator == "<=": return float(actual) <= float(expected)
        if operator == ">": return float(actual) > float(expected)
        if operator == "<": return float(actual) < float(expected)
        if operator == "==": return str(actual) == str(expected)
        if operator == "!=": return str(actual) != str(expected)
    except (ValueError, TypeError):
        return str(actual) == str(expected) if operator == "==" else False
    return False

# --- 2. CONDITIONS (C) ---

@dataclass
class Condition:
    condition_id: str
    field: str  # e.g. "jurisdiction", "severity", "duty_exists", "witness_present"
    operator: str = "=="  # "==" / "!=" / ">=" / "<=" / "in" / "not_in"
    value: Any = None
    description: str = ""

    def check(self, context: dict) -> tuple[bool, str]:
        actual = context.get(self.field)
        if self.operator == "==":
            ok = str(actual) == str(self.value)
        elif self.operator == "!=":
            ok = str(actual) != str(self.value)
        elif self.operator == "in":
            ok = actual in (self.value or [])
        elif self.operator == "not_in":
            ok = actual not in (self.value or [])
        elif self.operator in (">=", "<=", ">", "<"):
            ok = _compare(actual, self.operator, self.value)
        else:
            ok = False
        return ok, f"{self.field} {self.operator} {self.value} (actual={actual}) = {ok}"

# --- 3. IMPLEMENTATION (Y) + ADDITIONAL RULES (R) ---

class ImplAction(str, Enum):
    ALLOW = "ALLOW"
    ALLOW_WITH_LIMITS = "ALLOW_WITH_LIMITS"
    DENY = "DENY"
    REQUIRE = "REQUIRE"
    REFER = "REFER"
    LIMIT = "LIMIT"

@dataclass
class AdditionalRule:
    """Additional rule enforced when policy fires — e.g. 'also enforce R1 Safety, R2 Mandatory'."""
    rule_id: str  # e.g. "R1-SAFETY", "R2-MANDATORY", "G-NEG", "CUSTODY-LOG"
    description: str = ""
    # What happens if this additional rule fails?
    on_fail: str = "STOP"  # "STOP" / "HUMAN_REVIEW" / "REFER" / "WARN"

@dataclass
class Implementation:
    action: ImplAction
    limits: str = ""
    requires: str = ""
    reason: str = ""
    additional_rules: list[AdditionalRule] = field(default_factory=list)
    # Next steps if this implementation succeeds
    next_steps: list[str] = field(default_factory=list)

# --- 4. OPERATIONS (O) ---

@dataclass
class OperationStep:
    step_id: str
    order: int
    action: str  # "PRESERVE" / "DOCUMENT" / "NOTIFY" / "VERIFY" / "ESCALATE" / "LOG_CUSTODY" / "CREATE_REPORT"
    instruction: str
    role_required: str = ""  # "REVIEWER" / "APPROVER" / "SYSTEM"
    deadline: str = ""  # "NOW" / "SAME_DAY" / "24H"
    evidence_required: str = ""
    # If this step fails, where does tree branch?
    on_fail_branch: str = ""  # branch_id to go to if step fails

# --- 5. DECISION TREE (D) — branches ---

@dataclass
class TreeBranch:
    branch_id: str  # e.g. "B-DENY", "B-REQUIRE-NOT-MET", "B-TIMEOUT"
    condition: str = ""  # human-readable, e.g. "REQUIRE not met within 24h"
    action: ImplAction = ImplAction.REFER
    next_steps: list[str] = field(default_factory=list)
    # Operations for this branch
    operations: list[OperationStep] = field(default_factory=list)

@dataclass
class PolicyTree:
    policy_id: str
    version: str = "v1"
    title: str = ""
    # Trigger X
    trigger: Trigger | None = None
    # Conditions C — ALL must be true
    conditions: list[Condition] = field(default_factory=list)
    # Implementation Y
    implementation: Implementation | None = None
    # Operations O — how to implement Y
    operations: list[OperationStep] = field(default_factory=list)
    # Decision Tree D — branches if Y blocked / fails / timeout / conflict
    branches: list[TreeBranch] = field(default_factory=list)
    # Fallback if no branch matches — never AUTO
    fallback_branch: str = "HUMAN_REVIEW"
    is_active: bool = True

@dataclass
class TreeEvaluation:
    policy_id: str
    trigger_fired: bool
    trigger_reason: str
    conditions_passed: bool
    condition_results: list[tuple[str, bool, str]] = field(default_factory=list)
    matched: bool = False
    branch_taken: str = ""
    action: ImplAction | None = None
    operations: list[OperationStep] = field(default_factory=list)
    next_steps: list[str] = field(default_factory=list)
    reason: str = ""
    requires_human: bool = False

def evaluate_tree(tree: PolicyTree, context: dict) -> TreeEvaluation:
    ev = TreeEvaluation(policy_id=tree.policy_id, trigger_fired=False, trigger_reason="", conditions_passed=False)
    if not tree.is_active:
        ev.reason = f"Policy {tree.policy_id} is not active. No match."
        return ev
    # 1. TRIGGER X — did it fire?
    if tree.trigger:
        fired, reason = trigger_fires(tree.trigger, context)
        ev.trigger_fired = fired
        ev.trigger_reason = reason
        if not fired:
            ev.reason = f"Trigger did not fire: {reason}. Policy does not apply."
            return ev
    else:
        ev.trigger_fired = True
        ev.trigger_reason = "No trigger — policy always applies if conditions met."
    # 2. CONDITIONS C — all must pass
    all_pass = True
    for cond in tree.conditions:
        ok, reason = cond.check(context)
        ev.condition_results.append((cond.condition_id, ok, reason))
        if not ok:
            all_pass = False
    ev.conditions_passed = all_pass
    if not all_pass:
        failed = [c for c, ok, _ in ev.condition_results if not ok]
        ev.reason = f"Conditions failed: {', '.join(failed)}. Policy does not apply (MISMATCH)."
        return ev
    # 3. MATCH — Trigger fired + Conditions passed -> Implement Y
    ev.matched = True
    impl = tree.implementation
    if not impl:
        ev.reason = "Matched but no implementation defined. HUMAN_REVIEW."
        ev.requires_human = True
        return ev
    ev.action = impl.action
    ev.operations = sorted(tree.operations, key=lambda o: o.order)
    ev.next_steps = list(impl.next_steps)
    # Additional rules — list them as next steps (caller enforces them via Rules / Grounding gates)
    for ar in impl.additional_rules:
        ev.next_steps.append(f"ADDITIONAL RULE {ar.rule_id}: {ar.description} — on fail: {ar.on_fail}")
    ev.branch_taken = "MAIN"
    ev.reason = f"Trigger fired + conditions passed. Implement {impl.action.value}. {impl.reason}"
    ev.requires_human = impl.action in (ImplAction.REQUIRE, ImplAction.REFER, ImplAction.DENY)
    return ev

def evaluate_branch(tree: PolicyTree, branch_id: str, context: dict) -> TreeEvaluation:
    """Evaluate a branch — e.g. REQUIRE not met, DENY appealed, timeout."""
    branch = next((b for b in tree.branches if b.branch_id == branch_id), None)
    if not branch:
        return TreeEvaluation(policy_id=tree.policy_id, trigger_fired=True, trigger_reason=f"Branch {branch_id} not found — fallback to HUMAN_REVIEW",
            conditions_passed=False, matched=False, branch_taken=tree.fallback_branch,
            action=ImplAction.REFER, next_steps=["Fallback: HUMAN_REVIEW. No branch matched."],
            reason=f"Branch {branch_id} not found. Fallback to HUMAN_REVIEW.", requires_human=True)
    return TreeEvaluation(policy_id=tree.policy_id, trigger_fired=True, trigger_reason=f"Branch {branch_id}: {branch.condition}",
        conditions_passed=True, matched=True, branch_taken=branch_id, action=branch.action,
        operations=sorted(branch.operations, key=lambda o: o.order),
        next_steps=list(branch.next_steps), reason=f"Branch {branch_id}: {branch.condition}",
        requires_human=True)
```

---

## Example 1: "Threat Received" Policy as a Tree

```python
# policy_threat_tree.py
from src.policy.policy_tree import (
    PolicyTree, Trigger, TriggerType, Condition, Implementation, ImplAction,
    AdditionalRule, OperationStep, TreeBranch,
)

THREAT_POLICY_TREE = PolicyTree(
    policy_id="POL-THREAT-001", version="v1", title="Threat Received — Escalate + Preserve",
    # TRIGGER X: threat received
    trigger=Trigger(trigger_id="TRG-THREAT", trigger_type=TriggerType.EVENT,
        event="threat_received", description="A threat was received (verbatim)."),
    # CONDITIONS C: jurisdiction + severity + verbatim present
    conditions=[
        Condition(condition_id="C-JURIS", field="jurisdiction", operator="==", value="EU",
            description="Policy covers EU only."),
        Condition(condition_id="C-VERBATIM", field="threat_verbatim_present", operator="==", value=True,
            description="Threat must be verbatim, not paraphrase."),
        Condition(condition_id="C-SEVERITY", field="severity", operator="in", value=["HIGH", "CRITICAL"],
            description="Severity HIGH+ only. LOW/MEDIUM threats go to different policy."),
    ],
    # IMPLEMENTATION Y: ESCALATE (via REFER to human) + additional rules
    implementation=Implementation(
        action=ImplAction.REFER,
        reason="Threat + HIGH severity: human must judge credibility / imminence. System does not decide threat alone.",
        additional_rules=[
            AdditionalRule(rule_id="R1-SAFETY", description="Safety first — if anyone unsafe now, SAFETY_FIRST beats threat policy.", on_fail="SAFETY_FIRST"),
            AdditionalRule(rule_id="G-NEG", description="Negation must be checked — threat verbatim must not be flipped.", on_fail="STOP"),
            AdditionalRule(rule_id="CUSTODY-LOG", description="Every access to threat evidence must be custody-logged.", on_fail="HUMAN_REVIEW"),
        ],
        next_steps=[
            "RESULT: REFER — human reviews threat.",
            "NEXT: Create incident report with verbatim + timestamp.",
            "NEXT: Preserve evidence — hash + independent copy.",
        ],
    ),
    # OPERATIONS O: how to implement REFER
    operations=[
        OperationStep(step_id="O1", order=1, action="SAFETY", instruction="Check safety now. If unsafe, SAFETY_FIRST.", role_required="REVIEWER", deadline="NOW", evidence_required="Safety check + timestamp"),
        OperationStep(step_id="O2", order=2, action="PRESERVE", instruction="Preserve threat verbatim — screenshot + hash + independent copy.", role_required="REVIEWER", deadline="NOW", evidence_required="Original + hash"),
        OperationStep(step_id="O3", order=3, action="DOCUMENT", instruction="Field note: verbatim + timestamp + observer + where.", role_required="REVIEWER", deadline="NOW", evidence_required="Field note"),
        OperationStep(step_id="O4", order=4, action="CREATE_REPORT", instruction="Create incident report from field notes.", role_required="SYSTEM", deadline="SAME_DAY", evidence_required="Incident report"),
        OperationStep(step_id="O5", order=5, action="NOTIFY", instruction="Notify human reviewer / safety contact (human decides who).", role_required="REVIEWER", deadline="SAME_DAY", evidence_required="Who notified + when", on_fail_branch="B-NOTIFY-FAILED"),
        OperationStep(step_id="O6", order=6, action="LOG_CUSTODY", instruction="Log custody for every access to threat evidence.", role_required="SYSTEM", deadline="NOW", evidence_required="Custody event"),
    ],
    # DECISION TREE D: branches if implementation blocked / fails
    branches=[
        TreeBranch(branch_id="B-NOTIFY-FAILED", condition="Notify failed — reviewer unreachable",
            action=ImplAction.REFER,
            next_steps=["Try second reviewer (dual control).", "If no reviewer reachable in 1h, escalate to supervisor.", "Do NOT downgrade to LOG_ONLY because reviewer unreachable."],
            operations=[OperationStep(step_id="B1", order=1, action="NOTIFY", instruction="Notify second reviewer / supervisor.", role_required="REVIEWER", deadline="NOW", evidence_required="Second notify attempt")]),
        TreeBranch(branch_id="B-REQUIRE-NOT-MET", condition="Human cannot judge credibility — insufficient evidence",
            action=ImplAction.REQUIRE,
            next_steps=["REQUIRE: Collect more evidence — prior TTP sequence, means, timeframe.", "Re-run tree after evidence collected.", "If evidence cannot be collected, stay at REFER, do not downgrade."]),
        TreeBranch(branch_id="B-TIMEOUT", condition="24h passed, no human review yet",
            action=ImplAction.REFER,
            next_steps=["TIMEOUT: Escalate to supervisor. Do NOT auto-decide.", "Log timeout in audit.", "Keep incident report open."]),
    ],
    fallback_branch="HUMAN_REVIEW",
)
```

---

## Example 2: "3 Boundary Violations" Threshold Policy as a Tree

```python
# policy_persistence_tree.py
from src.policy.policy_tree import *

PERSISTENCE_TREE = PolicyTree(
    policy_id="POL-PERSIST-001", version="v1", title="Boundary Violations — Threshold Escalation",
    trigger=Trigger(trigger_id="TRG-PERSIST", trigger_type=TriggerType.THRESHOLD,
        field="boundary_violations", operator=">=", value=3,
        description="3+ boundary violations fires this policy."),
    conditions=[
        Condition(condition_id="C-BOUNDARY", field="boundary_set", operator="==", value=True,
            description="Boundary must have been set clearly. No boundary = no violation."),
        Condition(condition_id="C-EVIDENCE", field="evidence_preserved", operator="==", value=True,
            description="Each violation must have evidence (message + timestamp)."),
    ],
    implementation=Implementation(
        action=ImplAction.REFER,
        reason="3+ violations = pattern. Human reviews, not auto.",
        additional_rules=[
            AdditionalRule(rule_id="G-SCOPE", description="Scope must be grounded — 3 violations = SOME, not MOST/ALL.", on_fail="HUMAN_REVIEW"),
            AdditionalRule(rule_id="DO_NOT_LABEL", description="Do not label person as offender on violations alone.", on_fail="STOP"),
        ],
        next_steps=["RESULT: REFER — human reviews persistence pattern.", "NEXT: Incident report with boundary + each violation."],
    ),
    operations=[
        OperationStep(step_id="O1", order=1, action="PRESERVE", instruction="Preserve each violation message — hash + copy.", role_required="REVIEWER", deadline="NOW", evidence_required="3+ messages + hashes"),
        OperationStep(step_id="O2", order=2, action="DOCUMENT", instruction="Document boundary statement + each violation + timestamp.", role_required="REVIEWER", deadline="NOW", evidence_required="Field notes"),
        OperationStep(step_id="O3", order=3, action="CREATE_REPORT", instruction="Create incident report.", role_required="SYSTEM", deadline="SAME_DAY", evidence_required="Incident report"),
        OperationStep(step_id="O4", order=4, action="NOTIFY", instruction="Notify human reviewer.", role_required="REVIEWER", deadline="SAME_DAY", evidence_required="Who notified"),
    ],
    branches=[
        TreeBranch(branch_id="B-BOUNDARY-UNCLEAR", condition="Boundary was unclear / not documented",
            action=ImplAction.REQUIRE,
            next_steps=["REQUIRE: Document boundary clearly before counting violations.", "Re-run tree after boundary documented.", "Prior contacts before clear boundary do NOT count as violations."]),
        TreeBranch(branch_id="B-EVIDENCE-MISSING", condition="Some violations have no evidence",
            action=ImplAction.REQUIRE,
            next_steps=["REQUIRE: Preserve evidence for each violation.", "Only violations with evidence count toward threshold.", "If only 2 with evidence, threshold not met — policy does not fire."]),
    ],
)
```

---

## Test — Walk the Trees

```python
# test_policy_tree.py
from src.policy.policy_tree import evaluate_tree, evaluate_branch
from policy_threat_tree import THREAT_POLICY_TREE
from policy_persistence_tree import PERSISTENCE_TREE

# 1. Threat policy — fires, conditions pass -> REFER + operations
ctx1 = {"threat_received": True, "jurisdiction": "EU", "threat_verbatim_present": True, "severity": "HIGH"}
r1 = evaluate_tree(THREAT_POLICY_TREE, ctx1)
print(f"Threat fires: matched={r1.matched} action={r1.action.value if r1.action else '-'} branch={r1.branch_taken}")
print(f"  Reason: {r1.reason}")
for op in r1.operations:
    print(f"    O{op.order} {op.action} [{op.deadline}] {op.instruction[:80]}")
for s in r1.next_steps:
    print(f"    -> {s}")

# 2. Threat policy — trigger fires but condition fails (no verbatim)
ctx2 = {"threat_received": True, "jurisdiction": "EU", "threat_verbatim_present": False, "severity": "HIGH"}
r2 = evaluate_tree(THREAT_POLICY_TREE, ctx2)
print(f"\nThreat no verbatim: matched={r2.matched} — {r2.reason}")

# 3. Threat policy — trigger does not fire (no threat)
ctx3 = {"threat_received": False, "jurisdiction": "EU", "threat_verbatim_present": True, "severity": "HIGH"}
r3 = evaluate_tree(THREAT_POLICY_TREE, ctx3)
print(f"Threat no trigger: matched={r3.matched} — {r3.reason}")

# 4. Persistence — threshold fires, conditions pass -> REFER
ctx4 = {"boundary_violations": 3, "boundary_set": True, "evidence_preserved": True}
r4 = evaluate_tree(PERSISTENCE_TREE, ctx4)
print(f"\nPersistence x3: matched={r4.matched} action={r4.action.value if r4.action else '-'} — {r4.reason}")

# 5. Persistence — threshold NOT met (2 violations)
ctx5 = {"boundary_violations": 2, "boundary_set": True, "evidence_preserved": True}
r5 = evaluate_tree(PERSISTENCE_TREE, ctx5)
print(f"Persistence x2: matched={r5.matched} — {r5.reason}")

# 6. Branch — notify failed
b = evaluate_branch(THREAT_POLICY_TREE, "B-NOTIFY-FAILED", ctx1)
print(f"\nBranch B-NOTIFY-FAILED: action={b.action.value} next={b.next_steps}")

# 7. Branch — boundary unclear
b2 = evaluate_branch(PERSISTENCE_TREE, "B-BOUNDARY-UNCLEAR", ctx4)
print(f"Branch B-BOUNDARY-UNCLEAR: action={b2.action.value} next={b2.next_steps}")
```

---

## Composition — Policies Compose Into a Larger Tree

Policies don't run in isolation. They compose:

```
Case arrives
  → Evaluate ALL policy trees (threat, persistence, harm, drift, grounding, etc.)
  → Collect matched trees
  → If 0 matched → NO_POLICY → HUMAN_REVIEW
  → If 1 matched → Run its operations + branches
  → If 2+ matched → Compose:
      - Merge operations (dedupe, order by safety first, preserve before verify)
      - If actions conflict (DENY vs ALLOW) → CONFLICT → HUMAN_REVIEW
      - If actions agree (both REFER) → Run merged operations once, not twice
  → Log which trees fired, which branches taken, which operations ran
```

```python
# src/policy/compose.py
from src.policy.policy_tree import evaluate_tree, TreeEvaluation, ImplAction

def evaluate_all_policies(trees: list, context: dict) -> dict:
    results = []
    for tree in trees:
        r = evaluate_tree(tree, context)
        if r.matched:
            results.append(r)
    if not results:
        return {"status": "NO_POLICY", "matched": [], "action": None,
                "next_steps": ["No policy tree fired. HUMAN_REVIEW. Do not assume ALLOW."],
                "requires_human": True}
    actions = {r.action for r in results}
    # Conflict: DENY + ALLOW at same time
    if ImplAction.DENY in actions and len(actions) > 1:
        return {"status": "CONFLICT", "matched": results, "action": ImplAction.DENY,
                "next_steps": ["CONFLICT: DENY + ALLOW both fired. HUMAN_REVIEW. Do not pick one silently."],
                "requires_human": True}
    # Merge operations — dedupe by action+instruction, safety first
    merged_ops = []
    seen = set()
    for r in results:
        for op in r.operations:
            key = (op.action, op.instruction)
            if key not in seen:
                seen.add(key); merged_ops.append(op)
    # Safety first, preserve second
    order_map = {"SAFETY": 0, "PRESERVE": 1, "DOCUMENT": 2}
    merged_ops.sort(key=lambda o: (order_map.get(o.action, 99), o.order))
    # Merge next steps
    merged_steps = []
    for r in results:
        merged_steps.extend(r.next_steps)
    # Highest priority action: DENY > REFER > REQUIRE > ALLOW_WITH_LIMITS > ALLOW
    priority = {ImplAction.DENY: 5, ImplAction.REFER: 4, ImplAction.REQUIRE: 3, ImplAction.LIMIT: 2, ImplAction.ALLOW_WITH_LIMITS: 1, ImplAction.ALLOW: 0}
    top_action = max(actions, key=lambda a: priority.get(a, 0))
    return {"status": "MATCH", "matched": results, "action": top_action,
            "operations": merged_ops, "next_steps": merged_steps,
            "requires_human": top_action in (ImplAction.DENY, ImplAction.REFER, ImplAction.REQUIRE)}
```

---

## What This Gives You

| Hidden tree (prose policy) | Explicit tree (this code) |
| --- | --- |
| "If threat, escalate" — what counts as threat? | Trigger: `threat_received=True` + Condition: `verbatim_present=True` + `severity in [HIGH, CRITICAL]` |
| "If 3 violations, escalate" — what if boundary unclear? | Branch `B-BOUNDARY-UNCLEAR` → REQUIRE boundary documentation, prior contacts don't count |
| "Also follow safety rules" — which ones? | `additional_rules`: R1-SAFETY, G-NEG, CUSTODY-LOG — each with `on_fail` action |
| "Notify reviewer" — what if reviewer unreachable? | Branch `B-NOTIFY-FAILED` → try second reviewer → supervisor → never downgrade to LOG_ONLY |
| "24h passed, no review" — what then? | Branch `B-TIMEOUT` → escalate to supervisor, log timeout, keep report open |
| Two policies fire, opposite actions | `evaluate_all_policies` → CONFLICT → HUMAN_REVIEW, never pick silently |
| "Policy says X" — prove it | `TreeEvaluation` logs trigger, conditions, branch, operations, next_steps — auditable |

**Policy is not a rule. Policy is a tree: Trigger X, under Conditions C, implement Y, with Rules R, via Operations O, with Branches D for every failure.**

---

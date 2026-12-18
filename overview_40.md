Most policies are never written down.** They live in precedents.

A precedent says: "In cases like this, we did X."
An implicit policy says: "In cases like this, we *always* do X, under conditions C, with operations O."

If we don't derive implicit policies explicitly, the registry will only hold the *written* policies, and the *real* policies — the ones actually used — will stay hidden in precedent history, un-auditable, un-challengeable, and impossible to conflict-check.

So: **implicit policies are derivable from precedents, but they are not precedents.** They must be *constructed, validated, and approved* before they become policy.

---

## Implicit vs Explicit Policy

|  | Explicit Policy | Implicit Policy | Precedent |
| --- | --- | --- | --- |
| **Where it lives** | Written, versioned, approved | Nowhere written — in behavior | In precedent store |
| **Form** | Tree: Trigger + Conditions + Implementation + Operations + Branches | Tree, but hidden — must be inferred | One case: fingerprint + outcome + evidence |
| **Authority** | Approved by 2 approvers | **No authority yet** — inferred, not approved | Authority = that one case's outcome |
| **How to get it** | Author writes it | **Mine from precedents** → construct candidate → validate → human approves → becomes explicit | Learn from observed |
| **Danger if ignored** | — | System follows it without knowing it, can't conflict-check it | — |
| **Danger if auto-promoted** | — | Inferred pattern may be coincidence, bias, or 1 case → becomes policy with no human check | — |

**Rule: Implicit policy is NEVER auto-promoted.** It is a *candidate*. It becomes explicit only after: (1) evidence threshold, (2) validation gates, (3) human approval with separation of duties.

---

## How Implicit Policies Are Derivable — The 5 Steps

```
Precedents (n cases, same outcome)
  ↓ 1. CLUSTER — group by fingerprint similarity
  ↓ 2. EXTRACT — find common Trigger + Conditions + Implementation + Operations
  ↓ 3. MEASURE — support, confidence, scope, diversity (is this real or coincidence?)
  ↓ 4. CONSTRUCT — build candidate PolicyTree (Trigger X + Conditions C + Y + O + D)
  ↓ 5. VALIDATE — grounding + rules + adversarial + bias + conflict vs explicit policies
  ↓ 6. APPROVE — human approves (not creator), with reason → becomes EXPLICIT policy in registry
```

### Step 1: Cluster — Which precedents belong together?

Group by: jurisdiction + actor_type + causation_pattern + severity band + outcome. If outcomes differ within a cluster, **do not derive a policy** — that's a conflict, not a pattern.

### Step 2: Extract — What is common?

| Policy part | Where it comes from in precedents |
| --- | --- |
| **Trigger X** | What event / threshold was present in *all* cases in cluster? e.g. `threat_received=True` in 8/8 cases |
| **Conditions C** | What fingerprint fields are *same* across cluster? e.g. `jurisdiction=EU` in 8/8, `severity=HIGH` in 7/8 |
| **Implementation Y** | What action was taken in *all* cases? e.g. `REFER` in 8/8, `DENY` in 0/8 |
| **Operations O** | What steps were logged in custody / audit in *all* cases? e.g. `PRESERVE` in 8/8, `NOTIFY` in 7/8 |
| **Branches D** | What happened when Y failed? e.g. in 2 cases, `NOTIFY` failed → `second reviewer` branch taken |

### Step 3: Measure — Is this real?

| Metric | Formula | Threshold to propose candidate |
| --- | --- | --- |
| **Support** | `n_cluster / n_total_precedents` | ≥ 5 cases in cluster (not 1, not 2) |
| **Confidence** | `n_same_outcome / n_cluster` | ≥ 0.8 — at least 80% same outcome, else it's not a pattern |
| **Trigger coverage** | `n_trigger_present / n_cluster` | = 1.0 — trigger must be in *all* cases, else trigger is wrong |
| **Condition stability** | For each condition, `n_condition_true / n_cluster` | ≥ 0.8 — if a condition is only true in 50% of cases, it's not a condition, it's coincidence |
| **Scope** | `ONE / SOME / MOST / ALL` from cluster size + denominator | If n=5 with no denominator, scope = SOME max, never MOST/ALL |
| **Diversity** | How many jurisdictions / actor types / time periods in cluster? | If all 5 cases are same jurisdiction + same month + same reviewer, flag `LOW_DIVERSITY` — may be reviewer habit, not policy |

### Step 4: Construct — Build Candidate Tree

Candidate tree has `status = CANDIDATE`, `confidence`, `support`, `derived_from` (list of precedent IDs), and `needs_approval = True`. It is **not** in the registry yet. It cannot be used to decide cases.

### Step 5: Validate — Same Gates as Everything Else

Candidate must pass: Grounding (is trigger / condition grounded in Observed?), Rules (does implementation violate R1-R7?), Adversarial (can CA refute it?), Bias (does it depend on protected attributes?), Conflict (does it contradict an explicit policy?).

If it fails any gate → **reject candidate**, log reason, do not propose again until new precedents arrive.

---

## File: `src/policy/implicit.py` — Derive Implicit Policy from Precedents

```python
# src/policy/implicit.py
# Implicit Policy Derivation: Precedents -> Candidate PolicyTree
# NEVER auto-promote. Candidate -> Validate -> Human Approve -> Explicit.

from dataclasses import dataclass, field
from collections import Counter
from src.policy.policy_tree import (
    PolicyTree, Trigger, TriggerType, Condition, Implementation, ImplAction,
    AdditionalRule, OperationStep, TreeBranch,
)

@dataclass
class PrecedentForMining:
    precedent_id: str
    fingerprint: dict  # {jurisdiction, actor_type, severity, causation_pattern, modality, scope, ...}
    facts: dict[str, bool] = field(default_factory=dict)  # {duty_exists, witness_present, threat_received, ...}
    outcome_action: str = ""  # "ALLOW" / "DENY" / "REFER" / "REQUIRE" / "LIMIT"
    operations: list[str] = field(default_factory=list)  # ["PRESERVE", "DOCUMENT", "NOTIFY", ...] from custody/audit
    timestamp: str = ""

@dataclass
class CandidatePolicy:
    tree: PolicyTree
    # Evidence for candidate
    support: int = 0  # n in cluster
    confidence: float = 0.0  # n_same_outcome / n_cluster
    trigger_coverage: float = 0.0
    condition_stability: dict[str, float] = field(default_factory=dict)
    derived_from: list[str] = field(default_factory=list)  # precedent IDs
    # Warnings
    warnings: list[str] = field(default_factory=list)
    # Status — CANDIDATE only. Never ACTIVE until human approves.
    status: str = "CANDIDATE"
    needs_approval: bool = True
    # What would make it stronger?
    missing_for_promotion: list[str] = field(default_factory=list)

# --- 1. CLUSTER ---

def cluster_precedents(precedents: list[PrecedentForMining]) -> dict[tuple, list[PrecedentForMining]]:
    """Group by (jurisdiction, actor_type, causation_pattern, outcome_action).
    If outcomes differ within a fingerprint group, they will be in different clusters — that's correct,
    because a policy must have ONE implementation. Mixed outcomes = no policy, it's a conflict."""
    clusters: dict[tuple, list[PrecedentForMining]] = {}
    for p in precedents:
        key = (
            p.fingerprint.get("jurisdiction", ""),
            p.fingerprint.get("actor_type", ""),
            p.fingerprint.get("causation_pattern", ""),
            p.outcome_action,
        )
        clusters.setdefault(key, []).append(p)
    return clusters

# --- 2. EXTRACT + 3. MEASURE + 4. CONSTRUCT ---

def derive_candidate(cluster_key: tuple, cluster: list[PrecedentForMining],
                     min_support: int = 5, min_confidence: float = 0.8) -> CandidatePolicy | None:
    """Derive ONE candidate policy from ONE cluster. Returns None if cluster is too weak."""
    n = len(cluster)
    # Support threshold — 1 case is anecdote, not policy. 2-4 is weak. 5+ is candidate.
    if n < min_support:
        return None
    # Confidence — in this clustering, all have same outcome by construction, so confidence = 1.0
    # But if caller clustered differently (e.g. without outcome), check here:
    outcomes = Counter(p.outcome_action for p in cluster)
    most_common_outcome, most_count = outcomes.most_common(1)[0]
    confidence = most_count / n
    if confidence < min_confidence:
        return None
    # Trigger extraction — what fact is True in ALL cases? That's the trigger candidate.
    # Facts like threat_received, harm_occurred, boundary_violated, precedent_drifted
    fact_keys = set()
    for p in cluster:
        fact_keys.update(p.facts.keys())
    trigger_candidates = []
    for fk in sorted(fact_keys):
        coverage = sum(1 for p in cluster if p.facts.get(fk) is True) / n
        if coverage == 1.0:
            trigger_candidates.append((fk, coverage))
    # If no fact is in all cases, trigger is not a single fact — use STATE trigger from fingerprint
    # e.g. "severity=HIGH" as state trigger
    if not trigger_candidates:
        # Fallback: use most common fingerprint field as state trigger
        # For this example, use severity
        severities = Counter(p.fingerprint.get("severity", "") for p in cluster)
        sev, sev_count = severities.most_common(1)[0]
        trigger = Trigger(trigger_id="TRG-DERIVED", trigger_type=TriggerType.STATE,
            event=f"severity={sev}", description=f"Derived: severity={sev} in {sev_count}/{n} cases. Trigger is weak — no single fact in all cases.")
        trigger_coverage = sev_count / n
    else:
        # Use first trigger candidate (most specific fact)
        fk, cov = trigger_candidates[0]
        trigger = Trigger(trigger_id="TRG-DERIVED", trigger_type=TriggerType.EVENT,
            event=fk, description=f"Derived: {fk}=True in {n}/{n} cases.")
        trigger_coverage = cov
    # Conditions extraction — fingerprint fields that are SAME in >=80% of cluster
    condition_stability: dict[str, float] = {}
    conditions: list[Condition] = []
    for field in ["jurisdiction", "actor_type", "severity", "causation_pattern", "modality", "scope"]:
        values = Counter(p.fingerprint.get(field, "") for p in cluster)
        most_val, most_n = values.most_common(1)[0]
        stability = most_n / n
        condition_stability[field] = stability
        if stability >= 0.8 and most_val:
            conditions.append(Condition(condition_id=f"C-{field.upper()}", field=field, operator="==", value=most_val,
                description=f"Derived: {field}={most_val} in {most_n}/{n} cases ({stability:.0%})."))
    # Facts as conditions — facts True in >=80% but not 100% (100% = trigger, not condition)
    for fk in sorted(fact_keys):
        coverage = sum(1 for p in cluster if p.facts.get(fk) is True) / n
        if 0.8 <= coverage < 1.0:
            condition_stability[f"fact:{fk}"] = coverage
            conditions.append(Condition(condition_id=f"C-FACT-{fk.upper()}", field=fk, operator="==", value=True,
                description=f"Derived: {fk}=True in {int(coverage*n)}/{n} cases."))
    # Implementation — outcome action from cluster
    try:
        impl_action = ImplAction(most_common_outcome)
    except ValueError:
        impl_action = ImplAction.REFER  # fallback: unknown outcome -> REFER, never ALLOW
    # Operations — steps present in >=80% of cluster, in most common order
    op_counts = Counter()
    for p in cluster:
        for op in set(p.operations):  # dedupe per precedent
            op_counts[op] += 1
    # Order: by first occurrence in most precedents — simplified: use count order, safety first
    op_order_map = {"SAFETY": 0, "PRESERVE": 1, "DOCUMENT": 2, "VERIFY": 3, "NOTIFY": 4, "ESCALATE": 5, "LOG_CUSTODY": 6, "CREATE_REPORT": 7}
    common_ops = [op for op, cnt in op_counts.items() if cnt / n >= 0.8]
    common_ops.sort(key=lambda o: op_order_map.get(o, 99))
    operations = [
        OperationStep(step_id=f"O-{i+1}", order=i+1, action=op,
            instruction=f"Derived: {op} in {op_counts[op]}/{n} cases. See precedent operations for exact wording.",
            role_required="REVIEWER", deadline="SAME_DAY", evidence_required=f"{op} evidence")
        for i, op in enumerate(common_ops)
    ]
    # Warnings — diversity, scope, trigger weakness
    warnings: list[str] = []
    jurisdictions = {p.fingerprint.get("jurisdiction", "") for p in cluster}
    if len(jurisdictions) == 1:
        warnings.append("LOW_DIVERSITY: All cases from one jurisdiction. May be local habit, not general policy. Test on other jurisdictions before promoting.")
    # Time diversity — if all cases in same month, flag
    months = {p.timestamp[:7] for p in cluster if p.timestamp}
    if len(months) == 1:
        warnings.append("LOW_TIME_DIVERSITY: All cases from same month. May be temporary practice, not policy.")
    # Scope — n=5 with no denominator = SOME max
    if n < 10:
        warnings.append(f"SMALL_SUPPORT: n={n}. Scope is SOME max. Do not promote as MOST/ALL policy without larger denominator.")
    if trigger_coverage < 1.0:
        warnings.append(f"WEAK_TRIGGER: Trigger coverage {trigger_coverage:.0%} < 100%. Trigger may be wrong. Human must confirm trigger.")
    # Missing for promotion
    missing = []
    if warnings:
        missing.append("Review warnings (diversity / scope / trigger) and document resolution.")
    missing.append("Human approval by 2 approvers, neither is creator of precedents in cluster.")
    missing.append("Conflict check vs explicit policies — must pass before promotion.")
    # Construct candidate tree
    tree = PolicyTree(
        policy_id=f"POL-IMPLICIT-{cluster_key[0]}-{cluster_key[1]}-{cluster_key[2]}-{most_common_outcome}".upper().replace(" ", "_")[:60],
        version="v0-CANDIDATE",
        title=f"Implicit (derived): {cluster_key} -> {most_common_outcome} (n={n})",
        trigger=trigger,
        conditions=conditions,
        implementation=Implementation(
            action=impl_action,
            reason=f"Derived from {n} precedents with same outcome {most_common_outcome}. Candidate only — needs approval.",
            additional_rules=[
                AdditionalRule(rule_id="CANDIDATE-NOT-ACTIVE", description="Candidate is NOT active. Cannot be used to decide cases until approved.", on_fail="STOP"),
            ],
            next_steps=[f"Derived from precedents: {', '.join(p.precedent_id for p in cluster)}",
                        "Next: Validate (grounding + rules + adversarial + bias + conflict) then human approve."],
        ),
        operations=operations,
        branches=[
            TreeBranch(branch_id="B-CANDIDATE-REJECT", condition="Human rejects candidate",
                action=ImplAction.REFER,
                next_steps=["Candidate rejected. Do NOT use as policy.", "Log rejection reason. Do not re-propose until new precedents arrive."]),
        ],
        is_active=False,  # Candidate is NOT active
    )
    return CandidatePolicy(
        tree=tree, support=n, confidence=confidence, trigger_coverage=trigger_coverage,
        condition_stability=condition_stability,
        derived_from=[p.precedent_id for p in cluster],
        warnings=warnings, status="CANDIDATE", needs_approval=True,
        missing_for_promotion=missing,
    )

def derive_all_candidates(precedents: list[PrecedentForMining],
                         min_support: int = 5, min_confidence: float = 0.8) -> list[CandidatePolicy]:
    clusters = cluster_precedents(precedents)
    out = []
    for key, cluster in clusters.items():
        cand = derive_candidate(key, cluster, min_support=min_support, min_confidence=min_confidence)
        if cand:
            out.append(cand)
    return out

# --- 5. VALIDATE CANDIDATE ---

def validate_candidate(candidate: CandidatePolicy, explicit_policies: list[PolicyTree]) -> tuple[bool, list[str]]:
    """Validate candidate before human approval. Returns (passed, reasons)."""
    reasons: list[str] = []
    # 1. Support / confidence already checked in derive, re-check
    if candidate.support < 5:
        reasons.append(f"Support too low: n={candidate.support} < 5. Need more precedents.")
    if candidate.confidence < 0.8:
        reasons.append(f"Confidence too low: {candidate.confidence:.0%} < 80%. Outcomes mixed — not a policy.")
    # 2. Trigger coverage
    if candidate.trigger_coverage < 1.0:
        reasons.append(f"Trigger coverage {candidate.trigger_coverage:.0%} < 100%. Trigger may be wrong — human must confirm.")
    # 3. Conflict vs explicit policies — same conditions but opposite action = conflict
    for explicit in explicit_policies:
        if not explicit.is_active:
            continue
        # Simple conflict: same trigger event + same jurisdiction condition + opposite action
        if (candidate.tree.trigger and explicit.trigger and candidate.tree.trigger.event == explicit.trigger.event
            and candidate.tree.implementation and explicit.implementation
            and candidate.tree.implementation.action != explicit.implementation.action):
            # Check if conditions overlap (same jurisdiction)
            cand_juris = next((c.value for c in candidate.tree.conditions if c.field == "jurisdiction"), None)
            exp_juris = next((c.value for c in explicit.conditions if c.field == "jurisdiction"), None)
            if cand_juris == exp_juris:
                reasons.append(f"CONFLICT vs explicit {explicit.policy_id} {explicit.version}: same trigger '{candidate.tree.trigger.event}', same jurisdiction {cand_juris}, opposite action {candidate.tree.implementation.action.value} vs {explicit.implementation.action.value}. Human must resolve before promotion.")
    # 4. Bias — candidate must not depend on protected attributes
    # Fingerprint fields in conditions are checked — if any condition field is protected, reject
    protected = {"race", "gender", "religion", "ethnicity", "national_origin", "sexual_orientation"}
    for cond in candidate.tree.conditions:
        if cond.field.lower() in protected:
            reasons.append(f"BIAS: Condition uses protected attribute '{cond.field}'. Reject. Policy must never depend on protected attributes.")
    # 5. Warnings are not auto-fail, but low diversity + small support together = fail
    if candidate.support < 10 and any("LOW_DIVERSITY" in w for w in candidate.warnings):
        reasons.append("LOW_DIVERSITY + SMALL_SUPPORT: Candidate is likely local habit / reviewer habit, not policy. Need more diverse precedents before promotion.")
    return len(reasons) == 0, reasons
```

---

## Test — Derive from 8 Precedents, Reject from 2

```python
# test_implicit.py
from src.policy.implicit import PrecedentForMining, derive_all_candidates, validate_candidate
from src.policy.policy_tree import PolicyTree, Trigger, TriggerType, Condition, Implementation, ImplAction

# 8 precedents: EU, org, threat, HIGH, REFER — consistent pattern
precedents = []
for i in range(8):
    precedents.append(PrecedentForMining(
        precedent_id=f"PREC-2026-{i+1:03d}",
        fingerprint={"jurisdiction": "EU", "actor_type": "org", "severity": "HIGH",
                     "causation_pattern": "threat", "modality": "direct", "scope": "ONE"},
        facts={"threat_received": True, "duty_exists": True, "witness_present": i < 7},  # witness in 7/8 = condition, not trigger
        outcome_action="REFER",
        operations=["SAFETY", "PRESERVE", "DOCUMENT", "NOTIFY", "LOG_CUSTODY"],
        timestamp=f"2026-0{1 + (i % 3)}-15",  # spread across 3 months, not 1
    ))
# 2 precedents: EU, org, threat, LOW, ALLOW — too few to derive, should be ignored
for i in range(2):
    precedents.append(PrecedentForMining(
        precedent_id=f"PREC-LOW-{i+1}",
        fingerprint={"jurisdiction": "EU", "actor_type": "org", "severity": "LOW",
                     "causation_pattern": "threat", "modality": "direct", "scope": "ONE"},
        facts={"threat_received": True},
        outcome_action="ALLOW",
        operations=["DOCUMENT"],
        timestamp="2026-01-10",
    ))

candidates = derive_all_candidates(precedents, min_support=5)
print(f"Candidates: {len(candidates)} (expect 1 — the 8-case cluster, not the 2-case cluster)")
for c in candidates:
    print(f"\nCandidate: {c.tree.policy_id} v={c.tree.version} status={c.status} active={c.tree.is_active}")
    print(f"  Support: {c.support} Confidence: {c.confidence:.0%} Trigger coverage: {c.trigger_coverage:.0%}")
    print(f"  Trigger: {c.tree.trigger.event} ({c.tree.trigger.trigger_type.value}) — {c.tree.trigger.description}")
    print(f"  Conditions:")
    for cond in c.tree.conditions:
        print(f"    {cond.condition_id}: {cond.field} == {cond.value} — {cond.description}")
    print(f"  Implementation: {c.tree.implementation.action.value} — {c.tree.implementation.reason}")
    print(f"  Operations: {[o.action for o in c.tree.operations]}")
    print(f"  Derived from: {c.derived_from}")
    print(f"  Warnings: {c.warnings}")
    print(f"  Missing for promotion: {c.missing_for_promotion}")
    # Validate vs no explicit policies
    passed, reasons = validate_candidate(c, explicit_policies=[])
    print(f"  Validate (no explicit): passed={passed} reasons={reasons}")
    # Validate vs conflicting explicit policy (same trigger, opposite action)
    explicit = PolicyTree(
        policy_id="POL-EXPLICIT-001", version="v1", is_active=True,
        trigger=Trigger(trigger_id="T", trigger_type=TriggerType.EVENT, event="threat_received"),
        conditions=[Condition(condition_id="C-J", field="jurisdiction", operator="==", value="EU")],
        implementation=Implementation(action=ImplAction.ALLOW, reason="Explicit allows threats"),
    )
    passed2, reasons2 = validate_candidate(c, explicit_policies=[explicit])
    print(f"  Validate (vs conflicting explicit ALLOW): passed={passed2}")
    for r in reasons2:
        print(f"    - {r}")

# Expect:
# - 1 candidate, support 8, confidence 100%, trigger threat_received 100%
# - Conditions: jurisdiction=EU, actor_type=org, severity=HIGH, causation=threat, modality=direct, scope=ONE, fact witness_present (7/8)
# - Implementation REFER, operations SAFETY/PRESERVE/DOCUMENT/NOTIFY/LOG_CUSTODY
# - Warnings: LOW_DIVERSITY? No — 1 jurisdiction only -> LOW_DIVERSITY warning (correct, all EU)
# - Validate no explicit: passes? Support 8 + trigger 100% + no conflict -> passes, but warnings remain for human
# - Validate vs conflicting: FAILS with CONFLICT reason
```

---

## What Implicit Policies Can and Cannot Do

| Can | Cannot |
| --- | --- |
| **Be derived** from ≥5 precedents with same outcome, same trigger, stable conditions | Be derived from 1-2 cases — that's anecdote, not policy |
| **Be constructed** as a candidate tree with trigger, conditions, implementation, operations | Be used to decide cases as candidate — `is_active=False`, `status=CANDIDATE` |
| **Be validated** against grounding, rules, adversarial, bias, conflict | Be auto-promoted — human approval required, with separation of duties |
| **Reveal hidden policy** — "we always REFER threats in EU, we just never wrote it down" | Reveal *why* — precedents show *what* was done, not *why*. Human must supply reason on approval. |
| **Be rejected** — if conflict, bias, low diversity, weak trigger | Be re-proposed immediately after rejection — need new precedents |
| **Be superseded** — once explicit, it goes through normal policy lifecycle (v1 → v2) | Be edited silently — candidate → explicit is a new version, with audit |

### The 3 Questions Human Must Answer on Approval

1. **Is trigger correct?** "Is `threat_received` really the trigger, or is it `severity=HIGH` + `threat` together? Would this policy fire correctly on a new case?"
2. **Are conditions complete?** "Is `witness_present` really a condition, or was it coincidence in 7/8 cases? If a new case has no witness, should policy still fire?"
3. **Is implementation right?** "Should we *always* REFER threats in EU/HIGH, or was REFER correct in those 8 cases for other reasons? What would make us DENY instead?"

If human can't answer those 3, **do not approve**. Candidate stays candidate. That's not failure — that's the system working. A candidate that stays candidate is better than a bad policy that becomes explicit.

---
**Registry** — `src/policy/registry.py` + FastAPI:
- `POST /policies/trees` — register explicit tree (with 2 approvers, custody log)
- `POST /policies/candidates` — register candidate derived from precedents (not active)
- `POST /policies/candidates/{id}/approve` — candidate → explicit v1 (separation of duties, human reason required)
- `POST /policies/candidates/{id}/reject` — candidate rejected, log reason, do not re-propose
- `GET /policies` — list explicit + candidates, with status, support, confidence
- `POST /policies/evaluate` — evaluate all trees (explicit only) for a case, with conflict check

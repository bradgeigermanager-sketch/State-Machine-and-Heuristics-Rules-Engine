# Canonical Contracts Proposal

**Status:** Proposed; not yet implemented  
**Purpose:** Define a small set of composable contracts that connect lifecycle, distributed coordination, decision, governance, execution, evidence, and learning.

The examples are conceptual JSON-like contracts. They are not yet a finalized JSON Schema or Python API.

## 1. Design rules

- Use stable IDs and explicit schema versions.
- Keep identity, state, evidence, authority, decision, and execution separate.
- Preserve unknown values; do not coerce missing data to false, zero, or success.
- Use UTC timestamps with explicit event-time versus record-time semantics.
- Use typed units and normalized numeric representations.
- Make every policy, heuristic, transition table, and domain profile versioned.
- Store append-only events; derive current snapshots from event history.
- Keep domain-specific enums out of the universal core where possible.

## 2. Core contracts

### 2.1 Event

```json
{
  "event_id": "evt:stable-id",
  "schema_version": "1.0",
  "event_type": "object.updated",
  "occurred_at": "2026-12-23T22:00:00Z",
  "recorded_at": "2026-12-23T22:00:02Z",
  "actor": {"type": "device", "id": "device:123"},
  "subject": {"type": "document", "id": "doc:456", "namespace": "vault:789"},
  "causation_id": "evt:parent-or-null",
  "correlation_id": "trace:123",
  "source": {"system": "sync-agent", "version": "2.1"},
  "payload": {},
  "evidence_refs": []
}
```

An event is an immutable statement that something was reported or occurred. It is not automatically true merely because it was received.

### 2.2 State snapshot

```json
{
  "subject": {"type": "document", "id": "doc:456", "namespace": "vault:789"},
  "snapshot_version": "42",
  "dimensions": {
    "lifecycle": "ACTIVE",
    "consistency": "CONVERGED",
    "knowledge_freshness": "FRESH",
    "trust": "VERIFIED",
    "case": "NONE",
    "execution": "IDLE"
  },
  "as_of": "2026-12-23T22:00:02Z",
  "derived_from_event_ids": ["evt:stable-id"]
}
```

State dimensions are profile-defined. A dimension may be absent when irrelevant; absence is not equivalent to a positive state.

### 2.3 Transition proposal

```json
{
  "transition_id": "tr:123",
  "subject_id": "doc:456",
  "dimension": "lifecycle",
  "from": "DRAFT",
  "to": "ACTIVE",
  "trigger_event_id": "evt:stable-id",
  "expected_snapshot_version": "41",
  "guard_results": [],
  "authority_ref": "authority:publish",
  "policy_refs": ["policy:publish@3"],
  "consistency_context": {"causal_version": "deviceA:7"},
  "status": "PROPOSED"
}
```

A commit must use compare-and-swap or an equivalent concurrency-safe mechanism. Rejected proposals retain reasons and do not mutate the authoritative snapshot.

### 2.4 Evidence item

```json
{
  "evidence_id": "ev:123",
  "claim_id": "claim:456",
  "content_hash": "sha256:...",
  "source": {"id": "source:1", "tier": "PRIMARY"},
  "observed_at": "2026-12-23T20:00:00Z",
  "acquired_at": "2026-12-23T20:05:00Z",
  "valid_for": {"jurisdiction": "US", "subject_id": "entity:9"},
  "provenance": {"method": "direct-record", "parent_evidence_ids": []},
  "grounding": [
    {"type": "G-SRC", "result": "PASS", "reason": "Original record"},
    {"type": "G-TEMP", "result": "NOT_APPLICABLE", "reason": "Stable historical fact"}
  ]
}
```

A grounding check result has three-valued semantics: `PASS`, `FAIL`, or `NOT_APPLICABLE`; `UNKNOWN` may be used when the check is relevant but cannot be completed. Only applicable passing checks contribute positive support.

### 2.5 Rule / heuristic / policy

```json
{
  "id": "rule:example",
  "version": 1,
  "kind": "RULE",
  "scope": {"domain": "example", "namespace": "*"},
  "enabled": true,
  "priority": 100,
  "when": {"all": []},
  "then": {"effect": "PROPOSE_HOLD"},
  "validity": {"from": "2026-01-01T00:00:00Z", "until": null},
  "provenance": {"author": "system", "rationale": "Example"}
}
```

The `kind` must distinguish `RULE`, `HEURISTIC`, `POLICY`, `CONSTRAINT`, and `OBJECTIVE`. A heuristic may emit a score or signal; only an authorized policy/decision path can produce a binding prohibition or permission.

### 2.6 Decision record

```json
{
  "decision_id": "dec:123",
  "input_snapshot_id": "snapshot:42",
  "candidate_ids": ["candidate:A", "candidate:B"],
  "rejected": [{"candidate_id": "candidate:C", "reason_code": "HARD_CONSTRAINT"}],
  "policy_versions": ["policy:safety@4", "policy:privacy@2"],
  "objective_version": "objective:cost-risk@1",
  "method": "LEXICOGRAPHIC",
  "result": "HUMAN_REVIEW_REQUIRED",
  "selected_candidate_id": null,
  "uncertainty": {"level": "MATERIAL", "reasons": ["Evidence incomplete"]},
  "explanation_refs": ["explanation:123"]
}
```

The decision result is allowed to be abstention, infeasibility, or escalation. Do not force a selection when evidence or authority is insufficient.

### 2.7 Authorization envelope

```json
{
  "authorization_id": "auth:123",
  "action": "publish",
  "autonomy_level": "L3",
  "authorized_by": ["role:reviewer"],
  "delegation_ref": null,
  "approval_requirements": ["human_approval"],
  "override": {"allowed": true, "deadline": null},
  "reversibility": "REVERSIBLE",
  "scope": {"subject_id": "doc:456"},
  "policy_refs": ["policy:publish@3"]
}
```

Autonomy level applies to a defined action, actor, context, and time window. It must be revalidated at execution time.

### 2.8 Execution record

```json
{
  "execution_id": "exec:123",
  "decision_id": "dec:123",
  "authorization_id": "auth:123",
  "idempotency_key": "publish:doc:456:v42",
  "status": "SUCCEEDED",
  "attempt": 1,
  "started_at": "2026-12-23T22:01:00Z",
  "completed_at": "2026-12-23T22:01:01Z",
  "effects": [],
  "compensation_ref": null,
  "error": null
}
```

Use explicit statuses such as `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, `TIMED_OUT`, `CANCELLED`, `COMPENSATING`, and `COMPENSATED`. A timeout does not prove that the external side effect did not occur.

### 2.9 Learning candidate

```json
{
  "candidate_id": "learn:123",
  "source_observation_ids": ["obs:1", "obs:2"],
  "extracted_pattern": {},
  "unknown_dimensions": [],
  "grounding_report_ref": "grounding:123",
  "adversarial_report_ref": "challenge:123",
  "outcome_evidence_refs": ["ev:outcome"],
  "status": "UNPROVEN",
  "promotion_decision": null
}
```

Promotion creates a new versioned precedent; it never rewrites the observations or earlier precedent versions.

## 3. Conflict-resolution protocol

When multiple rules or policies match:

1. Evaluate scope and validity.
2. Enforce authorization and hard prohibitions.
3. Evaluate mandatory requirements and safety invariants.
4. Resolve explicit policy conflicts using a declared, jurisdiction-aware precedence model.
5. If conflict remains unresolved, abstain and escalate.
6. Evaluate preferences and heuristics only among feasible candidates.
7. Combine compatible actions; reject incompatible action sets.
8. Record all matched, skipped, rejected, and applied rules.

Do not rely on one ambiguous convention such as "first match wins" or "highest severity wins." Those are possible domain strategies, not universal semantics. A rule set must declare its conflict strategy and define what happens when priorities tie.

## 4. Versioning and compatibility

- Schema version is separate from policy version and engine version.
- Changes to semantics require a major contract version or explicit migration.
- Additive optional fields may be minor changes.
- Unknown fields should be preserved where safe; unknown enum values must not be silently mapped to a permissive default.
- Legacy adapters must record which legacy interpretation they applied.
- Every persisted decision must remain interpretable using its referenced historical policy and engine versions.

## 5. Open design decisions

These require explicit decisions before production implementation:
- event store and snapshot persistence strategy;
- causal metadata format per domain;
- policy precedence and conflict semantics per profile;
- canonical unit and numeric precision conventions;
- identity and namespace strategy;
- approval identity and delegation revocation semantics;
- retention and privacy requirements for audit / evidence;
- learning promotion thresholds and independent-review roles.

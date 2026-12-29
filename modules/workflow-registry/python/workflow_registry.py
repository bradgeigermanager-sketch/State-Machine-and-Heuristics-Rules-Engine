"""Universal append-only workflow registry and transition gate reference model.

The module records workflow definitions, instances, evidence, authorizations,
and events. It does not authenticate actors or execute domain operations.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Iterable, Mapping, Sequence


EVIDENCE_DISPOSITIONS = {
    "SUPPORTS", "CONTRADICTS", "INCONCLUSIVE", "NOT_APPLICABLE",
    "NOT_PERFORMED", "UNAVAILABLE", "MISSING", "UNKNOWN",
}
GATE_OUTCOMES = {"ALLOW", "NEEDS_EVIDENCE", "BLOCKED", "REVIEW_REQUIRED"}


class RegistryError(ValueError):
    """Invalid registry operation or invariant violation."""


def _required(value: str, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RegistryError(f"{field_name} is required")
    return value.strip()


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _iso(value: str, field_name: str) -> str:
    value = _required(value, field_name)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise RegistryError(f"{field_name} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise RegistryError(f"{field_name} must include a timezone")
    return value


@dataclass(frozen=True)
class EvidenceRequirement:
    requirement_id: str
    accepted_dispositions: tuple[str, ...] = ("SUPPORTS",)
    allow_not_applicable: bool = False

    def __post_init__(self) -> None:
        _required(self.requirement_id, "requirement_id")
        if not self.accepted_dispositions:
            raise RegistryError("accepted_dispositions cannot be empty")
        if any(x not in EVIDENCE_DISPOSITIONS for x in self.accepted_dispositions):
            raise RegistryError("unknown evidence disposition")


@dataclass(frozen=True)
class TransitionRule:
    from_state: str
    to_state: str
    required_roles: tuple[str, ...] = ()
    evidence_requirements: tuple[EvidenceRequirement, ...] = ()
    requires_authorization: bool = False
    distinct_roles: tuple[tuple[str, str], ...] = ()
    review_required: bool = False

    def __post_init__(self) -> None:
        _required(self.from_state, "from_state")
        _required(self.to_state, "to_state")
        if self.from_state == self.to_state:
            raise RegistryError("self transitions must be explicitly modeled as events, not state edges")
        if len(set(self.required_roles)) != len(self.required_roles):
            raise RegistryError("required roles must be unique")
        for pair in self.distinct_roles:
            if len(pair) != 2 or pair[0] == pair[1]:
                raise RegistryError("distinct_roles entries must contain two different role names")


@dataclass(frozen=True)
class WorkflowDefinition:
    definition_id: str
    version: str
    initial_state: str
    states: tuple[str, ...]
    transitions: tuple[TransitionRule, ...]
    description: str = ""

    def __post_init__(self) -> None:
        for name in ("definition_id", "version", "initial_state"):
            _required(getattr(self, name), name)
        if not self.states or len(set(self.states)) != len(self.states):
            raise RegistryError("states must be non-empty and unique")
        if self.initial_state not in self.states:
            raise RegistryError("initial_state must be declared")
        for rule in self.transitions:
            if rule.from_state not in self.states or rule.to_state not in self.states:
                raise RegistryError("transition references an undeclared state")
        edges = [(r.from_state, r.to_state) for r in self.transitions]
        if len(set(edges)) != len(edges):
            raise RegistryError("duplicate transition edges are not allowed")


@dataclass(frozen=True)
class EvidenceRecord:
    evidence_id: str
    workflow_id: str
    requirement_id: str
    scope: str
    disposition: str
    source_ref: str
    actor_ref: str
    observed_at: str
    captured_at: str
    limitations: str = ""
    access_classification: str = "UNCLASSIFIED"
    integrity_digest: str | None = None

    def __post_init__(self) -> None:
        for name in ("evidence_id", "workflow_id", "requirement_id", "scope",
                     "source_ref", "actor_ref", "access_classification"):
            _required(getattr(self, name), name)
        if self.disposition not in EVIDENCE_DISPOSITIONS:
            raise RegistryError("invalid evidence disposition")
        _iso(self.observed_at, "observed_at")
        _iso(self.captured_at, "captured_at")


@dataclass(frozen=True)
class GateResult:
    outcome: str
    reasons: tuple[str, ...] = ()
    satisfied_requirements: tuple[str, ...] = ()
    unresolved_requirements: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.outcome not in GATE_OUTCOMES:
            raise RegistryError("invalid gate outcome")


def evaluate_transition(
    rule: TransitionRule,
    *,
    scope: str,
    actor_ref: str,
    actor_roles: Sequence[str],
    role_actors: Mapping[str, str],
    evidence: Sequence[EvidenceRecord],
    authorization: Mapping[str, str] | None = None,
    occurred_at: str,
) -> GateResult:
    """Pure evaluator; exact scope and requirement matching are mandatory."""
    _required(scope, "scope")
    _required(actor_ref, "actor_ref")
    _iso(occurred_at, "occurred_at")
    reasons: list[str] = []
    satisfied: list[str] = []
    unresolved: list[str] = []
    if not set(rule.required_roles) <= set(actor_roles):
        reasons.append("actor lacks one or more required roles")
        return GateResult("BLOCKED", tuple(reasons))
    for first, second in rule.distinct_roles:
        first_actor = role_actors.get(first)
        second_actor = role_actors.get(second)
        if first == "current_actor":
            first_actor = actor_ref
        if second == "current_actor":
            second_actor = actor_ref
        if not first_actor or not second_actor:
            reasons.append(f"role identity is missing for separation check: {first}, {second}")
            return GateResult("BLOCKED", tuple(reasons))
        if first_actor == second_actor:
            reasons.append(f"role separation violated: {first} must differ from {second}")
            return GateResult("BLOCKED", tuple(reasons))
    for requirement in rule.evidence_requirements:
        matching = [e for e in evidence
                    if e.requirement_id == requirement.requirement_id and e.scope == scope]
        if not matching:
            unresolved.append(requirement.requirement_id)
            reasons.append(f"missing evidence: {requirement.requirement_id}")
            continue
        dispositions = {e.disposition for e in matching}
        if "CONTRADICTS" in dispositions:
            reasons.append(f"contradictory evidence: {requirement.requirement_id}")
            return GateResult("BLOCKED", tuple(reasons), tuple(satisfied), tuple(unresolved))
        accepted = set(requirement.accepted_dispositions)
        if dispositions <= accepted and "SUPPORTS" in dispositions:
            satisfied.append(requirement.requirement_id)
            continue
        if (dispositions == {"NOT_APPLICABLE"} and requirement.allow_not_applicable
                and "NOT_APPLICABLE" in accepted):
            satisfied.append(requirement.requirement_id)
            continue
        unresolved.append(requirement.requirement_id)
        reasons.append(
            f"evidence unresolved for {requirement.requirement_id}: "
            + ", ".join(sorted(dispositions))
        )
    if rule.requires_authorization:
        if not authorization:
            reasons.append("required authorization is absent")
            return GateResult("BLOCKED", tuple(reasons), tuple(satisfied), tuple(unresolved))
        if authorization.get("scope") != scope:
            reasons.append("authorization scope does not exactly match workflow scope")
            return GateResult("BLOCKED", tuple(reasons), tuple(satisfied), tuple(unresolved))
        if authorization.get("to_state") != rule.to_state:
            reasons.append("authorization does not cover requested transition")
            return GateResult("BLOCKED", tuple(reasons), tuple(satisfied), tuple(unresolved))
        if authorization.get("status") != "ACTIVE":
            reasons.append("authorization is not active")
            return GateResult("BLOCKED", tuple(reasons), tuple(satisfied), tuple(unresolved))
        if authorization.get("recipient_ref") != actor_ref:
            reasons.append("authorization recipient does not match acting executor")
            return GateResult("BLOCKED", tuple(reasons), tuple(satisfied), tuple(unresolved))
        issued = authorization.get("issued_at")
        if not issued:
            reasons.append("authorization has no issue timestamp")
            return GateResult("BLOCKED", tuple(reasons), tuple(satisfied), tuple(unresolved))
        issued_dt = datetime.fromisoformat(_iso(issued, "authorization.issued_at").replace("Z", "+00:00"))
        occurred_dt = datetime.fromisoformat(_iso(occurred_at, "occurred_at").replace("Z", "+00:00"))
        if issued_dt > occurred_dt:
            reasons.append("authorization was issued after the requested transition")
            return GateResult("BLOCKED", tuple(reasons), tuple(satisfied), tuple(unresolved))
        expiry = authorization.get("expires_at")
        if not expiry:
            reasons.append("authorization has no expiry")
            return GateResult("BLOCKED", tuple(reasons), tuple(satisfied), tuple(unresolved))
        expiry_dt = datetime.fromisoformat(_iso(expiry, "authorization.expires_at").replace("Z", "+00:00"))
        if expiry_dt <= occurred_dt:
            reasons.append("authorization is expired")
            return GateResult("BLOCKED", tuple(reasons), tuple(satisfied), tuple(unresolved))
    if unresolved:
        return GateResult("NEEDS_EVIDENCE", tuple(reasons), tuple(satisfied), tuple(unresolved))
    if rule.review_required:
        return GateResult("REVIEW_REQUIRED", ("independent review is required",),
                          tuple(satisfied), ())
    return GateResult("ALLOW", tuple(reasons), tuple(satisfied), ())


class WorkflowRegistry:
    """SQLite-backed append-only reference registry.

    Supply a trusted, timezone-aware timestamp from the host for every action.
    """

    def __init__(self, database: str | Path):
        self.database = str(database)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database, timeout=15, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def _initialize(self) -> None:
        with self._connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS definitions (
              definition_id TEXT NOT NULL, version TEXT NOT NULL,
              definition_json TEXT NOT NULL, created_at TEXT NOT NULL,
              PRIMARY KEY(definition_id, version)
            );
            CREATE TABLE IF NOT EXISTS instances (
              workflow_id TEXT PRIMARY KEY, definition_id TEXT NOT NULL,
              definition_version TEXT NOT NULL, scope TEXT NOT NULL,
              state TEXT NOT NULL, requester_ref TEXT NOT NULL,
              created_at TEXT NOT NULL, policy_version TEXT NOT NULL,
              FOREIGN KEY(definition_id, definition_version)
                REFERENCES definitions(definition_id, version)
            );
            CREATE TABLE IF NOT EXISTS evidence (
              evidence_id TEXT PRIMARY KEY, workflow_id TEXT NOT NULL,
              requirement_id TEXT NOT NULL, scope TEXT NOT NULL,
              disposition TEXT NOT NULL, source_ref TEXT NOT NULL,
              actor_ref TEXT NOT NULL, observed_at TEXT NOT NULL,
              captured_at TEXT NOT NULL, limitations TEXT NOT NULL,
              access_classification TEXT NOT NULL, integrity_digest TEXT,
              FOREIGN KEY(workflow_id) REFERENCES instances(workflow_id)
            );
            CREATE TABLE IF NOT EXISTS authorizations (
              authorization_id TEXT PRIMARY KEY, workflow_id TEXT NOT NULL,
              scope TEXT NOT NULL, to_state TEXT NOT NULL, issuer_ref TEXT NOT NULL,
              recipient_ref TEXT NOT NULL, issued_at TEXT NOT NULL,
              expires_at TEXT NOT NULL, policy_version TEXT NOT NULL,
              status TEXT NOT NULL, evidence_refs_json TEXT NOT NULL,
              FOREIGN KEY(workflow_id) REFERENCES instances(workflow_id)
            );
            CREATE TABLE IF NOT EXISTS authorization_revocations (
              revocation_id TEXT PRIMARY KEY, authorization_id TEXT NOT NULL,
              workflow_id TEXT NOT NULL, actor_ref TEXT NOT NULL,
              occurred_at TEXT NOT NULL, reason_ref TEXT NOT NULL,
              FOREIGN KEY(authorization_id) REFERENCES authorizations(authorization_id),
              FOREIGN KEY(workflow_id) REFERENCES instances(workflow_id)
            );
            CREATE TABLE IF NOT EXISTS events (
              workflow_id TEXT NOT NULL, sequence INTEGER NOT NULL,
              event_id TEXT NOT NULL UNIQUE, event_type TEXT NOT NULL,
              occurred_at TEXT NOT NULL, actor_ref TEXT NOT NULL,
              definition_id TEXT NOT NULL, definition_version TEXT NOT NULL,
              policy_version TEXT NOT NULL, state_before TEXT, state_after TEXT,
              correlation_id TEXT, causation_id TEXT, payload_json TEXT NOT NULL,
              previous_hash TEXT NOT NULL, event_hash TEXT NOT NULL,
              PRIMARY KEY(workflow_id, sequence),
              FOREIGN KEY(workflow_id) REFERENCES instances(workflow_id)
            );
            CREATE TRIGGER IF NOT EXISTS evidence_no_update
              BEFORE UPDATE ON evidence BEGIN SELECT RAISE(ABORT, 'evidence is append-only'); END;
            CREATE TRIGGER IF NOT EXISTS evidence_no_delete
              BEFORE DELETE ON evidence BEGIN SELECT RAISE(ABORT, 'evidence is append-only'); END;
            CREATE TRIGGER IF NOT EXISTS authorization_revocations_no_update
              BEFORE UPDATE ON authorization_revocations BEGIN SELECT RAISE(ABORT, 'revocations are append-only'); END;
            CREATE TRIGGER IF NOT EXISTS authorization_revocations_no_delete
              BEFORE DELETE ON authorization_revocations BEGIN SELECT RAISE(ABORT, 'revocations are append-only'); END;
            CREATE TRIGGER IF NOT EXISTS events_no_update
              BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT, 'events are append-only'); END;
            CREATE TRIGGER IF NOT EXISTS events_no_delete
              BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT, 'events are append-only'); END;
            CREATE TRIGGER IF NOT EXISTS definitions_no_update
              BEFORE UPDATE ON definitions BEGIN SELECT RAISE(ABORT, 'definitions are versioned, not updated'); END;
            CREATE TRIGGER IF NOT EXISTS definitions_no_delete
              BEFORE DELETE ON definitions BEGIN SELECT RAISE(ABORT, 'definitions are retained'); END;
            """)

    @staticmethod
    def _definition_dict(definition: WorkflowDefinition) -> dict:
        return {
            "definition_id": definition.definition_id, "version": definition.version,
            "description": definition.description, "initial_state": definition.initial_state,
            "states": list(definition.states),
            "transitions": [{
                "from_state": r.from_state, "to_state": r.to_state,
                "required_roles": list(r.required_roles),
                "evidence_requirements": [{
                    "requirement_id": e.requirement_id,
                    "accepted_dispositions": list(e.accepted_dispositions),
                    "allow_not_applicable": e.allow_not_applicable,
                } for e in r.evidence_requirements],
                "requires_authorization": r.requires_authorization,
                "distinct_roles": [list(p) for p in r.distinct_roles],
                "review_required": r.review_required,
            } for r in definition.transitions],
        }

    @staticmethod
    def _definition_from_json(raw: str) -> WorkflowDefinition:
        value = json.loads(raw)
        transitions = []
        for item in value["transitions"]:
            requirements = tuple(EvidenceRequirement(
                x["requirement_id"], tuple(x["accepted_dispositions"]),
                x.get("allow_not_applicable", False)
            ) for x in item.get("evidence_requirements", []))
            transitions.append(TransitionRule(
                item["from_state"], item["to_state"],
                tuple(item.get("required_roles", [])), requirements,
                item.get("requires_authorization", False),
                tuple(tuple(p) for p in item.get("distinct_roles", [])),
                item.get("review_required", False),
            ))
        return WorkflowDefinition(value["definition_id"], value["version"],
                                  value["initial_state"], tuple(value["states"]),
                                  tuple(transitions), value.get("description", ""))

    def register_definition(self, definition: WorkflowDefinition,
                            created_at: str) -> None:
        _iso(created_at, "created_at")
        raw = _canonical(self._definition_dict(definition))
        with self._connect() as db:
            try:
                db.execute("INSERT INTO definitions VALUES (?, ?, ?, ?)",
                           (definition.definition_id, definition.version, raw, created_at))
            except sqlite3.IntegrityError as exc:
                row = db.execute(
                    "SELECT definition_json FROM definitions WHERE definition_id=? AND version=?",
                    (definition.definition_id, definition.version)
                ).fetchone()
                if row and row["definition_json"] == raw:
                    return
                raise RegistryError("definition ID/version already exists with different content") from exc

    def create_instance(self, workflow_id: str, definition_id: str,
                        definition_version: str, scope: str, actor_ref: str,
                        occurred_at: str, policy_version: str = "1") -> None:
        for value, name in ((workflow_id, "workflow_id"), (definition_id, "definition_id"),
                            (definition_version, "definition_version"), (scope, "scope"),
                            (actor_ref, "actor_ref"), (policy_version, "policy_version")):
            _required(value, name)
        _iso(occurred_at, "occurred_at")
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT definition_json FROM definitions WHERE definition_id=? AND version=?",
                (definition_id, definition_version)
            ).fetchone()
            if not row:
                raise RegistryError("workflow definition/version is not registered")
            definition = self._definition_from_json(row["definition_json"])
            try:
                db.execute("INSERT INTO instances VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                           (workflow_id, definition_id, definition_version, scope,
                            definition.initial_state, actor_ref, occurred_at, policy_version))
            except sqlite3.IntegrityError as exc:
                raise RegistryError("workflow instance already exists") from exc
            self._append_event(db, workflow_id, "WORKFLOW_CREATED", occurred_at,
                               actor_ref, definition_id, definition_version, policy_version,
                               None, definition.initial_state,
                               {"scope": scope, "requester_ref": actor_ref})

    def add_evidence(self, record: EvidenceRecord) -> None:
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            instance = db.execute(
                "SELECT scope FROM instances WHERE workflow_id=?", (record.workflow_id,)
            ).fetchone()
            if not instance:
                raise RegistryError("workflow instance does not exist")
            if instance["scope"] != record.scope:
                raise RegistryError("evidence scope must match workflow scope exactly")
            try:
                db.execute("""INSERT INTO evidence VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                           (record.evidence_id, record.workflow_id, record.requirement_id,
                            record.scope, record.disposition, record.source_ref,
                            record.actor_ref, record.observed_at, record.captured_at,
                            record.limitations, record.access_classification,
                            record.integrity_digest))
            except sqlite3.IntegrityError as exc:
                raise RegistryError("evidence ID already exists or workflow is invalid") from exc
            inst = db.execute("SELECT * FROM instances WHERE workflow_id=?",
                              (record.workflow_id,)).fetchone()
            self._append_event(db, record.workflow_id, "EVIDENCE_RECORDED",
                               record.captured_at, record.actor_ref, inst["definition_id"],
                               inst["definition_version"], inst["policy_version"],
                               inst["state"], inst["state"],
                               {"evidence_id": record.evidence_id,
                                "requirement_id": record.requirement_id,
                                "disposition": record.disposition,
                                "source_ref": record.source_ref,
                                "observed_at": record.observed_at})

    def record_authorization(self, authorization_id: str, workflow_id: str,
                             scope: str, to_state: str, issuer_ref: str,
                             recipient_ref: str, issued_at: str, expires_at: str,
                             policy_version: str, evidence_refs: Iterable[str] = ()) -> None:
        for value, name in ((authorization_id, "authorization_id"), (workflow_id, "workflow_id"),
                            (scope, "scope"), (to_state, "to_state"), (issuer_ref, "issuer_ref"),
                            (recipient_ref, "recipient_ref"), (policy_version, "policy_version")):
            _required(value, name)
        _iso(issued_at, "issued_at")
        _iso(expires_at, "expires_at")
        if expires_at <= issued_at:
            raise RegistryError("authorization expiry must follow issue time")
        refs = tuple(evidence_refs)
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            inst = db.execute("SELECT * FROM instances WHERE workflow_id=?",
                              (workflow_id,)).fetchone()
            if not inst:
                raise RegistryError("workflow instance does not exist")
            if inst["scope"] != scope:
                raise RegistryError("authorization scope must match workflow scope exactly")
            if inst["policy_version"] != policy_version:
                raise RegistryError("authorization policy version does not match instance policy")
            if issuer_ref == inst["requester_ref"]:
                raise RegistryError("requester cannot issue their own authorization")
            if issuer_ref == recipient_ref or inst["requester_ref"] == recipient_ref:
                raise RegistryError("authorization issuer and recipient must be distinct from requester")
            try:
                db.execute("INSERT INTO authorizations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                           (authorization_id, workflow_id, scope, to_state, issuer_ref,
                            recipient_ref, issued_at, expires_at, policy_version,
                            "ACTIVE", _canonical(refs)))
            except sqlite3.IntegrityError as exc:
                raise RegistryError("authorization ID already exists") from exc
            self._append_event(db, workflow_id, "AUTHORIZATION_RECORDED", issued_at,
                               issuer_ref, inst["definition_id"], inst["definition_version"],
                               policy_version, inst["state"], inst["state"],
                               {"authorization_id": authorization_id, "to_state": to_state,
                                "recipient_ref": recipient_ref, "expires_at": expires_at,
                                "evidence_refs": list(refs)})

    def transition(self, workflow_id: str, to_state: str, actor_ref: str,
                   actor_roles: Sequence[str], occurred_at: str,
                   role_actors: Mapping[str, str] | None = None,
                   authorization_id: str | None = None,
                   event_id: str | None = None, correlation_id: str | None = None,
                   causation_id: str | None = None) -> GateResult:
        _iso(occurred_at, "occurred_at")
        _required(actor_ref, "actor_ref")
        _required(to_state, "to_state")
        event_id = _required(event_id or f"{workflow_id}:{to_state}:{occurred_at}", "event_id")
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            inst = db.execute("SELECT * FROM instances WHERE workflow_id=?",
                              (workflow_id,)).fetchone()
            if not inst:
                raise RegistryError("workflow instance does not exist")
            definition_row = db.execute(
                "SELECT definition_json FROM definitions WHERE definition_id=? AND version=?",
                (inst["definition_id"], inst["definition_version"])
            ).fetchone()
            definition = self._definition_from_json(definition_row["definition_json"])
            current = inst["state"]
            rule = next((r for r in definition.transitions
                         if r.from_state == current and r.to_state == to_state), None)
            if rule is None:
                return GateResult("BLOCKED", ("transition edge is not declared",))
            evidence_rows = db.execute(
                "SELECT * FROM evidence WHERE workflow_id=? AND scope=?",
                (workflow_id, inst["scope"])
            ).fetchall()
            evidence = [EvidenceRecord(
                r["evidence_id"], r["workflow_id"], r["requirement_id"], r["scope"],
                r["disposition"], r["source_ref"], r["actor_ref"], r["observed_at"],
                r["captured_at"], r["limitations"], r["access_classification"],
                r["integrity_digest"]) for r in evidence_rows]
            authorization = None
            if authorization_id:
                auth = db.execute(
                    "SELECT * FROM authorizations WHERE authorization_id=? AND workflow_id=?",
                    (authorization_id, workflow_id)
                ).fetchone()
                if auth:
                    authorization = {
                        "scope": auth["scope"], "to_state": auth["to_state"],
                        "status": auth["status"], "issued_at": auth["issued_at"],
                        "expires_at": auth["expires_at"],
                        "recipient_ref": auth["recipient_ref"],
                    }
                    revoked = db.execute(
                        "SELECT 1 FROM authorization_revocations WHERE authorization_id=?",
                        (authorization_id,)
                    ).fetchone()
                    if revoked:
                        authorization["status"] = "REVOKED"
                    }
            elif rule.requires_authorization:
                authorization = None
            result = evaluate_transition(
                rule, scope=inst["scope"], actor_ref=actor_ref,
                actor_roles=actor_roles, role_actors=role_actors or {},
                evidence=evidence, authorization=authorization,
                occurred_at=occurred_at)
            if result.outcome != "ALLOW":
                return result
            db.execute("UPDATE instances SET state=? WHERE workflow_id=?",
                       (to_state, workflow_id))
            self._append_event(db, workflow_id, "STATE_TRANSITIONED", occurred_at,
                               actor_ref, inst["definition_id"], inst["definition_version"],
                               inst["policy_version"], current, to_state,
                               {"gate_outcome": result.outcome,
                                "satisfied_requirements": list(result.satisfied_requirements),
                                "authorization_id": authorization_id},
                               event_id=event_id, correlation_id=correlation_id,
                               causation_id=causation_id)
            return result

    def revoke_authorization(self, authorization_id: str, workflow_id: str,
                             revocation_id: str, actor_ref: str,
                             occurred_at: str, reason_ref: str) -> None:
        for value, name in ((authorization_id, "authorization_id"),
                            (workflow_id, "workflow_id"), (revocation_id, "revocation_id"),
                            (actor_ref, "actor_ref"), (reason_ref, "reason_ref")):
            _required(value, name)
        _iso(occurred_at, "occurred_at")
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            auth = db.execute(
                "SELECT * FROM authorizations WHERE authorization_id=? AND workflow_id=?",
                (authorization_id, workflow_id)
            ).fetchone()
            if not auth:
                raise RegistryError("authorization does not exist for this workflow")
            if occurred_at < auth["issued_at"]:
                raise RegistryError("revocation cannot precede authorization issue time")
            existing = db.execute(
                "SELECT 1 FROM authorization_revocations WHERE authorization_id=?",
                (authorization_id,)
            ).fetchone()
            if existing:
                raise RegistryError("authorization is already revoked")
            inst = db.execute("SELECT * FROM instances WHERE workflow_id=?",
                              (workflow_id,)).fetchone()
            try:
                db.execute("INSERT INTO authorization_revocations VALUES (?, ?, ?, ?, ?, ?)",
                           (revocation_id, authorization_id, workflow_id, actor_ref,
                            occurred_at, reason_ref))
            except sqlite3.IntegrityError as exc:
                raise RegistryError("revocation reference already exists") from exc
            self._append_event(db, workflow_id, "AUTHORIZATION_REVOKED", occurred_at,
                               actor_ref, inst["definition_id"], inst["definition_version"],
                               inst["policy_version"], inst["state"], inst["state"],
                               {"authorization_id": authorization_id,
                                "reason_ref": reason_ref, "revocation_id": revocation_id})

    def record_workflow_event(self, workflow_id: str, event_id: str,
                              event_type: str, actor_ref: str,
                              occurred_at: str, payload: Mapping,
                              correlation_id: str | None = None,
                              causation_id: str | None = None) -> None:
        """Append a domain event without changing the workflow state."""
        for value, name in ((workflow_id, "workflow_id"), (event_id, "event_id"),
                            (event_type, "event_type"), (actor_ref, "actor_ref")):
            _required(value, name)
        if event_type in {"WORKFLOW_CREATED", "STATE_TRANSITIONED",
                          "AUTHORIZATION_RECORDED", "AUTHORIZATION_REVOKED",
                          "EVIDENCE_RECORDED"}:
            raise RegistryError("reserved event type is managed by a dedicated registry operation")
        _iso(occurred_at, "occurred_at")
        if not isinstance(payload, Mapping):
            raise RegistryError("event payload must be a mapping")
        # Ensure payload can be canonically serialized before opening a transaction.
        _canonical(dict(payload))
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            inst = db.execute("SELECT * FROM instances WHERE workflow_id=?",
                              (workflow_id,)).fetchone()
            if not inst:
                raise RegistryError("workflow instance does not exist")
            self._append_event(db, workflow_id, event_type, occurred_at, actor_ref,
                               inst["definition_id"], inst["definition_version"],
                               inst["policy_version"], inst["state"], inst["state"],
                               dict(payload), event_id=event_id,
                               correlation_id=correlation_id, causation_id=causation_id)

    def get_instance(self, workflow_id: str) -> dict:
        with self._connect() as db:
            row = db.execute("SELECT * FROM instances WHERE workflow_id=?",
                             (workflow_id,)).fetchone()
            if not row:
                raise RegistryError("workflow instance does not exist")
            return dict(row)

    def list_events(self, workflow_id: str) -> list[dict]:
        with self._connect() as db:
            rows = db.execute("SELECT * FROM events WHERE workflow_id=? ORDER BY sequence",
                              (workflow_id,)).fetchall()
            return [dict(row) for row in rows]

    def verify_event_chain(self, workflow_id: str) -> bool:
        events = self.list_events(workflow_id)
        previous = "GENESIS"
        for expected_sequence, event in enumerate(events, start=1):
            if event["sequence"] != expected_sequence or event["previous_hash"] != previous:
                return False
            payload = json.loads(event["payload_json"])
            material = {
                "workflow_id": event["workflow_id"], "sequence": event["sequence"],
                "event_id": event["event_id"], "event_type": event["event_type"],
                "occurred_at": event["occurred_at"], "actor_ref": event["actor_ref"],
                "definition_id": event["definition_id"],
                "definition_version": event["definition_version"],
                "policy_version": event["policy_version"],
                "state_before": event["state_before"], "state_after": event["state_after"],
                "correlation_id": event["correlation_id"],
                "causation_id": event["causation_id"], "payload": payload,
                "previous_hash": previous,
            }
            expected = hashlib.sha256(_canonical(material).encode("utf-8")).hexdigest()
            if expected != event["event_hash"]:
                return False
            previous = expected
        return bool(events)

    @staticmethod
    def _append_event(db: sqlite3.Connection, workflow_id: str, event_type: str,
                      occurred_at: str, actor_ref: str, definition_id: str,
                      definition_version: str, policy_version: str,
                      state_before: str | None, state_after: str | None,
                      payload: Mapping, event_id: str | None = None,
                      correlation_id: str | None = None,
                      causation_id: str | None = None) -> None:
        last = db.execute(
            "SELECT sequence, event_hash FROM events WHERE workflow_id=? ORDER BY sequence DESC LIMIT 1",
            (workflow_id,)
        ).fetchone()
        sequence = (last["sequence"] + 1) if last else 1
        previous = last["event_hash"] if last else "GENESIS"
        event_id = event_id or f"{workflow_id}:event:{sequence}"
        payload_json = _canonical(dict(payload))
        material = {
            "workflow_id": workflow_id, "sequence": sequence, "event_id": event_id,
            "event_type": event_type, "occurred_at": occurred_at, "actor_ref": actor_ref,
            "definition_id": definition_id, "definition_version": definition_version,
            "policy_version": policy_version, "state_before": state_before,
            "state_after": state_after, "correlation_id": correlation_id,
            "causation_id": causation_id, "payload": json.loads(payload_json),
            "previous_hash": previous,
        }
        event_hash = hashlib.sha256(_canonical(material).encode("utf-8")).hexdigest()
        db.execute("""INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                   (workflow_id, sequence, event_id, event_type, occurred_at, actor_ref,
                    definition_id, definition_version, policy_version, state_before,
                    state_after, correlation_id, causation_id, payload_json,
                    previous, event_hash))

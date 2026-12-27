"""Authenticated verification authority for protected USMS dispatches."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Protocol

from verification_gate import evaluate_gate

_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


class ReplayStore(Protocol):
    def consume(self, issuer: str, run_id: str, expires_at: datetime, authorization: Mapping[str, Any]) -> bool: ...


class InMemoryReplayStore:
    """Test-only. Production requires durable shared atomic storage."""
    def __init__(self):
        self._seen = set()

    def consume(self, issuer, run_id, expires_at, authorization):
        key = (issuer, run_id)
        if key in self._seen:
            return False
        self._seen.add(key)
        return True


class VerificationDenied(RuntimeError):
    pass


class VerificationAuthority:
    def __init__(self, *, catalogue, policy, bindings, evidence_root: Path,
                 report_root: Path, issuer_keys: dict[str, bytes], replay_store: ReplayStore,
                 attestation_key_id: str, attestation_key: bytes, audit_log=None,
                 max_report_age=timedelta(minutes=15), allowed_clock_skew=timedelta(seconds=30)):
        if not issuer_keys or any(not isinstance(k, bytes) or len(k) < 32 for k in issuer_keys.values()):
            raise ValueError("issuer HMAC keys must contain at least 32 bytes")
        if not isinstance(attestation_key, bytes) or len(attestation_key) < 32:
            raise ValueError("attestation HMAC key must contain at least 32 bytes")
        self.evidence_root = evidence_root.resolve(strict=True)
        self.report_root = report_root.resolve(strict=True)
        if not self.evidence_root.is_dir():
            raise ValueError("evidence_root must be a directory")
        if not self.report_root.is_dir():
            raise ValueError("report_root must be a directory")
        self.catalogue, self.policy, self.bindings = catalogue, policy, bindings
        self.issuer_keys, self.replay_store = dict(issuer_keys), replay_store
        self.attestation_key_id, self.attestation_key = attestation_key_id, attestation_key
        self.audit_log = audit_log
        self.max_report_age, self.allowed_clock_skew = max_report_age, allowed_clock_skew
        self.profiles = {p["id"]: p for p in policy.get("profiles", [])}

    @staticmethod
    def sign_report(report, *, issuer_key_id, issuer_key):
        payload = {"issuer_key_id": issuer_key_id, "report": report}
        signature = hmac.new(issuer_key, canonical_json(payload), hashlib.sha256).hexdigest()
        return {**payload, "signature": signature}

    def __call__(self, definition, profile_id, machine_definition_sha256):
        try:
            attestation = self.authorize(definition, profile_id, machine_definition_sha256)
        except Exception as exc:
            if self.audit_log is not None:
                try:
                    self.audit_log.record({
                        "decision": "BLOCK",
                        "reason_code": type(exc).__name__,
                        "profile_id": profile_id,
                        "machine_id": definition.get("machine_id"),
                        "machine_version": definition.get("machine_version"),
                        "machine_definition_sha256": machine_definition_sha256,
                        "audience": definition.get("verification_audience"),
                    })
                except Exception as audit_exc:
                    raise VerificationDenied("authorization blocked and durable audit logging is unavailable") from audit_exc
            if isinstance(exc, VerificationDenied):
                raise
            raise VerificationDenied("authority error: " + type(exc).__name__) from exc
        if self.audit_log is not None:
            try:
                self.audit_log.record({
                    "decision": "ALLOW",
                    "reason_code": "verification_gate_passed",
                    "profile_id": profile_id,
                    "machine_id": attestation["machine_id"],
                    "machine_version": attestation["machine_version"],
                    "machine_definition_sha256": attestation["machine_definition_sha256"],
                    "audience": attestation["audience"],
                    "report_issuer_key_id": attestation["report_issuer_key_id"],
                    "report_run_id": attestation["report_run_id"],
                    "attestation_sha256": hashlib.sha256(canonical_json(attestation)).hexdigest(),
                })
            except Exception as exc:
                raise VerificationDenied("authorization decision could not be durably audited") from exc
        return attestation

    @staticmethod
    def _resolve_under_root(raw: Any, root: Path, label: str) -> Path:
        if not isinstance(raw, str) or not raw:
            raise VerificationDenied("missing " + label + " reference")
        candidate = Path(raw)
        if candidate.is_absolute() or any(part in ("", ".", "..") for part in candidate.parts):
            raise VerificationDenied(label + " reference must be a safe relative path")
        resolved = (root / candidate).resolve(strict=True)
        if not resolved.is_relative_to(root) or not resolved.is_file():
            raise VerificationDenied(label + " reference escapes trusted root or is not a file")
        return resolved

    def _resolve_evidence(self, record):
        resolved = self._resolve_under_root(record.get("evidence_ref"), self.evidence_root, "evidence")
        record["evidence_ref"] = str(resolved)

    def authorize(self, definition, profile_id, machine_definition_sha256):
        if not isinstance(machine_definition_sha256, str) or not _SHA256.fullmatch(machine_definition_sha256):
            raise VerificationDenied("invalid machine-definition digest")
        profile = self.profiles.get(profile_id)
        if profile is None or profile.get("fail_closed") is not True:
            raise VerificationDenied("unknown or non-fail-closed profile")
        report_path = self._resolve_under_root(
            definition.get("verification_report_envelope"), self.report_root, "signed report"
        )
        envelope = json.loads(report_path.read_text(encoding="utf-8"))
        if not isinstance(envelope, dict) or set(envelope) != {"issuer_key_id", "report", "signature"}:
            raise VerificationDenied("malformed signed report envelope")
        key_id = envelope["issuer_key_id"]
        key = self.issuer_keys.get(key_id)
        if key is None:
            raise VerificationDenied("untrusted report issuer")
        signed = {"issuer_key_id": key_id, "report": envelope["report"]}
        expected = hmac.new(key, canonical_json(signed), hashlib.sha256).hexdigest()
        if not isinstance(envelope["signature"], str) or not hmac.compare_digest(expected, envelope["signature"]):
            raise VerificationDenied("report signature is invalid")
        report = envelope["report"]
        if not isinstance(report, dict):
            raise VerificationDenied("report payload must be an object")
        if report.get("machine_id") != definition.get("machine_id"):
            raise VerificationDenied("machine ID mismatch")
        if report.get("machine_definition_sha256") != machine_definition_sha256:
            raise VerificationDenied("machine digest mismatch")
        if report.get("machine_definition_version") != definition.get("machine_version"):
            raise VerificationDenied("machine version mismatch")
        if report.get("profile_id") != profile_id:
            raise VerificationDenied("profile mismatch")
        audience = definition.get("verification_audience")
        if not isinstance(audience, str) or not audience.strip():
            raise VerificationDenied("protected machine must declare verification_audience")
        try:
            generated = datetime.fromisoformat(report["generated_at"].replace("Z", "+00:00"))
        except (KeyError, AttributeError, TypeError, ValueError) as exc:
            raise VerificationDenied("invalid timestamp") from exc
        if generated.tzinfo is None:
            raise VerificationDenied("timestamp must include timezone")
        now = datetime.now(timezone.utc)
        generated = generated.astimezone(timezone.utc)
        if generated > now + self.allowed_clock_skew:
            raise VerificationDenied("report timestamp is in future")
        if now - generated > self.max_report_age:
            raise VerificationDenied("verification report expired")
        report = json.loads(json.dumps(report))
        if not isinstance(report.get("executions"), list):
            raise VerificationDenied("executions must be array")
        for record in report["executions"]:
            if not isinstance(record, dict):
                raise VerificationDenied("malformed execution")
            self._resolve_evidence(record)
        result = evaluate_gate(profile=profile, catalogue=self.catalogue, bindings=self.bindings,
                               report=report, machine_definition_version=definition["machine_version"])
        if result.get("decision") != "ALLOW":
            raise VerificationDenied("gate blocked: " + "; ".join(result.get("errors", [])))
        run_id = report.get("run_id")
        if not isinstance(run_id, str) or not run_id:
            raise VerificationDenied("missing run ID")
        expires = generated + self.max_report_age
        if expires <= now:
            raise VerificationDenied("verification report has expired")
        attestation = {
            "decision": "ALLOW", "profile_id": profile_id, "machine_id": definition["machine_id"],
            "machine_version": definition["machine_version"],
            "machine_definition_sha256": machine_definition_sha256,
            "report_run_id": run_id, "report_issuer_key_id": key_id,
            "report_generated_at": generated.isoformat(), "audience": audience,
            "issued_at": now.isoformat(),
            "expires_at": expires.isoformat(), "attestation_key_id": self.attestation_key_id,
        }
        attestation["attestation_signature"] = hmac.new(
            self.attestation_key, canonical_json(attestation), hashlib.sha256
        ).hexdigest()
        authorization_record = {
            "profile_id": profile_id,
            "machine_id": definition["machine_id"],
            "machine_version": definition["machine_version"],
            "machine_definition_sha256": machine_definition_sha256,
            "audience": audience,
            "report_generated_at": generated,
            "issued_at": now,
            "decision": "ALLOW",
            "attestation_sha256": hashlib.sha256(canonical_json(attestation)).hexdigest(),
        }
        if not self.replay_store.consume(key_id, run_id, expires, authorization_record):
            raise VerificationDenied("report replay detected")
        return attestation


def load_authority_from_environment(*, catalogue, policy, bindings, evidence_root, report_root, replay_store, audit_log=None):
    """Build a deployment authority; require durable replay and decision-audit adapters."""
    if isinstance(replay_store, InMemoryReplayStore):
        raise ValueError("environment-configured authority requires a durable replay store")
    if audit_log is None:
        raise ValueError("environment-configured authority requires a durable authorization audit log")
    issuer_id = os.environ["USMS_REPORT_ISSUER_KEY_ID"]
    issuer_key = bytes.fromhex(os.environ["USMS_REPORT_ISSUER_HMAC_KEY_HEX"])
    attestation_id = os.environ["USMS_ATTESTATION_KEY_ID"]
    attestation_key = bytes.fromhex(os.environ["USMS_ATTESTATION_HMAC_KEY_HEX"])
    return VerificationAuthority(
        catalogue=catalogue, policy=policy, bindings=bindings, evidence_root=evidence_root,
        report_root=report_root, issuer_keys={issuer_id: issuer_key}, replay_store=replay_store,
        attestation_key_id=attestation_id, attestation_key=attestation_key, audit_log=audit_log,
    )


def verify_attestation(attestation: dict[str, Any], *, trusted_keys: dict[str, bytes],
                       now: datetime | None = None, expected_audience: str | None = None) -> bool:
    """Verify authority signature, key identity, expiry, and optional audience."""
    if not isinstance(attestation, dict):
        return False
    key_id = attestation.get("attestation_key_id")
    signature = attestation.get("attestation_signature")
    key = trusted_keys.get(key_id) if isinstance(key_id, str) else None
    if not isinstance(key, bytes) or len(key) < 32 or not isinstance(signature, str):
        return False
    payload = dict(attestation)
    payload.pop("attestation_signature", None)
    expected = hmac.new(key, canonical_json(payload), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        return False
    try:
        issued = datetime.fromisoformat(attestation["issued_at"].replace("Z", "+00:00"))
        expires = datetime.fromisoformat(attestation["expires_at"].replace("Z", "+00:00"))
    except (KeyError, AttributeError, TypeError, ValueError):
        return False
    if issued.tzinfo is None or expires.tzinfo is None or expires <= issued:
        return False
    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    if current < issued - timedelta(seconds=30) or current >= expires:
        return False
    if expected_audience is not None and attestation.get("audience") != expected_audience:
        return False
    return attestation.get("decision") == "ALLOW"

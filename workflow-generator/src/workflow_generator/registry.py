"""Append-only, content-addressed registry for approved workflow definitions."""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from .validator import validate_definition


class RegistryError(ValueError):
    """Raised when a registry operation would violate an invariant."""


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def definition_digest(definition: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(definition)).hexdigest()


def _version_tuple(value: str) -> tuple[int, int, int]:
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", value):
        raise RegistryError(f"Version must be canonical numeric semver: {value!r}")
    return tuple(int(part) for part in value.split("."))


class WorkflowRegistry:
    """Filesystem registry: immutable definition objects plus an append-only event log."""

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.objects = self.root / "objects"
        self.events = self.root / "registry.jsonl"
        self.objects.mkdir(parents=True, exist_ok=True)

    def _read_events(self) -> list[dict[str, Any]]:
        if not self.events.exists():
            return []
        records = []
        for number, line in enumerate(self.events.read_text(encoding="utf-8").splitlines(), 1):
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise RegistryError(f"Registry event log is corrupt at line {number}.") from exc
        return records

    def _lock(self, timeout: float = 5.0):
        lock_path = self.root / ".registry.lock"
        deadline = time.monotonic() + timeout
        while True:
            try:
                descriptor = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                os.write(descriptor, str(os.getpid()).encode())
                os.close(descriptor)
                return lock_path
            except FileExistsError:
                if time.monotonic() >= deadline:
                    raise RegistryError("Registry is locked by another writer; retry later.")
                time.sleep(0.05)

    def register(self, definition: dict[str, Any], approval: dict[str, Any]) -> dict[str, Any]:
        metadata = definition.get("metadata", {})
        workflow_id = metadata.get("id")
        version = metadata.get("version")
        if not isinstance(workflow_id, str) or not workflow_id.strip():
            raise RegistryError("Definition metadata.id is required.")
        if not isinstance(version, str):
            raise RegistryError("Definition metadata.version is required.")
        version_key = _version_tuple(version)
        if metadata.get("status") != "approved":
            raise RegistryError("Only definitions explicitly marked approved may be registered.")
        if definition.get("spec", {}).get("activation", {}).get("enabled") is not False:
            raise RegistryError("A registered definition must remain inactive in this reference registry.")
        report = validate_definition(definition)
        if report["overall"] != "PASS":
            raise RegistryError(f"Definition validation must be PASS; got {report['overall']}.")
        digest = definition_digest(definition)
        if approval.get("definition_digest") != digest:
            raise RegistryError("Approval must bind to the exact canonical definition digest.")
        if not isinstance(approval.get("approved_by"), str) or not approval["approved_by"].strip():
            raise RegistryError("Approval requires approved_by.")
        try:
            datetime.fromisoformat(str(approval.get("approved_at", "")).replace("Z", "+00:00"))
        except ValueError as exc:
            raise RegistryError("Approval requires an ISO-8601 approved_at timestamp.") from exc
        if not isinstance(approval.get("approval_ref"), str) or not approval["approval_ref"].strip():
            raise RegistryError("Approval requires an auditable approval_ref.")

        lock_path = self._lock()
        try:
            events = self._read_events()
            versions = [e for e in events if e.get("event") == "DEFINITION_REGISTERED" and e.get("workflow_id") == workflow_id]
            existing = next((e for e in versions if e.get("version") == version), None)
            if existing:
                if existing.get("digest") == digest:
                    return {"status": "already_registered", "workflow_id": workflow_id, "version": version, "digest": digest, "object_path": existing["object_path"]}
                raise RegistryError(f"{workflow_id}@{version} already exists with different content; versions are immutable.")
            if versions:
                latest = max((_version_tuple(e["version"]) for e in versions))
                if version_key <= latest:
                    raise RegistryError("New versions must be strictly greater than the latest registered version.")
            key = hashlib.sha256(workflow_id.encode()).hexdigest()[:20]
            relative = Path("objects") / key / version / f"{digest}.json"
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            envelope = {"definition": definition, "approval": approval, "digest": digest}
            with target.open("xb") as stream:
                stream.write(json.dumps(envelope, indent=2, ensure_ascii=False).encode("utf-8") + b"\n")
            event = {
                "event": "DEFINITION_REGISTERED", "workflow_id": workflow_id, "version": version,
                "digest": digest, "object_path": relative.as_posix(),
                "approved_by": approval["approved_by"], "approved_at": approval["approved_at"],
                "approval_ref": approval["approval_ref"], "registered_at": datetime.now().astimezone().isoformat(),
                "previous_version": max((e["version"] for e in versions), key=_version_tuple) if versions else None,
            }
            descriptor = os.open(self.events, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600)
            try:
                os.write(descriptor, json.dumps(event, sort_keys=True).encode("utf-8") + b"\n")
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
            return {"status": "registered", "workflow_id": workflow_id, "version": version, "digest": digest, "object_path": relative.as_posix()}
        finally:
            try:
                lock_path.unlink()
            except FileNotFoundError:
                pass

    def list_definitions(self, workflow_id: str | None = None) -> list[dict[str, Any]]:
        records = [e for e in self._read_events() if e.get("event") == "DEFINITION_REGISTERED"]
        if workflow_id is not None:
            records = [e for e in records if e.get("workflow_id") == workflow_id]
        return sorted(records, key=lambda e: (e["workflow_id"], _version_tuple(e["version"])))

    def get(self, workflow_id: str, version: str | None = None) -> dict[str, Any]:
        records = [e for e in self.list_definitions(workflow_id) if version is None or e["version"] == version]
        if not records:
            raise RegistryError(f"No registered definition found for {workflow_id!r}.")
        event = max(records, key=lambda e: _version_tuple(e["version"]))
        envelope = json.loads((self.root / event["object_path"]).read_text(encoding="utf-8"))
        if definition_digest(envelope["definition"]) != event["digest"] or envelope.get("digest") != event["digest"]:
            raise RegistryError("Stored definition digest does not match the registry event.")
        return envelope

    def verify(self) -> dict[str, Any]:
        events = self.list_definitions()
        verified, errors = 0, []
        for event in events:
            try:
                self.get(event["workflow_id"], event["version"])
                verified += 1
            except (OSError, KeyError, json.JSONDecodeError, RegistryError) as exc:
                errors.append({"workflow_id": event.get("workflow_id"), "version": event.get("version"), "error": str(exc)})
        return {"overall": "PASS" if not errors else "FAIL", "registered_versions": len(events), "verified_versions": verified, "errors": errors}

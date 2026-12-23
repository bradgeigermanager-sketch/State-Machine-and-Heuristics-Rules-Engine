"""Local durable store for immutable procedure-run revisions.

This store is a single-host reference implementation. It uses atomic snapshot
replacement, an append-only hash-linked journal, and optimistic revision checks.
It does not provide distributed consensus, authenticated identities, or protection
against a privileged filesystem administrator rewriting the store.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .registry import canonical_json


class ProcedureStoreError(ValueError):
    """Raised when persistence would violate a store invariant."""


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_id(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,199}", value):
        raise ProcedureStoreError("Procedure run ID contains unsupported characters.")
    return value


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class ProcedureRunStore:
    """Persist run revisions as content-addressed snapshots plus a hash-linked journal."""

    def __init__(self, root: str | Path, *, lock_timeout: float = 5.0):
        self.root = Path(root)
        self.snapshots = self.root / "snapshots"
        self.journal = self.root / "procedure-runs.jsonl"
        self.lock_timeout = lock_timeout
        self.snapshots.mkdir(parents=True, exist_ok=True)

    def _lock(self) -> Path:
        lock = self.root / ".procedure-store.lock"
        deadline = time.monotonic() + self.lock_timeout
        while True:
            try:
                fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                os.write(fd, str(os.getpid()).encode("ascii"))
                os.close(fd)
                return lock
            except FileExistsError:
                if time.monotonic() >= deadline:
                    raise ProcedureStoreError("Procedure store is locked; retry later.")
                time.sleep(0.05)

    def _records(self) -> list[dict[str, Any]]:
        if not self.journal.exists():
            return []
        result = []
        for line_no, line in enumerate(self.journal.read_text(encoding="utf-8").splitlines(), 1):
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ProcedureStoreError(f"Journal is corrupt at line {line_no}.") from exc
            if not isinstance(item, dict):
                raise ProcedureStoreError(f"Journal entry {line_no} is not an object.")
            result.append(item)
        return result

    def _append(self, record: dict[str, Any]) -> None:
        payload = deepcopy(record)
        payload["entry_hash"] = _sha256(canonical_json(record))
        fd = os.open(self.journal, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600)
        try:
            os.write(fd, canonical_json(payload) + b"\n")
            os.fsync(fd)
        finally:
            os.close(fd)

    def _write_snapshot(self, run: dict[str, Any]) -> tuple[str, str]:
        run_id = _safe_id(run["id"])
        body = canonical_json(run)
        digest = _sha256(body)
        target = self.snapshots / run_id / f"{run['revision']}-{digest}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if target.read_bytes() != body:
                raise ProcedureStoreError("Snapshot path collision with different content.")
            return target.relative_to(self.root).as_posix(), digest
        temporary = target.with_suffix(target.suffix + f".{os.getpid()}.tmp")
        try:
            with temporary.open("xb") as stream:
                stream.write(body)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, target)
            dir_fd = os.open(target.parent, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        finally:
            try:
                temporary.unlink()
            except FileNotFoundError:
                pass
        return target.relative_to(self.root).as_posix(), digest

    def _head(self, run_id: str, records: list[dict[str, Any]]) -> dict[str, Any] | None:
        matches = [r for r in records if r.get("run_id") == run_id]
        return matches[-1] if matches else None

    def create(self, run: dict[str, Any]) -> dict[str, Any]:
        """Persist a new run as revision 1; never overwrite an existing run ID."""
        with self._exclusive():
            run_id = _safe_id(run.get("id"))
            records = self._records()
            if self._head(run_id, records):
                raise ProcedureStoreError(f"Run {run_id} already exists.")
            stored = deepcopy(run)
            if "revision" in stored:
                raise ProcedureStoreError("New run must not already contain a storage revision.")
            stored["revision"] = 1
            path, digest = self._write_snapshot(stored)
            previous = records[-1]["entry_hash"] if records else None
            record = {"run_id": run_id, "revision": 1, "snapshot": path,
                      "snapshot_digest": digest, "previous_entry_hash": previous,
                      "recorded_at": _timestamp(), "operation": "CREATED"}
            self._append(record)
            return stored

    def update(self, run: dict[str, Any], *, expected_revision: int) -> dict[str, Any]:
        """Append a new immutable revision if the caller's expected revision is current."""
        with self._exclusive():
            run_id = _safe_id(run.get("id"))
            records = self._records()
            head = self._head(run_id, records)
            if head is None:
                raise ProcedureStoreError(f"Run {run_id} does not exist.")
            if head["revision"] != expected_revision:
                raise ProcedureStoreError(
                    f"Revision conflict: expected {expected_revision}, current {head['revision']}."
                )
            if run.get("revision", expected_revision) != expected_revision:
                raise ProcedureStoreError("Run object revision does not match expected_revision.")
            stored = deepcopy(run)
            stored["revision"] = expected_revision + 1
            path, digest = self._write_snapshot(stored)
            record = {"run_id": run_id, "revision": stored["revision"], "snapshot": path,
                      "snapshot_digest": digest, "previous_entry_hash": records[-1]["entry_hash"] if records else None,
                      "recorded_at": _timestamp(), "operation": "UPDATED"}
            self._append(record)
            return stored

    def get(self, run_id: str) -> dict[str, Any]:
        run_id = _safe_id(run_id)
        integrity = self.verify()
        if integrity["overall"] != "PASS":
            raise ProcedureStoreError("Store integrity verification failed: " + "; ".join(integrity["errors"]))
        records = self._records()
        head = self._head(run_id, records)
        if head is None:
            raise ProcedureStoreError(f"Run {run_id} does not exist.")
        path = self.root / head["snapshot"]
        try:
            body = path.read_bytes()
            run = json.loads(body)
        except (OSError, json.JSONDecodeError) as exc:
            raise ProcedureStoreError(f"Cannot read snapshot for run {run_id}.") from exc
        if _sha256(body) != head["snapshot_digest"]:
            raise ProcedureStoreError(f"Snapshot digest mismatch for run {run_id}.")
        if run.get("id") != run_id or run.get("revision") != head["revision"]:
            raise ProcedureStoreError(f"Snapshot identity/revision mismatch for run {run_id}.")
        return run

    def list_runs(self) -> list[dict[str, Any]]:
        records = self._records()
        ids = list(dict.fromkeys(r.get("run_id") for r in records))
        return [self.get(run_id) for run_id in ids]

    def verify(self) -> dict[str, Any]:
        errors: list[str] = []
        try:
            records = self._records()
        except ProcedureStoreError as exc:
            return {"overall": "FAIL", "entries": 0, "verified_snapshots": 0, "errors": [str(exc)]}
        previous = None
        revisions: dict[str, int] = {}
        verified = 0
        for index, item in enumerate(records, 1):
            claimed_hash = item.get("entry_hash")
            payload = {k: v for k, v in item.items() if k != "entry_hash"}
            if claimed_hash != _sha256(canonical_json(payload)):
                errors.append(f"Entry hash mismatch at journal position {index}.")
            if item.get("previous_entry_hash") != previous:
                errors.append(f"Journal chain mismatch at position {index}.")
            previous = claimed_hash
            run_id = item.get("run_id")
            expected = revisions.get(run_id, 0) + 1
            if item.get("revision") != expected:
                errors.append(f"Revision sequence mismatch for {run_id} at journal position {index}.")
            revisions[run_id] = item.get("revision")
            try:
                body = (self.root / item["snapshot"]).read_bytes()
                snapshot = json.loads(body)
                if _sha256(body) != item.get("snapshot_digest"):
                    raise ProcedureStoreError("snapshot digest mismatch")
                if snapshot.get("id") != run_id or snapshot.get("revision") != item.get("revision"):
                    raise ProcedureStoreError("snapshot identity/revision mismatch")
                verified += 1
            except (OSError, KeyError, json.JSONDecodeError, ProcedureStoreError) as exc:
                errors.append(f"Snapshot verification failed at journal position {index}: {exc}.")
        return {"overall": "PASS" if not errors else "FAIL", "entries": len(records),
                "verified_snapshots": verified, "errors": errors}

    class _LockContext:
        def __init__(self, store: "ProcedureRunStore"):
            self.store, self.path = store, None
        def __enter__(self):
            self.path = self.store._lock()
            return self
        def __exit__(self, exc_type, exc, tb):
            try:
                self.path.unlink()
            except FileNotFoundError:
                pass

    def _exclusive(self):
        return self._LockContext(self)

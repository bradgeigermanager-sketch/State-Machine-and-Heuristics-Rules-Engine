"""Append-only journal adapters.

The JSONL adapter is a simple local reference adapter, not a distributed
transactional store. Production deployments should supply a transactional
repository adapter and reconciliation strategy.
"""

from __future__ import annotations

import json
from pathlib import Path
from threading import Lock
from typing import Any


class InMemoryJournal:
    def __init__(self) -> None:
        self._records: list[dict[str, Any]] = []
        self._lock = Lock()

    def append(self, record: dict[str, Any]) -> None:
        with self._lock:
            self._records.append(json.loads(json.dumps(record)))

    def records(self) -> list[dict[str, Any]]:
        with self._lock:
            return json.loads(json.dumps(self._records))


class JsonlJournal:
    """Append one complete JSON record per line; never rewrites prior lines."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()

    def append(self, record: dict[str, Any]) -> None:
        line = json.dumps(record, ensure_ascii=False, sort_keys=True)
        with self._lock:
            with self.path.open("a", encoding="utf-8") as stream:
                stream.write(line + "\n")
                stream.flush()

    def records(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as stream:
            return [json.loads(line) for line in stream if line.strip()]

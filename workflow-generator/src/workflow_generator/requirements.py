"""Normalize requirement inputs while preserving their provenance and uncertainty."""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _slug(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return value or "workflow"


def load_source(path: str | Path) -> tuple[str, str]:
    source_path = Path(path)
    text = source_path.read_text(encoding="utf-8")
    return text, hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize_requirements(
    source_text: str,
    *,
    source_ref: str = "inline",
    generation_id: str = "GEN-LOCAL",
) -> dict[str, Any]:
    """Turn non-empty lines into traceable atomic draft requirements.

    This deliberately conservative first version does not infer process steps,
    owners, permissions, thresholds, or acceptance criteria from prose.
    """
    lines = source_text.splitlines()
    requirements = []
    for line_no, raw in enumerate(lines, 1):
        statement = raw.strip()
        if not statement:
            continue
        statement = re.sub(r"^(?:[-*+]\\s+|\\d+[.)]\\s+)", "", statement).strip()
        if not statement or statement.startswith("#"):
            continue
        rid = f"REQ-{len(requirements) + 1:03d}"
        requirements.append({
            "id": rid,
            "statement": statement,
            "category": "functional",
            "source_refs": [f"{source_ref}#L{line_no}"],
            "source_line": line_no,
            "rationale": None,
            "priority": "normal",
            "status": "proposed",
            "confidence": "unassessed",
            "acceptance_criteria": [],
        })
    return {
        "generation_id": generation_id,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "source": {
            "ref": source_ref,
            "sha256": hashlib.sha256(source_text.encode("utf-8")).hexdigest(),
            "preserved_text": source_text,
        },
        "requirements": requirements,
        "assumptions": [],
        "open_questions": [{
            "id": "OPEN-001",
            "question": "Confirm the desired outcome, actors, authorization boundaries, and completion criteria.",
            "status": "open",
        }],
        "conflicts": [],
    }


def infer_workflow_identity(requirements: dict[str, Any], name: str | None = None) -> tuple[str, str]:
    title = name or "Generated Workflow"
    if name is None and requirements.get("requirements"):
        title = requirements["requirements"][0]["statement"][:72]
    return f"generated.{_slug(title)}", title

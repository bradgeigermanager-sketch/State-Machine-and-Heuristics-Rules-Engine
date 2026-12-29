"""Longitudinal comparison for immutable wellbeing assessment snapshots.

Comparison is descriptive only. It does not infer resolution, onset, causation,
clinical significance, urgency, diagnosis, or treatment.
"""
from __future__ import annotations

from typing import Any, Mapping


def _episode_map(record: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    return {item["episode_id"]: item for item in record.get("episodes", [])
            if isinstance(item, dict) and isinstance(item.get("episode_id"), str)}


def _severity_comparison(old: Any, new: Any) -> dict[str, Any]:
    if not isinstance(old, dict) or not isinstance(new, dict):
        return {"state": "NOT_COMPARABLE", "reason": "one or both severity records are absent"}
    if old.get("scale") != new.get("scale"):
        return {"state": "NOT_COMPARABLE", "reason": "severity scales differ"}
    scale = old.get("scale")
    if scale == "NUMERIC_0_10":
        a, b = old.get("value"), new.get("value")
        if (isinstance(a, (int, float)) and not isinstance(a, bool)
                and isinstance(b, (int, float)) and not isinstance(b, bool)):
            return {"state": "COMPARABLE", "scale": scale, "prior": a,
                    "current": b, "direction": "INCREASED" if b > a else
                    "DECREASED" if b < a else "UNCHANGED"}
    if scale in {"PERSON_DEFINED", "MILD_MODERATE_SEVERE",
                 "FUNCTIONAL_DESCRIPTION", "OTHER"}:
        return {"state": "SAME_SCALE_RECORDED", "scale": scale,
                "prior": old.get("value", old.get("description")),
                "current": new.get("value", new.get("description")),
                "direction": "NOT_AUTOMATICALLY_INTERPRETED"}
    return {"state": "NOT_COMPARABLE", "reason": "values are not comparable on this scale"}


def compare_assessments(previous: Mapping[str, Any],
                        current: Mapping[str, Any]) -> dict[str, Any]:
    """Produce a conservative descriptive diff between two assessment snapshots."""
    old_id, new_id = previous.get("assessment_id"), current.get("assessment_id")
    if not old_id or not new_id or old_id == new_id:
        raise ValueError("two distinct assessment_id values are required")
    old_time, new_time = previous.get("created_at"), current.get("created_at")
    if not old_time or not new_time:
        raise ValueError("both assessments require created_at")
    old, new = _episode_map(previous), _episode_map(current)
    rows = []
    for episode_id in sorted(set(old) | set(new)):
        if episode_id not in old:
            rows.append({"episode_id": episode_id,
                         "record_status": "NEWLY_RECORDED",
                         "interpretation_limit": "does not establish new symptom onset"})
            continue
        if episode_id not in new:
            rows.append({"episode_id": episode_id,
                         "record_status": "NOT_PRESENT_IN_CURRENT_RECORD",
                         "interpretation_limit": "does not establish resolution or absence"})
            continue
        a, b = old[episode_id], new[episode_id]
        changed_fields = []
        for field in ("description", "assessment_state", "onset", "duration",
                      "pattern", "baseline_change", "functional_impacts"):
            if a.get(field) != b.get(field):
                changed_fields.append(field)
        rows.append({
            "episode_id": episode_id,
            "record_status": "PRESENT_IN_BOTH_RECORDS",
            "changed_fields": changed_fields,
            "severity_comparison": _severity_comparison(
                a.get("reported_severity"), b.get("reported_severity")),
            "interpretation_limit": "record differences are not clinical conclusions"
        })
    old_evidence = {e.get("evidence_id") for e in previous.get("evidence", [])
                    if isinstance(e, dict)}
    new_evidence = {e.get("evidence_id") for e in current.get("evidence", [])
                    if isinstance(e, dict)}
    return {
        "comparison_version": "1.0.0",
        "prior_assessment_ref": old_id,
        "current_assessment_ref": new_id,
        "prior_created_at": old_time,
        "current_created_at": new_time,
        "episode_comparisons": rows,
        "evidence_recorded_since_prior": sorted(x for x in new_evidence - old_evidence if x),
        "evidence_not_repeated_in_current": sorted(x for x in old_evidence - new_evidence if x),
        "global_interpretation_limit": (
            "descriptive record comparison only; no inference of resolution, onset, "
            "causation, clinical significance, urgency, diagnosis, or treatment")
    }


def validate_assessment_history(history: Mapping[str, Any]) -> list[dict[str, str]]:
    """Validate ordered immutable snapshot references; does not verify external storage."""
    issues: list[dict[str, str]] = []
    if history.get("history_version") != "1.0.0":
        issues.append({"code": "VERSION", "path": "history_version",
                       "message": "history_version must be 1.0.0"})
    entries = history.get("entries")
    if not isinstance(entries, list) or not entries:
        return issues + [{"code": "ENTRIES", "path": "entries",
                          "message": "entries must be a non-empty array"}]
    seen = set()
    previous_time = None
    for i, entry in enumerate(entries):
        path = f"entries[{i}]"
        if not isinstance(entry, dict):
            issues.append({"code": "ENTRY", "path": path, "message": "entry must be an object"})
            continue
        ref, timestamp = entry.get("assessment_ref"), entry.get("created_at")
        if not isinstance(ref, str) or not ref:
            issues.append({"code": "REFERENCE", "path": path + ".assessment_ref",
                           "message": "assessment_ref is required"})
        elif ref in seen:
            issues.append({"code": "DUPLICATE_REFERENCE", "path": path + ".assessment_ref",
                           "message": "assessment references must be unique"})
        seen.add(ref)
        if not isinstance(timestamp, str) or not timestamp:
            issues.append({"code": "TIMESTAMP", "path": path + ".created_at",
                           "message": "created_at is required"})
        elif previous_time is not None and timestamp < previous_time:
            issues.append({"code": "ORDER", "path": path + ".created_at",
                           "message": "entries must be ordered by created_at"})
        previous_time = timestamp
        if entry.get("snapshot_immutable") is not True:
            issues.append({"code": "IMMUTABILITY", "path": path + ".snapshot_immutable",
                           "message": "each history entry must declare an immutable snapshot"})
    return issues

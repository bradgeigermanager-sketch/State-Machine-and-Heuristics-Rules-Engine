"""Longitudinal comparison and conservative change classification.

Descriptive only: no diagnosis, causation, urgency, clinical significance, or treatment.
"""
from __future__ import annotations
from datetime import datetime
from typing import Any, Mapping


def _episode_map(record: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    return {x["episode_id"]: x for x in record.get("episodes", [])
            if isinstance(x, dict) and isinstance(x.get("episode_id"), str)}


def _parse_time(value: Any):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo is not None else None
    except ValueError:
        return None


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
            return {"state": "COMPARABLE", "scale": scale, "prior": a, "current": b,
                    "direction": "INCREASED" if b > a else "DECREASED" if b < a else "UNCHANGED"}
    if scale in {"PERSON_DEFINED", "MILD_MODERATE_SEVERE", "FUNCTIONAL_DESCRIPTION", "OTHER"}:
        return {"state": "SAME_SCALE_RECORDED", "scale": scale,
                "prior": old.get("value", old.get("description")),
                "current": new.get("value", new.get("description")),
                "direction": "NOT_AUTOMATICALLY_INTERPRETED"}
    return {"state": "NOT_COMPARABLE", "reason": "values are not comparable on this scale"}


def _measurement_relation(old: Mapping[str, Any], new: Mapping[str, Any]) -> dict[str, Any]:
    required = ("unit", "method")
    if any(not old.get(k) or not new.get(k) for k in required):
        return {"state": "NOT_COMPARABLE", "reason": "unit or method is missing"}
    keys = ("unit", "method", "instrument_ref", "conditions")
    differences = [k for k in keys if old.get(k) != new.get(k)]
    if differences:
        return {"state": "METHOD_OR_CONTEXT_CHANGED", "differences": differences,
                "review": "HUMAN_REVIEW", "interpretation_limit": "values must not be treated as a like-for-like trend"}
    return {"state": "COMPARABLE_CONTEXT", "interpretation_limit": "comparability does not establish clinical meaning"}


def _evidence_map(record: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    return {x["evidence_id"]: x for x in record.get("evidence", [])
            if isinstance(x, dict) and isinstance(x.get("evidence_id"), str)}


def _classify_added_evidence(item: Mapping[str, Any], prior_time):
    event_time = _parse_time(item.get("event_time"))
    collected_time = _parse_time(item.get("collected_at"))
    relation = item.get("record_relation", "ORIGINAL")
    if relation in {"CORRECTION", "RETRACTION"}:
        return {"classification": "EXPLICIT_" + relation,
                "review": "HUMAN_REVIEW",
                "interpretation_limit": "does not independently establish which account is correct"}
    if relation == "ADDENDUM":
        return {"classification": "EXPLICIT_ADDENDUM", "review": "HUMAN_REVIEW",
                "interpretation_limit": "supplemental record; assess against original provenance"}
    if event_time and prior_time and event_time < prior_time:
        if collected_time and collected_time >= prior_time:
            return {"classification": "NEWLY_OBTAINED_INFORMATION_ABOUT_EARLIER_EVENT",
                    "review": "HUMAN_REVIEW",
                    "interpretation_limit": "later collection does not mean the underlying event is new"}
        return {"classification": "EARLIER_EVENT_TIME_RECORDED",
                "review": "HUMAN_REVIEW",
                "interpretation_limit": "event and collection chronology require verification"}
    if event_time and prior_time and event_time >= prior_time:
        return {"classification": "INFORMATION_ABOUT_LATER_EVENT",
                "review": "CONTEXTUAL_REVIEW",
                "interpretation_limit": "does not prove onset, cause, or clinical change"}
    return {"classification": "TIMING_UNRESOLVED", "review": "HUMAN_REVIEW",
            "interpretation_limit": "missing or incomparable event chronology"}


def classify_assessment_changes(previous: Mapping[str, Any],
                                current: Mapping[str, Any]) -> dict[str, Any]:
    """Classify observable record changes without inferring underlying reality."""
    old_id, new_id = previous.get("assessment_id"), current.get("assessment_id")
    if not old_id or not new_id or old_id == new_id:
        raise ValueError("two distinct assessment_id values are required")
    prior_time = _parse_time(previous.get("created_at"))
    current_time = _parse_time(current.get("created_at"))
    if prior_time is None or current_time is None or current_time <= prior_time:
        raise ValueError("assessment timestamps must be valid, timezone-aware, and increasing")

    old_ep, new_ep = _episode_map(previous), _episode_map(current)
    old_ev, new_ev = _evidence_map(previous), _evidence_map(current)
    events = []
    for ref in sorted(set(new_ev) - set(old_ev)):
        item = new_ev[ref]
        classification = _classify_added_evidence(item, prior_time)
        events.append({"kind": "EVIDENCE_ADDED", "evidence_ref": ref,
                       "episode_ref": item.get("episode_ref"), **classification})
    for ref in sorted(set(old_ev) & set(new_ev)):
        a, b = old_ev[ref], new_ev[ref]
        if a != b:
            events.append({"kind": "EXISTING_EVIDENCE_RECORD_CHANGED",
                           "evidence_ref": ref, "classification": "IMMUTABILITY_OR_VERSIONING_CONCERN",
                           "review": "HUMAN_REVIEW",
                           "interpretation_limit": "same evidence ID has different content; preserve both versions and investigate"})
    for ref in sorted(set(old_ep) & set(new_ep)):
        a, b = old_ep[ref], new_ep[ref]
        if a.get("reported_severity") != b.get("reported_severity"):
            events.append({"kind": "SEVERITY_RECORD_CHANGED", "episode_ref": ref,
                           "comparison": _severity_comparison(a.get("reported_severity"), b.get("reported_severity")),
                           "review": "CONTEXTUAL_REVIEW",
                           "interpretation_limit": "recorded change alone is not clinical significance"})
    old_measurements = {k: v for k, v in old_ev.items() if isinstance(v.get("measurement"), dict)}
    new_measurements = {k: v for k, v in new_ev.items() if isinstance(v.get("measurement"), dict)}
    for ref in sorted(set(old_measurements) & set(new_measurements)):
        a, b = old_measurements[ref]["measurement"], new_measurements[ref]["measurement"]
        if a != b:
            events.append({"kind": "MEASUREMENT_CONTEXT_CHANGED", "evidence_ref": ref,
                           "comparison": _measurement_relation(a, b), "review": "HUMAN_REVIEW",
                           "interpretation_limit": "changed methods or conditions may invalidate direct comparison"})
    old_contrib = {x.get("contributor_id"): x for x in previous.get("contributor_records", []) if isinstance(x, dict)}
    new_contrib = {x.get("contributor_id"): x for x in current.get("contributor_records", []) if isinstance(x, dict)}
    for ref in sorted(set(old_contrib) | set(new_contrib)):
        if old_contrib.get(ref) != new_contrib.get(ref):
            events.append({"kind": "CONTRIBUTOR_RECORD_CHANGED", "contributor_ref": ref,
                           "classification": "CONTEXT_RECORD_CHANGED", "review": "HUMAN_REVIEW",
                           "interpretation_limit": "does not establish contribution or causation"})
    # Compare different immutable evidence IDs that concern the same declared
    # episode and proposition. This is descriptive grouping, not source adjudication.
    combined = list(old_ev.values()) + [v for k, v in new_ev.items() if k not in old_ev]
    groups = {}
    for item in combined:
        key = (item.get("episode_ref"), item.get("proposition"))
        if key[0] and key[1]:
            groups.setdefault(key, []).append(item)
    for (episode_ref, proposition), items in groups.items():
        dispositions = {x.get("disposition") for x in items}
        if "SUPPORTS" in dispositions and "CONTRADICTS" in dispositions:
            events.append({"kind": "CONFLICTING_EVIDENCE_DISPOSITIONS",
                           "episode_ref": episode_ref, "proposition": proposition,
                           "evidence_refs": sorted(x.get("evidence_id", "") for x in items),
                           "review": "HUMAN_REVIEW",
                           "interpretation_limit": "conflict flag does not determine which source or proposition is correct"})
    old_measurement_groups = {}
    for item in old_ev.values():
        if isinstance(item.get("measurement"), dict):
            key = (item.get("episode_ref"), item.get("proposition"))
            old_measurement_groups.setdefault(key, []).append(item)
    for item in new_ev.values():
        if not isinstance(item.get("measurement"), dict) or item.get("evidence_id") in old_ev:
            continue
        key = (item.get("episode_ref"), item.get("proposition"))
        for earlier in old_measurement_groups.get(key, []):
            relation = _measurement_relation(earlier["measurement"], item["measurement"])
            events.append({"kind": "MEASUREMENT_COMPARABILITY_CHANGED",
                           "episode_ref": item.get("episode_ref"),
                           "prior_evidence_ref": earlier.get("evidence_id"),
                           "current_evidence_ref": item.get("evidence_id"),
                           "comparison": relation, "review": "HUMAN_REVIEW",
                           "interpretation_limit": "different evidence records are not a numeric trend unless method and context are comparable"})
    for ref in sorted(set(old_ep) - set(new_ep)):
        events.append({"kind": "EPISODE_NOT_REPEATED", "episode_ref": ref,
                       "classification": "ABSENT_FROM_CURRENT_RECORD", "review": "HUMAN_REVIEW",
                       "interpretation_limit": "not evidence of resolution"})
    for ref in sorted(set(new_ep) - set(old_ep)):
        events.append({"kind": "EPISODE_FIRST_RECORDED", "episode_ref": ref,
                       "classification": "NEWLY_RECORDED_NOT_NEW_ONSET", "review": "CONTEXTUAL_REVIEW",
                       "interpretation_limit": "does not establish when the condition began"})
    return {"change_detection_version": "1.0.0", "prior_assessment_ref": old_id,
            "current_assessment_ref": new_id, "events": events,
            "review_required": any(x.get("review") == "HUMAN_REVIEW" for x in events),
            "global_interpretation_limit": "record-change classification only; no diagnosis, causal inference, clinical significance, urgency, or treatment"}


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
            rows.append({"episode_id": episode_id, "record_status": "NEWLY_RECORDED",
                         "interpretation_limit": "does not establish new symptom onset"})
            continue
        if episode_id not in new:
            rows.append({"episode_id": episode_id, "record_status": "NOT_PRESENT_IN_CURRENT_RECORD",
                         "interpretation_limit": "does not establish resolution or absence"})
            continue
        a, b = old[episode_id], new[episode_id]
        changed_fields = [field for field in ("description", "assessment_state", "onset",
                          "duration", "pattern", "baseline_change", "functional_impacts")
                          if a.get(field) != b.get(field)]
        rows.append({"episode_id": episode_id, "record_status": "PRESENT_IN_BOTH_RECORDS",
                     "changed_fields": changed_fields,
                     "severity_comparison": _severity_comparison(a.get("reported_severity"), b.get("reported_severity")),
                     "interpretation_limit": "record differences are not clinical conclusions"})
    old_evidence, new_evidence = set(_evidence_map(previous)), set(_evidence_map(current))
    return {"comparison_version": "1.0.0", "prior_assessment_ref": old_id,
            "current_assessment_ref": new_id, "prior_created_at": old_time,
            "current_created_at": new_time, "episode_comparisons": rows,
            "evidence_recorded_since_prior": sorted(new_evidence - old_evidence),
            "evidence_not_repeated_in_current": sorted(old_evidence - new_evidence),
            "change_classification": classify_assessment_changes(previous, current),
            "global_interpretation_limit": "descriptive record comparison only; no inference of resolution, onset, causation, clinical significance, urgency, diagnosis, or treatment"}


def validate_assessment_history(history: Mapping[str, Any]) -> list[dict[str, str]]:
    """Validate ordered immutable snapshot references; does not verify external storage."""
    issues: list[dict[str, str]] = []
    if history.get("history_version") != "1.0.0":
        issues.append({"code": "VERSION", "path": "history_version", "message": "history_version must be 1.0.0"})
    entries = history.get("entries")
    if not isinstance(entries, list) or not entries:
        return issues + [{"code": "ENTRIES", "path": "entries", "message": "entries must be a non-empty array"}]
    seen, previous_time = set(), None
    for i, entry in enumerate(entries):
        path = f"entries[{i}]"
        if not isinstance(entry, dict):
            issues.append({"code": "ENTRY", "path": path, "message": "entry must be an object"})
            continue
        ref, timestamp = entry.get("assessment_ref"), entry.get("created_at")
        if not isinstance(ref, str) or not ref:
            issues.append({"code": "REFERENCE", "path": path + ".assessment_ref", "message": "assessment_ref is required"})
        elif ref in seen:
            issues.append({"code": "DUPLICATE_REFERENCE", "path": path + ".assessment_ref", "message": "assessment references must be unique"})
        seen.add(ref)
        parsed = _parse_time(timestamp)
        if parsed is None:
            issues.append({"code": "TIMESTAMP", "path": path + ".created_at", "message": "created_at must be timezone-aware"})
        elif previous_time is not None and parsed < previous_time:
            issues.append({"code": "ORDER", "path": path + ".created_at", "message": "entries must be ordered by created_at"})
        if parsed is not None:
            previous_time = parsed
        if entry.get("snapshot_immutable") is not True:
            issues.append({"code": "IMMUTABILITY", "path": path + ".snapshot_immutable", "message": "each history entry must declare an immutable snapshot"})
    return issues

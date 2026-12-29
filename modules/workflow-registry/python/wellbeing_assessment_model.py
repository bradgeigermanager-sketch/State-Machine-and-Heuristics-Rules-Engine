"""Shared, uncertainty-preserving wellbeing assessment record model.

This module validates structure and references only. It does not interpret symptoms,
establish causation, diagnose, score risk, or recommend treatment.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

SCHEMA_VERSION = "1.0.0"
EVIDENCE_TYPES = {"SELF_REPORT", "DIRECT_OBSERVATION", "INSTRUMENT_MEASUREMENT",
                  "PROFESSIONAL_FINDING", "THIRD_PARTY_REPORT", "RECORD_EXTRACT",
                  "DERIVED_SUMMARY"}
EVIDENCE_DISPOSITIONS = {"SUPPORTS", "CONTRADICTS", "INCONCLUSIVE",
                         "NOT_APPLICABLE", "NOT_PERFORMED", "UNAVAILABLE",
                         "MISSING", "UNKNOWN"}
ASSESSMENT_STATES = {"KNOWN", "UNKNOWN", "NOT_ASSESSED", "UNAVAILABLE",
                     "NOT_APPLICABLE", "CONFLICTING", "INCONCLUSIVE"}
INTERVENTION_STATES = {"NOT_OFFERED", "OFFERED", "ACCEPTED", "DECLINED",
                       "NOT_ASSESSED", "UNAVAILABLE", "UNKNOWN"}
RESPONSE_STATES = {"IMPROVED", "NO_MATERIAL_CHANGE", "WORSENED",
                   "MIXED", "UNKNOWN", "NOT_ASSESSED", "UNAVAILABLE"}
SEVERITY_SCALES = {"PERSON_DEFINED", "NUMERIC_0_10", "MILD_MODERATE_SEVERE",
                   "FUNCTIONAL_DESCRIPTION", "OTHER"}
COLLECTION_STATES = {"COLLECTED", "NOT_ASSESSED", "UNAVAILABLE", "UNKNOWN",
                     "NOT_APPLICABLE", "INCONCLUSIVE"}


def _aware_datetime(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None and parsed.utcoffset() is not None
    except (ValueError, TypeError):
        return False


def validate_assessment(record: Mapping[str, Any]) -> list[dict[str, str]]:
    """Return structural issues; an empty list means schema-level checks passed."""
    issues: list[dict[str, str]] = []

    def issue(code: str, path: str, message: str) -> None:
        issues.append({"code": code, "path": path, "message": message})

    for field in ("assessment_id", "schema_version", "subject", "created_at",
                  "episodes", "evidence", "interventions", "reassessment"):
        if field not in record:
            issue("REQUIRED", field, f"{field} is required")
    if record.get("schema_version") != SCHEMA_VERSION:
        issue("SCHEMA_VERSION", "schema_version", f"schema_version must equal {SCHEMA_VERSION}")
    if not isinstance(record.get("assessment_id"), str) or not record.get("assessment_id"):
        issue("IDENTIFIER", "assessment_id", "assessment_id must be a non-empty string")
    if not _aware_datetime(record.get("created_at")):
        issue("TIMESTAMP", "created_at", "created_at must be ISO-8601 with an explicit timezone")

    subject = record.get("subject")
    if not isinstance(subject, dict) or not subject.get("subject_ref"):
        issue("SUBJECT", "subject", "subject.subject_ref is required; use a controlled reference, not unnecessary identity data")

    episodes = record.get("episodes")
    evidence = record.get("evidence")
    interventions = record.get("interventions")
    if not isinstance(episodes, list) or not episodes:
        issue("EPISODES", "episodes", "episodes must be a non-empty array")
        episodes = []
    if not isinstance(evidence, list):
        issue("EVIDENCE", "evidence", "evidence must be an array")
        evidence = []
    if not isinstance(interventions, list):
        issue("INTERVENTIONS", "interventions", "interventions must be an array")
        interventions = []

    def unique_ids(items: list, key: str, path: str) -> set[str]:
        seen: set[str] = set()
        for index, item in enumerate(items):
            identifier = item.get(key) if isinstance(item, dict) else None
            if not isinstance(identifier, str) or not identifier:
                issue("IDENTIFIER", f"{path}[{index}].{key}", f"{key} must be a non-empty string")
            elif identifier in seen:
                issue("DUPLICATE_ID", f"{path}[{index}].{key}", f"duplicate {key}: {identifier}")
            else:
                seen.add(identifier)
        return seen

    episode_ids = unique_ids(episodes, "episode_id", "episodes")
    evidence_ids = unique_ids(evidence, "evidence_id", "evidence")
    unique_ids(interventions, "intervention_id", "interventions")

    for i, episode in enumerate(episodes):
        if not isinstance(episode, dict):
            continue
        base = f"episodes[{i}]"
        if episode.get("assessment_state") not in ASSESSMENT_STATES:
            issue("ASSESSMENT_STATE", base + ".assessment_state", "unsupported or missing assessment state")
        if not episode.get("description"):
            issue("DESCRIPTION", base + ".description", "retain the symptom or experience in the person's own terms where possible")
        onset = episode.get("onset", {})
        if not isinstance(onset, dict) or onset.get("state") not in ASSESSMENT_STATES:
            issue("ONSET_STATE", base + ".onset.state", "onset state must explicitly preserve known or unresolved status")
        elif onset.get("state") == "KNOWN" and not onset.get("at"):
            issue("ONSET_TIME", base + ".onset.at", "known onset requires a timestamp or explicitly qualified date")
        severity = episode.get("reported_severity")
        if severity is not None:
            if not isinstance(severity, dict) or severity.get("scale") not in SEVERITY_SCALES:
                issue("SEVERITY_SCALE", base + ".reported_severity.scale", "severity requires a declared scale")
            elif severity.get("scale") == "NUMERIC_0_10":
                value = severity.get("value")
                if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 10:
                    issue("SEVERITY_VALUE", base + ".reported_severity.value", "numeric severity must be between 0 and 10")
        refs = episode.get("evidence_refs", [])
        if not isinstance(refs, list):
            issue("EVIDENCE_REFS", base + ".evidence_refs", "evidence_refs must be an array")
        else:
            for ref in refs:
                if ref not in evidence_ids:
                    issue("DANGLING_EVIDENCE", base + ".evidence_refs", f"unknown evidence reference: {ref}")

    for i, item in enumerate(evidence):
        if not isinstance(item, dict):
            continue
        base = f"evidence[{i}]"
        if item.get("evidence_type") not in EVIDENCE_TYPES:
            issue("EVIDENCE_TYPE", base + ".evidence_type", "unsupported evidence type")
        if item.get("disposition") not in EVIDENCE_DISPOSITIONS:
            issue("EVIDENCE_DISPOSITION", base + ".disposition", "unsupported evidence disposition")
        if not item.get("proposition"):
            issue("PROPOSITION", base + ".proposition", "evidence must state the proposition or observation it concerns")
        if not isinstance(item.get("source"), dict) or not item["source"].get("source_ref"):
            issue("SOURCE", base + ".source", "source provenance requires source_ref")
        if not _aware_datetime(item.get("collected_at")):
            issue("TIMESTAMP", base + ".collected_at", "collected_at must be timezone-aware ISO-8601")
        episode_ref = item.get("episode_ref")
        if episode_ref is not None and episode_ref not in episode_ids:
            issue("DANGLING_EPISODE", base + ".episode_ref", f"unknown episode reference: {episode_ref}")
        if item.get("evidence_type") == "INSTRUMENT_MEASUREMENT":
            measurement = item.get("measurement")
            if not isinstance(measurement, dict) or not measurement.get("unit") or not measurement.get("method"):
                issue("MEASUREMENT_CONTEXT", base + ".measurement", "measurement requires unit and method; retain conditions and limitations")

    for i, item in enumerate(interventions):
        if not isinstance(item, dict):
            continue
        base = f"interventions[{i}]"
        if item.get("offered_state") not in INTERVENTION_STATES:
            issue("INTERVENTION_STATE", base + ".offered_state", "unsupported offered state")
        if item.get("performed_state") not in INTERVENTION_STATES:
            issue("INTERVENTION_STATE", base + ".performed_state", "unsupported performed state")
        if item.get("response") not in RESPONSE_STATES:
            issue("RESPONSE_STATE", base + ".response", "response must preserve direction or uncertainty")
        episode_ref = item.get("episode_ref")
        if episode_ref is not None and episode_ref not in episode_ids:
            issue("DANGLING_EPISODE", base + ".episode_ref", f"unknown episode reference: {episode_ref}")

    reassessment = record.get("reassessment")
    if not isinstance(reassessment, dict) or reassessment.get("state") not in COLLECTION_STATES:
        issue("REASSESSMENT", "reassessment", "reassessment state must be explicit")
    elif reassessment.get("state") == "COLLECTED" and not reassessment.get("triggers"):
        issue("REASSESSMENT_TRIGGERS", "reassessment.triggers", "collected reassessment plan requires at least one trigger or an explicit no-trigger rationale")

    return issues


def is_valid_assessment(record: Mapping[str, Any]) -> bool:
    """Convenience predicate; validation is structural, not clinical."""
    return not validate_assessment(record)

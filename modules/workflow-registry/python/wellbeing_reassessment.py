"""Versioned freshness and reassessment policy evaluator.

Policy-driven administrative review prompts only. No diagnosis, urgency, treatment,
clinical risk score, or automatic clinical disposition.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping


def _time(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo is not None else None
    except ValueError:
        return None


def validate_policy(policy: Mapping[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    if policy.get("policy_version") != "1.0.0":
        issues.append({"code": "POLICY_VERSION", "path": "policy_version", "message": "policy_version must be 1.0.0"})
    ages = policy.get("max_age_seconds")
    if not isinstance(ages, dict):
        issues.append({"code": "MAX_AGE", "path": "max_age_seconds", "message": "max_age_seconds must be an object"})
    else:
        for key, value in ages.items():
            if not isinstance(key, str) or not key:
                issues.append({"code": "AGE_KEY", "path": "max_age_seconds", "message": "age keys must be non-empty strings"})
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                issues.append({"code": "AGE_VALUE", "path": f"max_age_seconds.{key}", "message": "age limits must be positive integer seconds"})
    for field in ("mandatory_triggers", "optional_triggers", "invalidating_context_keys"):
        value = policy.get(field, [])
        if not isinstance(value, list) or any(not isinstance(x, str) or not x for x in value):
            issues.append({"code": "LIST_FIELD", "path": field, "message": f"{field} must be an array of non-empty strings"})
    if policy.get("unknown_age_action", "HUMAN_REVIEW") not in {"HUMAN_REVIEW", "OPTIONAL_REVIEW", "NO_AUTOMATIC_ACTION"}:
        issues.append({"code": "UNKNOWN_AGE_ACTION", "path": "unknown_age_action", "message": "unsupported unknown_age_action"})
    return issues


def evaluate_freshness(item: Mapping[str, Any], policy: Mapping[str, Any],
                       now: str) -> dict[str, Any]:
    """Evaluate one information item against an explicitly supplied policy."""
    policy_issues = validate_policy(policy)
    if policy_issues:
        return {"state": "POLICY_INVALID", "issues": policy_issues,
                "review": "HUMAN_REVIEW"}
    current = _time(now)
    verified = _time(item.get("last_verified_at"))
    if current is None:
        return {"state": "INVALID_EVALUATION_TIME", "review": "HUMAN_REVIEW"}
    if verified is None:
        action = policy.get("unknown_age_action", "HUMAN_REVIEW")
        return {"state": "AGE_UNKNOWN", "review": action,
                "reason": "last_verified_at is missing or not timezone-aware"}
    if verified > current:
        return {"state": "FUTURE_VERIFICATION_TIMESTAMP", "review": "HUMAN_REVIEW",
                "reason": "verification timestamp is later than evaluation time"}
    info_type = item.get("information_type")
    limit = policy.get("max_age_seconds", {}).get(info_type)
    if limit is None:
        return {"state": "NO_FRESHNESS_RULE", "review": "HUMAN_REVIEW",
                "reason": "policy does not define a freshness period for this information type"}
    age_seconds = (current - verified).total_seconds()
    if age_seconds > limit:
        return {"state": "STALE_UNDER_POLICY", "review": "HUMAN_REVIEW",
                "age_seconds": age_seconds, "max_age_seconds": limit,
                "reason": "policy-defined freshness period exceeded; original information is preserved"}
    return {"state": "WITHIN_POLICY_WINDOW", "review": "NO_AUTOMATIC_ACTION",
            "age_seconds": age_seconds, "max_age_seconds": limit,
            "reason": "within configured policy window; this does not prove current accuracy"}


def evaluate_reassessment(assessment: Mapping[str, Any],
                          policy: Mapping[str, Any],
                          now: str,
                          change_events: list[Mapping[str, Any]] | None = None) -> dict[str, Any]:
    """Return transparent review prompts from policy and caller-supplied change events."""
    policy_issues = validate_policy(policy)
    if policy_issues:
        return {"state": "POLICY_INVALID", "issues": policy_issues,
                "reassessment": "HUMAN_REVIEW", "triggers": []}
    current = _time(now)
    if current is None:
        return {"state": "INVALID_EVALUATION_TIME", "reassessment": "HUMAN_REVIEW", "triggers": []}

    mandatory = set(policy.get("mandatory_triggers", []))
    optional = set(policy.get("optional_triggers", []))
    invalidating_keys = set(policy.get("invalidating_context_keys", []))
    triggers: list[dict[str, Any]] = []

    for event in change_events or []:
        classification = event.get("classification")
        kind = event.get("kind")
        trigger = classification or kind
        if trigger in mandatory:
            triggers.append({"trigger": trigger, "source": "CHANGE_EVENT",
                             "requirement": "MANDATORY_REASSESSMENT",
                             "reason": "matched an explicitly configured mandatory policy trigger"})
        elif trigger in optional:
            triggers.append({"trigger": trigger, "source": "CHANGE_EVENT",
                             "requirement": "OPTIONAL_REVIEW",
                             "reason": "matched an explicitly configured optional policy trigger"})

    old_context = assessment.get("context_snapshot", {})
    new_context = assessment.get("current_context", {})
    # No context comparison supplied is distinct from an incomplete comparison.
    if isinstance(old_context, dict) and isinstance(new_context, dict) and (old_context or new_context):
        for key in sorted(invalidating_keys):
            if key in old_context and key in new_context and old_context[key] != new_context[key]:
                triggers.append({"trigger": "CONTEXT_CHANGED:" + key,
                                 "source": "CONTEXT_COMPARISON",
                                 "requirement": "MANDATORY_REASSESSMENT",
                                 "reason": "policy declares this context change invalidating for the current assessment"})
            elif key not in old_context or key not in new_context:
                triggers.append({"trigger": "CONTEXT_UNVERIFIED:" + key,
                                 "source": "CONTEXT_COMPARISON",
                                 "requirement": "HUMAN_REVIEW",
                                 "reason": "required comparison context is missing"})

    for item in assessment.get("information_items", []):
        if not isinstance(item, dict):
            triggers.append({"trigger": "MALFORMED_INFORMATION_ITEM", "source": "ASSESSMENT",
                             "requirement": "HUMAN_REVIEW", "reason": "information item is not an object"})
            continue
        result = evaluate_freshness(item, policy, now)
        if result["state"] != "WITHIN_POLICY_WINDOW":
            triggers.append({"trigger": "FRESHNESS:" + str(item.get("item_ref", "UNREFERENCED")),
                             "source": "FRESHNESS_POLICY", "requirement": result.get("review", "HUMAN_REVIEW"),
                             "reason": result.get("reason", result["state"]),
                             "freshness_state": result["state"]})

    requirements = {x["requirement"] for x in triggers}
    if "MANDATORY_REASSESSMENT" in requirements:
        state = "MANDATORY_REASSESSMENT"
    elif "HUMAN_REVIEW" in requirements:
        state = "HUMAN_REVIEW"
    elif "OPTIONAL_REVIEW" in requirements:
        state = "OPTIONAL_REVIEW"
    else:
        state = "NO_POLICY_TRIGGER_IDENTIFIED"
    return {"reassessment_version": "1.0.0",
            "policy_ref": policy.get("policy_ref"),
            "policy_version": policy.get("policy_version"),
            "assessment_ref": assessment.get("assessment_ref"),
            "evaluated_at": now, "state": state, "triggers": triggers,
            "automatic_disposition": "NONE",
            "interpretation_limit": "policy-based review classification only; no diagnosis, urgency, treatment, risk score, or determination that information is true or false"}

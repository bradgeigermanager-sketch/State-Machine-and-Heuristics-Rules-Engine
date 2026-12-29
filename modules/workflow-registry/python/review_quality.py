"""Evidence-linked reviewer calibration and review-quality observations.

This module deliberately avoids a single reviewer score or automatic competence
judgment. It stores structured observations and reports denominators and limits.
"""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass, asdict\nimport json\nfrom workflow_registry import RegistryError, WorkflowRegistry
from typing import Iterable

OBSERVATION_TYPES = {
    "FINDING_CORROBORATED", "FINDING_CONTRADICTED", "FINDING_UNRESOLVED",
    "SCOPE_MISMATCH", "REQUIRED_CHECK_OMITTED", "UNSUPPORTED_ASSERTION",
    "SOURCE_HANDLING_ERROR", "REASONING_GAP", "PROCESS_DEVIATION",
    "REQUIREMENT_AMBIGUITY", "EVIDENCE_INSUFFICIENT", "CONTEXT_MISMATCH",
    "NO_MATERIAL_ISSUE_IDENTIFIED",
}
DISPOSITIONS = {"CONFIRMED", "PARTIALLY_CONFIRMED", "NOT_CONFIRMED",
                "UNRESOLVED", "NOT_APPLICABLE", "WITHDRAWN"}
DIMENSIONS = {"DOMAIN_KNOWLEDGE", "SOURCE_EVALUATION", "REASONING",
              "REQUIREMENT_INTERPRETATION", "COVERAGE", "DOCUMENTATION",
              "PROCESS_ADHERENCE", "UNCERTAINTY_HANDLING"}
CONFIDENCE = {"LOW", "MODERATE", "HIGH", "NOT_ASSESSED"}


class ReviewQualityError(ValueError):
    pass


def _required(value: str, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ReviewQualityError(f"{name} is required")


@dataclass(frozen=True)
class QualityObservation:
    observation_ref: str
    reviewer_ref: str
    review_ref: str
    domain_ref: str
    rubric_version: str
    observation_type: str
    disposition: str
    dimension: str
    evidence_refs: tuple[str, ...]
    assessor_ref: str
    confidence: str
    applicable: bool = True
    benchmark_ref: str | None = None
    notes_ref: str | None = None

    def validate(self) -> None:
        for key in ("observation_ref", "reviewer_ref", "review_ref", "domain_ref",
                    "rubric_version", "assessor_ref"):
            _required(getattr(self, key), key)
        if self.observation_type not in OBSERVATION_TYPES:
            raise ReviewQualityError("unsupported observation_type")
        if self.disposition not in DISPOSITIONS:
            raise ReviewQualityError("unsupported disposition")
        if self.dimension not in DIMENSIONS:
            raise ReviewQualityError("unsupported quality dimension")
        if self.confidence not in CONFIDENCE:
            raise ReviewQualityError("unsupported confidence label")
        if not self.evidence_refs or any(not x.strip() for x in self.evidence_refs):
            raise ReviewQualityError("at least one evidence reference is required")
        if self.reviewer_ref == self.assessor_ref:
            raise ReviewQualityError("reviewer cannot assess their own review")
        if self.observation_type == "REQUIRED_CHECK_OMITTED" and not self.applicable:
            raise ReviewQualityError("a non-applicable check cannot be classified as omitted")


def summarize_reviewer_observations(observations: Iterable[QualityObservation],
                                   reviewer_ref: str, domain_ref: str,
                                   rubric_version: str) -> dict:
    """Return transparent counts; no composite score, ranking, or competence verdict."""
    selected = []
    seen = set()
    for item in observations:
        item.validate()
        if item.observation_ref in seen:
            raise ReviewQualityError("duplicate observation_ref")
        seen.add(item.observation_ref)
        if item.reviewer_ref == reviewer_ref and item.domain_ref == domain_ref and item.rubric_version == rubric_version:
            selected.append(item)
    applicable = [x for x in selected if x.applicable and x.disposition != "NOT_APPLICABLE"]
    by_type = Counter(x.observation_type for x in applicable)
    by_disposition = Counter(x.disposition for x in applicable)
    by_dimension = Counter(x.dimension for x in applicable)
    return {
        "reviewer_ref": reviewer_ref,
        "domain_ref": domain_ref,
        "rubric_version": rubric_version,
        "observation_count": len(selected),
        "applicable_observation_count": len(applicable),
        "observation_type_counts": dict(sorted(by_type.items())),
        "disposition_counts": dict(sorted(by_disposition.items())),
        "dimension_counts": dict(sorted(by_dimension.items())),
        "unresolved_count": by_disposition.get("UNRESOLVED", 0),
        "confidence_counts": dict(sorted(Counter(x.confidence for x in applicable).items())),
        "evidence_refs": sorted({ref for x in applicable for ref in x.evidence_refs}),
        "interpretation": "DESCRIPTIVE_ONLY",
        "competence_determined": False,
        "limitations": [
            "Counts are not normalized for opportunity, task difficulty, exposure, or review complexity.",
            "Observations depend on rubric quality, assessor consistency, evidence availability, and sampling.",
            "Absence of an observation is not evidence of competence or absence of error.",
            "Different domains and rubric versions must not be pooled without a documented comparability study.",
            "Disagreement is not itself proof that either reviewer is wrong.",
        ],
    }


def validate_competence_evidence(evidence: dict) -> None:
    """Validate a separate competence-evidence record; role assignment is not evidence."""
    required = ("person_ref", "domain_ref", "competency_ref", "evidence_refs",
                "assessor_ref", "assessment_method", "valid_from", "status")
    for key in required:
        if key not in evidence or evidence[key] in (None, "", [], {}):
            raise ReviewQualityError(f"{key} is required")
    if evidence["person_ref"] == evidence["assessor_ref"]:
        raise ReviewQualityError("competence assessor must be distinct from subject")
    if evidence["status"] not in {"DEMONSTRATED", "PARTIALLY_DEMONSTRATED",
                                  "NOT_DEMONSTRATED", "EXPIRED", "NOT_ASSESSED",
                                  "DISPUTED", "INCONCLUSIVE"}:
        raise ReviewQualityError("unsupported competence evidence status")
    if not isinstance(evidence["evidence_refs"], list) or not evidence["evidence_refs"]:
        raise ReviewQualityError("competence evidence_refs must be a non-empty list")
    if evidence.get("valid_until") and evidence["valid_until"] < evidence["valid_from"]:
        raise ReviewQualityError("valid_until cannot precede valid_from")


def compare_review_findings(left: dict, right: dict) -> dict:
    """Compare finding records without treating disagreement as a credibility verdict."""
    for obj, label in ((left, "left"), (right, "right")):
        for key in ("finding_ref", "reviewer_ref", "criterion_ref", "position", "evidence_refs"):
            if key not in obj:
                raise ReviewQualityError(f"{label}.{key} is required")
    same_criterion = left["criterion_ref"] == right["criterion_ref"]
    same_finding = left["finding_ref"] == right["finding_ref"]
    if not same_criterion:
        classification = "CRITERION_MISMATCH"
    elif not same_finding:
        classification = "POTENTIALLY_DIFFERENT_FINDINGS"
    elif left["position"] == right["position"]:
        classification = "AGREEMENT_ON_RECORDED_POSITION"
    else:
        classification = "DISAGREEMENT_REQUIRES_RECONCILIATION"
    return {
        "classification": classification,
        "left_reviewer_ref": left["reviewer_ref"],
        "right_reviewer_ref": right["reviewer_ref"],
        "left_evidence_refs": list(left["evidence_refs"]),
        "right_evidence_refs": list(right["evidence_refs"]),
        "credibility_determined": False,
        "cause_determined": False,
        "next_step": "COMPARE_SCOPE_CRITERIA_EVIDENCE_METHODS_AND_CONTEXT",
    }


class ReviewQualityLedger:
    """Persist quality observations in the workflow registry's append-only event chain."""
    def __init__(self, registry: WorkflowRegistry):
        self.registry = registry

    def record_observation(self, workflow_id: str, event_id: str,
                           occurred_at: str, observation: QualityObservation) -> None:
        observation.validate()
        self.registry.get_instance(workflow_id)
        existing = [e for e in self.registry.list_events(workflow_id)
                    if e["event_type"] == "REVIEW_QUALITY_OBSERVED"
                    and json.loads(e["payload_json"]).get("observation_ref") == observation.observation_ref]
        if existing:
            raise RegistryError("observation_ref already exists")
        payload = asdict(observation)
        payload["evidence_refs"] = list(observation.evidence_refs)
        self.registry.record_workflow_event(
            workflow_id, event_id, "REVIEW_QUALITY_OBSERVED",
            observation.assessor_ref, occurred_at, payload,
            correlation_id=observation.review_ref,
        )

    def summarize(self, workflow_id: str, reviewer_ref: str,
                  domain_ref: str, rubric_version: str) -> dict:
        self.registry.get_instance(workflow_id)
        observations = []
        for event in self.registry.list_events(workflow_id):
            if event["event_type"] != "REVIEW_QUALITY_OBSERVED":
                continue
            data = json.loads(event["payload_json"])
            data["evidence_refs"] = tuple(data["evidence_refs"])
            observations.append(QualityObservation(**data))
        return summarize_reviewer_observations(
            observations, reviewer_ref, domain_ref, rubric_version
        )

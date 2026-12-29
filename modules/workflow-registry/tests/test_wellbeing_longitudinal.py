import copy
import json
import pathlib
import unittest

from wellbeing_longitudinal import compare_assessments, validate_assessment_history, classify_assessment_changes
from wellbeing_assessment_model import validate_assessment

ROOT = pathlib.Path(__file__).resolve().parents[3]
EXAMPLE = ROOT / "modules" / "workflow-registry" / "examples" / "wellbeing-assessment.example.json"


class WellbeingLongitudinalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        cls.current = copy.deepcopy(cls.prior)
        cls.current["assessment_id"] = "example.assessment.002"
        cls.current["created_at"] = "2026-12-29T12:00:00Z"

    def test_comparison_does_not_modify_snapshots(self):
        before = copy.deepcopy(self.prior)
        compare_assessments(self.prior, self.current)
        self.assertEqual(before, self.prior)

    def test_missing_episode_is_not_called_resolved(self):
        current = copy.deepcopy(self.current)
        current["episodes"] = []
        # A comparison may be made against a sparse record; absence is only a record fact.
        result = compare_assessments(self.prior, current)
        row = result["episode_comparisons"][0]
        self.assertEqual("NOT_PRESENT_IN_CURRENT_RECORD", row["record_status"])
        self.assertIn("does not establish resolution", row["interpretation_limit"])

    def test_newly_recorded_is_not_new_onset(self):
        current = copy.deepcopy(self.current)
        current["episodes"][0]["episode_id"] = "episode-new"
        result = compare_assessments(self.prior, current)
        row = next(x for x in result["episode_comparisons"] if x["episode_id"] == "episode-new")
        self.assertEqual("NEWLY_RECORDED", row["record_status"])
        self.assertIn("does not establish new symptom onset", row["interpretation_limit"])

    def test_different_severity_scales_are_not_compared(self):
        prior = copy.deepcopy(self.prior)
        current = copy.deepcopy(self.current)
        prior["episodes"][0]["reported_severity"] = {"scale": "NUMERIC_0_10", "value": 3}
        current["episodes"][0]["reported_severity"] = {"scale": "PERSON_DEFINED", "description": "moderate"}
        result = compare_assessments(prior, current)
        self.assertEqual("NOT_COMPARABLE", result["episode_comparisons"][0]["severity_comparison"]["state"])

    def test_same_numeric_scale_reports_direction_not_clinical_meaning(self):
        prior = copy.deepcopy(self.prior)
        current = copy.deepcopy(self.current)
        prior["episodes"][0]["reported_severity"] = {"scale": "NUMERIC_0_10", "value": 3}
        current["episodes"][0]["reported_severity"] = {"scale": "NUMERIC_0_10", "value": 6}
        result = compare_assessments(prior, current)
        self.assertEqual("INCREASED", result["episode_comparisons"][0]["severity_comparison"]["direction"])

    def test_history_requires_immutable_unique_ordered_snapshots(self):
        history = {"history_version": "1.0.0", "entries": [
            {"assessment_ref": "a1", "created_at": "2026-12-28T12:00:00Z", "snapshot_immutable": True},
            {"assessment_ref": "a2", "created_at": "2026-12-29T12:00:00Z", "snapshot_immutable": True}]}
        self.assertEqual([], validate_assessment_history(history))
        history["entries"][1]["snapshot_immutable"] = False
        self.assertIn("IMMUTABILITY", {x["code"] for x in validate_assessment_history(history)})

    def test_history_duplicate_and_out_of_order_entries_are_rejected(self):
        history = {"history_version": "1.0.0", "entries": [
            {"assessment_ref": "a1", "created_at": "2026-12-29T12:00:00Z", "snapshot_immutable": True},
            {"assessment_ref": "a1", "created_at": "2026-12-28T12:00:00Z", "snapshot_immutable": True}]}
        codes = {x["code"] for x in validate_assessment_history(history)}
        self.assertIn("DUPLICATE_REFERENCE", codes)
        self.assertIn("ORDER", codes)


    # Explicit correction metadata is descriptive, never automatic adjudication.
    def test_new_information_about_earlier_event_is_distinguished(self):
        prior = copy.deepcopy(self.prior)
        current = copy.deepcopy(self.current)
        current["evidence"] = [{
            "evidence_id": "late-evidence", "evidence_type": "SELF_REPORT",
            "proposition": "Earlier symptom report", "episode_ref": prior["episodes"][0]["episode_id"],
            "source": {"source_ref": "source:synthetic"}, "event_time": "2026-12-27T09:00:00Z",
            "collected_at": "2026-12-29T11:00:00Z", "disposition": "SUPPORTS"
        }]
        result = classify_assessment_changes(prior, current)
        event = next(x for x in result["events"] if x.get("evidence_ref") == "late-evidence")
        self.assertEqual("NEWLY_OBTAINED_INFORMATION_ABOUT_EARLIER_EVENT", event["classification"])

    def test_explicit_correction_requires_human_review(self):
        prior = copy.deepcopy(self.prior)
        current = copy.deepcopy(self.current)
        current["evidence"] = [{
            "evidence_id": "corrected-evidence", "evidence_type": "RECORD_EXTRACT",
            "proposition": "Correction to earlier record", "source": {"source_ref": "source:synthetic"},
            "event_time": "2026-12-29T10:00:00Z", "collected_at": "2026-12-29T11:00:00Z",
            "disposition": "SUPPORTS", "record_relation": "CORRECTION",
            "supersedes_evidence_refs": ["old-evidence"]
        }]
        result = classify_assessment_changes(prior, current)
        event = next(x for x in result["events"] if x.get("evidence_ref") == "corrected-evidence")
        self.assertEqual("EXPLICIT_CORRECTION", event["classification"])
        self.assertTrue(result["review_required"])

    def test_conflicting_source_dispositions_are_flagged_not_resolved(self):
        prior = copy.deepcopy(self.prior)
        current = copy.deepcopy(self.current)
        episode = prior["episodes"][0]["episode_id"]
        prior["evidence"] = [{
            "evidence_id": "ev-a", "evidence_type": "SELF_REPORT",
            "proposition": "Same proposition", "episode_ref": episode,
            "source": {"source_ref": "source:a"}, "collected_at": "2026-12-28T12:00:00Z",
            "disposition": "SUPPORTS"
        }]
        current["evidence"] = [{
            "evidence_id": "ev-b", "evidence_type": "THIRD_PARTY_REPORT",
            "proposition": "Same proposition", "episode_ref": episode,
            "source": {"source_ref": "source:b"}, "collected_at": "2026-12-29T11:00:00Z",
            "disposition": "CONTRADICTS"
        }]
        result = classify_assessment_changes(prior, current)
        event = next(x for x in result["events"] if x["kind"] == "CONFLICTING_EVIDENCE_DISPOSITIONS")
        self.assertEqual("HUMAN_REVIEW", event["review"])
        self.assertIn("does not determine", event["interpretation_limit"])

    def test_measurement_method_change_is_not_a_trend(self):
        prior = copy.deepcopy(self.prior)
        current = copy.deepcopy(self.current)
        prior["evidence"] = [{
            "evidence_id": "m1", "evidence_type": "INSTRUMENT_MEASUREMENT",
            "proposition": "measurement", "episode_ref": "episode-x",
            "source": {"source_ref": "device:a"}, "collected_at": "2026-12-28T12:00:00Z",
            "disposition": "SUPPORTS",
            "measurement": {"value": 4, "unit": "unit", "method": "method-a", "conditions": "rest"}
        }]
        current["evidence"] = [{
            "evidence_id": "m2", "evidence_type": "INSTRUMENT_MEASUREMENT",
            "proposition": "measurement", "episode_ref": "episode-x",
            "source": {"source_ref": "device:b"}, "collected_at": "2026-12-29T11:00:00Z",
            "disposition": "SUPPORTS",
            "measurement": {"value": 8, "unit": "unit", "method": "method-b", "conditions": "after activity"}
        }]
        result = classify_assessment_changes(prior, current)
        event = next(x for x in result["events"] if x["kind"] == "MEASUREMENT_COMPARABILITY_CHANGED")
        self.assertEqual("METHOD_OR_CONTEXT_CHANGED", event["comparison"]["state"])


if __name__ == "__main__":
    unittest.main()

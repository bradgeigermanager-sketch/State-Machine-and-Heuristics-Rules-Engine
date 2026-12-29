import copy
import json
import pathlib
import unittest

from wellbeing_longitudinal import compare_assessments, validate_assessment_history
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


if __name__ == "__main__":
    unittest.main()

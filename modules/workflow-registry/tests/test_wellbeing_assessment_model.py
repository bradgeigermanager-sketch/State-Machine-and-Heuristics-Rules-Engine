import copy
import json
import pathlib
import unittest

from wellbeing_assessment_model import validate_assessment, is_valid_assessment

ROOT = pathlib.Path(__file__).resolve().parents[3]
EXAMPLE = ROOT / "modules" / "workflow-registry" / "examples" / "wellbeing-assessment.example.json"


class WellbeingAssessmentModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_synthetic_example_is_structurally_valid(self):
        self.assertEqual([], validate_assessment(self.record))
        self.assertTrue(is_valid_assessment(self.record))

    def test_missing_onset_is_not_silently_accepted_as_known(self):
        record = copy.deepcopy(self.record)
        record["episodes"][0]["onset"] = {"state": "KNOWN"}
        codes = {item["code"] for item in validate_assessment(record)}
        self.assertIn("ONSET_TIME", codes)

    def test_unresolved_assessment_states_remain_explicit(self):
        record = copy.deepcopy(self.record)
        record["episodes"][0]["assessment_state"] = "UNKNOWN"
        record["episodes"][0]["onset"] = {"state": "NOT_ASSESSED"}
        self.assertEqual([], validate_assessment(record))

    def test_numeric_severity_requires_valid_declared_scale_and_range(self):
        record = copy.deepcopy(self.record)
        record["episodes"][0]["reported_severity"] = {"scale": "NUMERIC_0_10", "value": 11}
        codes = {item["code"] for item in validate_assessment(record)}
        self.assertIn("SEVERITY_VALUE", codes)

    def test_measurement_requires_unit_and_method(self):
        record = copy.deepcopy(self.record)
        record["evidence"][1]["measurement"] = {"value": 4}
        codes = {item["code"] for item in validate_assessment(record)}
        self.assertIn("MEASUREMENT_CONTEXT", codes)

    def test_evidence_references_must_resolve(self):
        record = copy.deepcopy(self.record)
        record["episodes"][0]["evidence_refs"].append("missing-evidence")
        codes = {item["code"] for item in validate_assessment(record)}
        self.assertIn("DANGLING_EVIDENCE", codes)

    def test_timezone_is_required_for_timestamps(self):
        record = copy.deepcopy(self.record)
        record["created_at"] = "2026-12-28T12:00:00"
        codes = {item["code"] for item in validate_assessment(record)}
        self.assertIn("TIMESTAMP", codes)

    def test_no_intervention_does_not_require_a_response_claim(self):
        record = copy.deepcopy(self.record)
        record["interventions"][0]["performed_state"] = "NOT_ASSESSED"
        record["interventions"][0]["response"] = "NOT_ASSESSED"
        self.assertEqual([], validate_assessment(record))

    def test_duplicate_ids_are_rejected(self):
        record = copy.deepcopy(self.record)
        record["evidence"].append(copy.deepcopy(record["evidence"][0]))
        codes = {item["code"] for item in validate_assessment(record)}
        self.assertIn("DUPLICATE_ID", codes)


if __name__ == "__main__":
    unittest.main()

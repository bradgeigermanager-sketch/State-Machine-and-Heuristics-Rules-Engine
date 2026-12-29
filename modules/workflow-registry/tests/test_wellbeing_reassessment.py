import unittest

from wellbeing_reassessment import evaluate_freshness, evaluate_reassessment, validate_policy


POLICY = {
    "policy_ref": "test.policy", "policy_version": "1.0.0",
    "max_age_seconds": {"self_report": 3600, "instrument_measurement": 600},
    "mandatory_triggers": ["EXPLICIT_CORRECTION", "CONFLICTING_EVIDENCE_DISPOSITIONS"],
    "optional_triggers": ["EXPLICIT_ADDENDUM"],
    "invalidating_context_keys": ["decision_environment"],
    "unknown_age_action": "HUMAN_REVIEW",
}


class WellbeingReassessmentTests(unittest.TestCase):
    def test_valid_policy(self):
        self.assertEqual([], validate_policy(POLICY))

    def test_stale_information_is_preserved_and_reviewed(self):
        result = evaluate_freshness(
            {"item_ref": "i1", "information_type": "self_report",
             "last_verified_at": "2026-12-28T10:00:00Z"},
            POLICY, "2026-12-28T12:00:00Z")
        self.assertEqual("STALE_UNDER_POLICY", result["state"])
        self.assertEqual("HUMAN_REVIEW", result["review"])
        self.assertIn("preserved", result["reason"])

    def test_unknown_age_does_not_become_fresh(self):
        result = evaluate_freshness({"information_type": "self_report"}, POLICY,
                                    "2026-12-28T12:00:00Z")
        self.assertEqual("AGE_UNKNOWN", result["state"])
        self.assertEqual("HUMAN_REVIEW", result["review"])

    def test_unknown_information_type_requires_review(self):
        result = evaluate_freshness(
            {"information_type": "unlisted", "last_verified_at": "2026-12-28T11:00:00Z"},
            POLICY, "2026-12-28T12:00:00Z")
        self.assertEqual("NO_FRESHNESS_RULE", result["state"])

    def test_future_timestamp_requires_review(self):
        result = evaluate_freshness(
            {"information_type": "self_report", "last_verified_at": "2026-12-28T13:00:00Z"},
            POLICY, "2026-12-28T12:00:00Z")
        self.assertEqual("FUTURE_VERIFICATION_TIMESTAMP", result["state"])

    def test_mandatory_trigger_takes_precedence(self):
        result = evaluate_reassessment(
            {"assessment_ref": "a1"}, POLICY, "2026-12-28T12:00:00Z",
            [{"classification": "EXPLICIT_CORRECTION"}])
        self.assertEqual("MANDATORY_REASSESSMENT", result["state"])

    def test_optional_trigger_is_not_mandatory(self):
        result = evaluate_reassessment(
            {"assessment_ref": "a1"}, POLICY, "2026-12-28T12:00:00Z",
            [{"classification": "EXPLICIT_ADDENDUM"}])
        self.assertEqual("OPTIONAL_REVIEW", result["state"])

    def test_context_change_only_triggers_declared_keys(self):
        assessment = {"assessment_ref": "a1",
                      "context_snapshot": {"decision_environment": "A", "unrelated": 1},
                      "current_context": {"decision_environment": "B", "unrelated": 2}}
        result = evaluate_reassessment(assessment, POLICY, "2026-12-28T12:00:00Z")
        self.assertEqual("MANDATORY_REASSESSMENT", result["state"])
        self.assertEqual(["CONTEXT_CHANGED:decision_environment"],
                         [x["trigger"] for x in result["triggers"]])

    def test_missing_context_is_review_not_assumed_unchanged(self):
        result = evaluate_reassessment(
            {"context_snapshot": {"decision_environment": "A"}, "current_context": {}},
            POLICY, "2026-12-28T12:00:00Z")
        self.assertEqual("HUMAN_REVIEW", result["state"])

    def test_no_trigger_does_not_claim_assessment_is_valid(self):
        result = evaluate_reassessment({"assessment_ref": "a1"}, POLICY,
                                       "2026-12-28T12:00:00Z")
        self.assertEqual("NO_POLICY_TRIGGER_IDENTIFIED", result["state"])
        self.assertEqual("NONE", result["automatic_disposition"])
        self.assertIn("true or false", result["interpretation_limit"])


if __name__ == "__main__":
    unittest.main()

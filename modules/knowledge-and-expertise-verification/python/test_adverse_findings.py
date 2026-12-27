import unittest
from datetime import datetime, timezone, timedelta

from adverse_findings import (
    ConductRecord, EvidenceState, ExpectationRecord, FindingState,
    OpportunityRecord, ReviewRecord, evaluate_alleged_breach,
)

NOW = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)


def fixture(**overrides):
    expectation = ExpectationRecord("E-1", True, True, True, True, True, True,
        "published role standard", NOW - timedelta(days=10), NOW + timedelta(days=10))
    opportunity = OpportunityRecord(True, True, True, True, True)
    conduct = ConductRecord(EvidenceState.SUPPORTED, True, True, True, NOW, "defined criterion not met")
    review = ReviewRecord(True, True, True, True)
    values = dict(expectation=expectation, opportunity=opportunity, conduct=conduct, review=review)
    values.update(overrides)
    return evaluate_alleged_breach(**values, assessed_at=NOW)


class AdverseFindingTests(unittest.TestCase):
    def test_complete_fair_evidence_supports_only_scoped_breach(self):
        result = fixture()
        self.assertEqual(result.state, FindingState.BREACH_SUPPORTED)
        self.assertTrue(result.breach_supported)
        self.assertFalse(result.culpability_determined)

    def test_implied_expectation_never_supports_adverse_finding(self):
        e = ExpectationRecord("E-1", False, True, True, True, True, True,
            "custom", NOW - timedelta(days=1))
        self.assertEqual(fixture(expectation=e).state, FindingState.NOT_ASSESSABLE)

    def test_uncommunicated_expectation_not_assessable(self):
        e = ExpectationRecord("E-1", True, True, True, False, True, True,
            "policy", NOW - timedelta(days=1))
        self.assertEqual(fixture(expectation=e).state, FindingState.NOT_ASSESSABLE)

    def test_no_reasonable_opportunity_blocks_finding(self):
        o = OpportunityRecord(False, True, True, True, True)
        self.assertEqual(fixture(opportunity=o).state, FindingState.NOT_ASSESSABLE)

    def test_missing_access_blocks_finding(self):
        o = OpportunityRecord(True, False, True, True, True)
        self.assertEqual(fixture(opportunity=o).state, FindingState.NOT_ASSESSABLE)

    def test_unresolved_transition_phase_is_unknown(self):
        o = OpportunityRecord(True, True, True, True, False)
        self.assertEqual(fixture(opportunity=o).state, FindingState.UNKNOWN)

    def test_invalid_assessment_process_blocks_finding(self):
        r = ReviewRecord(False, True, True, True)
        self.assertEqual(fixture(review=r).state, FindingState.NOT_ASSESSABLE)

    def test_subject_response_must_be_considered(self):
        r = ReviewRecord(True, True, False, True)
        self.assertEqual(fixture(review=r).state, FindingState.NOT_ASSESSABLE)

    def test_material_exceptions_must_be_considered(self):
        r = ReviewRecord(True, True, True, False)
        self.assertEqual(fixture(review=r).state, FindingState.NOT_ASSESSABLE)

    def test_conflicting_evidence_is_not_averaged(self):
        c = ConductRecord(EvidenceState.CONFLICTED, True, True, True, NOW, "conflict")
        self.assertEqual(fixture(conduct=c).state, FindingState.CONFLICTED)

    def test_unreliable_or_unprovenanced_evidence_is_unknown(self):
        c = ConductRecord(EvidenceState.SUPPORTED, False, False, True, NOW, "claim")
        self.assertEqual(fixture(conduct=c).state, FindingState.UNKNOWN)

    def test_out_of_scope_evidence_is_unknown(self):
        c = ConductRecord(EvidenceState.SUPPORTED, True, True, False, NOW, "unrelated")
        self.assertEqual(fixture(conduct=c).state, FindingState.UNKNOWN)

    def test_evidence_before_effective_date_is_not_assessable(self):
        c = ConductRecord(EvidenceState.SUPPORTED, True, True, True,
                          NOW - timedelta(days=20), "earlier")
        self.assertEqual(fixture(conduct=c).state, FindingState.NOT_ASSESSABLE)

    def test_evidence_after_expiry_is_not_assessable(self):
        c = ConductRecord(EvidenceState.SUPPORTED, True, True, True,
                          NOW + timedelta(days=11), "later")
        self.assertEqual(fixture(conduct=c).state, FindingState.NOT_ASSESSABLE)

    def test_refuting_evidence_does_not_support_breach(self):
        c = ConductRecord(EvidenceState.REFUTED, True, True, True, NOW, "criterion met")
        result = fixture(conduct=c)
        self.assertEqual(result.state, FindingState.NO_BREACH_SUPPORTED)
        self.assertFalse(result.breach_supported)

    def test_missing_evidence_is_unknown_not_false(self):
        c = ConductRecord(EvidenceState.UNKNOWN, True, True, True, NOW, "incomplete")
        self.assertEqual(fixture(conduct=c).state, FindingState.UNKNOWN)

    def test_required_causation_must_be_supported(self):
        r = ReviewRecord(True, True, True, True, causation_required=True,
                         causation_result=EvidenceState.UNKNOWN)
        self.assertEqual(fixture(review=r).state, FindingState.UNKNOWN)

    def test_conflicted_causation_surfaces_conflict(self):
        r = ReviewRecord(True, True, True, True, causation_required=True,
                         causation_result=EvidenceState.CONFLICTED)
        self.assertEqual(fixture(review=r).state, FindingState.CONFLICTED)

    def test_timezone_is_required(self):
        e = ExpectationRecord("E-1", True, True, True, True, True, True,
            "policy", datetime(2026, 12, 1))
        with self.assertRaises(ValueError):
            fixture(expectation=e)


if __name__ == "__main__":
    unittest.main()

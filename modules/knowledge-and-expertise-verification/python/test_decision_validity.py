import unittest
from decision_validity import (
    DecisionEvidence, DecisionKind, DecisionRecord, DecisionRequirement,
    DecisionState, DecisionHistory, ReviewEvent, TruthState, append_review,
    evaluate_decision, validate_review_event,
)


def record(**changes):
    base = dict(
        decision_id="D-1", kind=DecisionKind.ACCESS, subject_id="S-1",
        scope="read:dataset-A", purpose="perform assigned analysis",
        decision_maker="reviewer-7", authority_basis="delegation-3",
        authorized_to_decide=True, impartiality_checked=True,
        notice_given=True, response_opportunity=True,
        applicable_rules_identified=True, effective_from="2026-01-01T00:00:00Z",
        effective_until="2027-01-01T00:00:00Z",
        requirements=(DecisionRequirement("identity", "identity verified"),
                      DecisionRequirement("need", "business need established")),
        evidence=(DecisionEvidence("ev-1", "identity", TruthState.SUPPORTED, True, True, True, True),
                  DecisionEvidence("ev-2", "need", TruthState.SUPPORTED, True, True, True, True)),
        substantive_result=TruthState.SUPPORTED, recorded_at="2026-01-01T00:00:00Z",
        supersedes_decision_id=None, unresolved_conflict=False,
    )
    base.update(changes)
    return DecisionRecord(**base)


class DecisionValidityTests(unittest.TestCase):
    def test_complete_decision_valid_for_reliance(self):
        self.assertEqual(evaluate_decision(record(), "2026-06-01T00:00:00Z").state,
                         DecisionState.VALID_FOR_RELIANCE)

    def test_no_decision_maker_authority_invalid(self):
        self.assertEqual(evaluate_decision(record(authorized_to_decide=False),
            "2026-06-01T00:00:00Z").state, DecisionState.INVALID)

    def test_missing_notice_incomplete(self):
        r = evaluate_decision(record(notice_given=False), "2026-06-01T00:00:00Z")
        self.assertEqual(r.state, DecisionState.INCOMPLETE)
        self.assertIn("notice", r.missing_requirements)

    def test_missing_response_opportunity_incomplete(self):
        self.assertEqual(evaluate_decision(record(response_opportunity=False),
            "2026-06-01T00:00:00Z").state, DecisionState.INCOMPLETE)

    def test_absent_mandatory_evidence_incomplete(self):
        d = record(evidence=())
        self.assertEqual(evaluate_decision(d, "2026-06-01T00:00:00Z").state,
                         DecisionState.INCOMPLETE)

    def test_unreliable_evidence_not_accepted(self):
        e = (DecisionEvidence("e", "identity", TruthState.SUPPORTED, False, True, True, True),
             DecisionEvidence("f", "need", TruthState.SUPPORTED, True, True, True, True))
        self.assertEqual(evaluate_decision(record(evidence=e),
            "2026-06-01T00:00:00Z").state, DecisionState.INCOMPLETE)

    def test_refuted_mandatory_requirement_invalid(self):
        e = (DecisionEvidence("e", "identity", TruthState.REFUTED, True, True, True, True),
             DecisionEvidence("f", "need", TruthState.SUPPORTED, True, True, True, True))
        self.assertEqual(evaluate_decision(record(evidence=e),
            "2026-06-01T00:00:00Z").state, DecisionState.INVALID)

    def test_conflicted_evidence_not_averaged(self):
        e = (DecisionEvidence("e", "identity", TruthState.CONFLICTED, True, True, True, True),)
        self.assertEqual(evaluate_decision(record(evidence=e),
            "2026-06-01T00:00:00Z").state, DecisionState.CONFLICTED)

    def test_future_decision_not_yet_effective(self):
        self.assertEqual(evaluate_decision(record(), "2025-12-31T00:00:00Z").state,
                         DecisionState.INCOMPLETE)

    def test_expired_decision_not_current(self):
        self.assertEqual(evaluate_decision(record(), "2027-01-01T00:00:00Z").state,
                         DecisionState.EXPIRED)

    def test_empty_interval_invalid(self):
        d = record(effective_until="2026-01-01T00:00:00Z")
        self.assertEqual(evaluate_decision(d, "2026-06-01T00:00:00Z").state,
                         DecisionState.INVALID)

    def test_substantive_unknown_separate_from_procedure(self):
        r = evaluate_decision(record(substantive_result=TruthState.UNKNOWN),
                              "2026-06-01T00:00:00Z")
        self.assertEqual(r.state, DecisionState.REQUIRES_REVIEW)
        self.assertEqual(r.procedural_validity, TruthState.SUPPORTED)
        self.assertEqual(r.substantive_support, TruthState.UNKNOWN)

    def test_substantive_conflict_separate_from_procedure(self):
        r = evaluate_decision(record(substantive_result=TruthState.CONFLICTED),
                              "2026-06-01T00:00:00Z")
        self.assertEqual(r.state, DecisionState.CONFLICTED)
        self.assertEqual(r.procedural_validity, TruthState.SUPPORTED)

    def test_unresolved_decision_conflict_blocks_reliance(self):
        self.assertEqual(evaluate_decision(record(unresolved_conflict=True),
            "2026-06-01T00:00:00Z").state, DecisionState.CONFLICTED)

    def test_non_applicable_requirement_is_not_required(self):
        reqs = (DecisionRequirement("identity", "identity verified"),
                DecisionRequirement("security", "security review", applies=False))
        ev = (DecisionEvidence("e", "identity", TruthState.SUPPORTED, True, True, True, True),)
        self.assertEqual(evaluate_decision(record(requirements=reqs, evidence=ev),
            "2026-06-01T00:00:00Z").state, DecisionState.VALID_FOR_RELIANCE)


class ReviewHistoryTests(unittest.TestCase):
    def event(self, **changes):
        base = dict(review_id="R-1", target_decision_id="D-1",
            kind=DecisionKind.APPEAL, reviewer="independent-reviewer",
            authority_basis="appeal-policy-2", independent=True,
            evidence_state=TruthState.SUPPORTED, outcome="UPHELD",
            recorded_at="2026-06-02T00:00:00Z")
        base.update(changes)
        return ReviewEvent(**base)

    def test_appeal_appends_without_mutating_original(self):
        original = DecisionHistory("D-1", ())
        updated = append_review(original, self.event())
        self.assertEqual(original.events, ())
        self.assertEqual(len(updated.events), 1)

    def test_review_must_target_exact_original(self):
        valid, errors = validate_review_event(self.event(target_decision_id="D-2"), "D-1")
        self.assertFalse(valid)
        self.assertTrue(errors)

    def test_consequential_review_requires_independence(self):
        valid, _ = validate_review_event(self.event(independent=False), "D-1")
        self.assertFalse(valid)

    def test_reversal_requires_superseding_record(self):
        valid, errors = validate_review_event(
            self.event(kind=DecisionKind.REVERSAL), "D-1")
        self.assertFalse(valid)
        self.assertIn("reversal must point to a superseding decision record", errors)

    def test_reversal_links_new_decision(self):
        valid, _ = validate_review_event(
            self.event(kind=DecisionKind.REVERSAL, superseding_decision_id="D-2"), "D-1")
        self.assertTrue(valid)

    def test_duplicate_review_id_rejected(self):
        h = DecisionHistory("D-1", (self.event(),))
        with self.assertRaises(ValueError):
            append_review(h, self.event())


if __name__ == "__main__":
    unittest.main()

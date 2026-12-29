import unittest

from causal_attribution import (
    CausalEvidence, EpistemicStatus, InquiryRecord, PropositionKind,
    association_entails_cause_or_motive, evaluate_causal_proposition,
    evaluate_reason_inquiry,
)


class CausalAttributionTests(unittest.TestCase):
    def test_not_searched_is_not_no_record(self):
        result = evaluate_reason_inquiry(InquiryRecord())
        self.assertEqual(result.status, EpistemicStatus.NOT_SEEKED)
        self.assertIn("not been searched", result.permitted_conclusion)

    def test_limited_search_cannot_claim_no_record(self):
        result = evaluate_reason_inquiry(InquiryRecord(
            sources_searched=("email",), search_scope_recorded=False,
            search_date_recorded=True, participant_clarification_sought=True,
        ))
        self.assertEqual(result.status, EpistemicStatus.UNKNOWN)

    def test_documented_search_is_scope_limited(self):
        result = evaluate_reason_inquiry(InquiryRecord(
            sources_expected=("decision log", "email"),
            sources_searched=("decision log",), search_scope_recorded=True,
            search_date_recorded=True, requests_and_responses_recorded=True,
        ))
        self.assertEqual(result.status, EpistemicStatus.NOT_DOCUMENTED)
        self.assertTrue(result.limitations)

    def test_unknown_cause_stays_unknown(self):
        result = evaluate_causal_proposition(CausalEvidence(
            PropositionKind.CAUSE, EpistemicStatus.UNKNOWN
        ))
        self.assertEqual(result.status, EpistemicStatus.UNKNOWN)

    def test_outcome_does_not_establish_motive(self):
        result = evaluate_causal_proposition(CausalEvidence(
            PropositionKind.MOTIVATION, EpistemicStatus.ESTABLISHED,
            evidence_ids=("outcome-1",), reliable=True, scope_defined=True,
        ))
        self.assertEqual(result.status, EpistemicStatus.UNKNOWN)

    def test_stated_reason_does_not_establish_actual_rationale(self):
        result = evaluate_causal_proposition(CausalEvidence(
            PropositionKind.RATIONALE_OPERATIVE, EpistemicStatus.ESTABLISHED,
            evidence_ids=("memo-1",), reliable=True, scope_defined=True,
            stated_reason_only=True, direct=True,
        ))
        self.assertEqual(result.status, EpistemicStatus.UNKNOWN)

    def test_stated_reason_can_support_only_that_it_was_stated(self):
        result = evaluate_causal_proposition(CausalEvidence(
            PropositionKind.RATIONALE_STATED, EpistemicStatus.ESTABLISHED,
            evidence_ids=("memo-1",), scope_defined=True,
        ))
        self.assertEqual(result.status, EpistemicStatus.ESTABLISHED)
        self.assertIn("not thereby established", result.permitted_conclusion)

    def test_causal_claim_requires_alternative_causes(self):
        result = evaluate_causal_proposition(CausalEvidence(
            PropositionKind.CAUSE, EpistemicStatus.ESTABLISHED,
            evidence_ids=("log-1",), reliable=True, scope_defined=True,
        ))
        self.assertEqual(result.status, EpistemicStatus.UNKNOWN)

    def test_bounded_inference_must_show_premises_and_alternatives(self):
        result = evaluate_causal_proposition(CausalEvidence(
            PropositionKind.CAUSE, EpistemicStatus.SUPPORTED_INFERENCE,
            premises=("premise-1",), alternatives_considered=True,
            scope_defined=True,
        ))
        self.assertEqual(result.status, EpistemicStatus.SUPPORTED_INFERENCE)
        self.assertIn("not direct", result.limitations[0].lower())

    def test_association_never_entails_cause_or_motive(self):
        for relation in ("proximity", "role", "access", "affiliation", "opportunity"):
            self.assertFalse(association_entails_cause_or_motive(relation))

    def test_contrary_evidence_preserves_dispute(self):
        result = evaluate_causal_proposition(CausalEvidence(
            PropositionKind.CAUSE, EpistemicStatus.ESTABLISHED,
            evidence_ids=("a",), reliable=True, scope_defined=True,
            alternatives_considered=True, contrary_evidence=True,
        ))
        self.assertEqual(result.status, EpistemicStatus.DISPUTED)


if __name__ == "__main__":
    unittest.main()

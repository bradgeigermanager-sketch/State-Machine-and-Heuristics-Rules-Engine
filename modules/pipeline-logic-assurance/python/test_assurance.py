import unittest

from assurance import (
    Finding, IntegrationCandidate, Invocation, Verdict, assess_finding,
    assess_integration, assess_invocation, independent_source_count,
    non_entailment_checks,
)


class AssuranceTests(unittest.TestCase):
    def valid_invocation(self, **changes):
        values = dict(purpose="Verify a specified public claim", authority_basis="documented review purpose",
                      relevant=True, necessary=True, privacy_cleared=True, permitted_scope=True,
                      prerequisites_met=True)
        values.update(changes)
        return Invocation(**values)

    def valid_finding(self, **changes):
        values = dict(finding_id="f1", source_id="src1", source_group="publisher-A",
                      claim_id="claim1", relevant_to_claim=True, source_characterized=True,
                      identity_resolved=True, temporally_adequate=True, claim_supported=True)
        values.update(changes)
        return Finding(**values)

    def test_valid_invocation_allowed(self):
        self.assertEqual(assess_invocation(self.valid_invocation()).verdict, Verdict.ALLOW_LIMITED)

    def test_missing_purpose_holds(self):
        self.assertEqual(assess_invocation(self.valid_invocation(purpose=" ")).verdict, Verdict.HOLD_REVIEW)

    def test_privacy_failure_rejects_invocation(self):
        self.assertEqual(assess_invocation(self.valid_invocation(privacy_cleared=False)).verdict, Verdict.REJECT_INVOCATION)

    def test_irrelevant_input_is_not_invoked(self):
        self.assertEqual(assess_invocation(self.valid_invocation(relevant=False)).verdict, Verdict.HOLD_REVIEW)

    def test_unmet_prerequisite_holds(self):
        self.assertEqual(assess_invocation(self.valid_invocation(prerequisites_met=False)).verdict, Verdict.HOLD_REVIEW)

    def test_unresolved_identity_holds_finding(self):
        self.assertEqual(assess_finding(self.valid_finding(identity_resolved=False), 2).verdict, Verdict.HOLD_REVIEW)

    def test_stale_finding_holds(self):
        self.assertEqual(assess_finding(self.valid_finding(temporally_adequate=False), 2).verdict, Verdict.HOLD_REVIEW)

    def test_conflict_is_preserved_and_held(self):
        result = assess_finding(self.valid_finding(materially_contradicted=True), 3)
        self.assertEqual(result.verdict, Verdict.HOLD_REVIEW)
        self.assertIn("material_conflicting_evidence_preserved", result.reasons)

    def test_high_impact_requires_human_review(self):
        self.assertEqual(assess_finding(self.valid_finding(high_impact=True), 2).verdict, Verdict.HOLD_REVIEW)

    def test_one_source_requires_corroboration(self):
        self.assertEqual(assess_finding(self.valid_finding(), 1).verdict, Verdict.CORROBORATE)

    def test_independent_sources_allow_limited_use(self):
        self.assertEqual(assess_finding(self.valid_finding(), 2).verdict, Verdict.ALLOW_LIMITED)

    def test_same_source_copies_are_not_independent(self):
        self.assertEqual(independent_source_count(("same-lineage", "same-lineage", "same-lineage")), 1)

    def test_distinct_source_lineages_count(self):
        self.assertEqual(independent_source_count(("source-A", "source-B")), 2)

    def test_irrelevant_finding_disregarded_for_this_purpose(self):
        self.assertEqual(assess_finding(self.valid_finding(relevant_to_claim=False), 2).verdict, Verdict.DISREGARD_FOR_PURPOSE)

    def test_integration_requires_entailment(self):
        candidate = IntegrationCandidate("Person", "Organization", "member_of", True, True, True, False)
        self.assertEqual(assess_integration(candidate).verdict, Verdict.HOLD_REVIEW)

    def test_incompatible_temporal_scope_blocks_integration(self):
        candidate = IntegrationCandidate("Place", "Event", "near", True, False, True, True)
        self.assertEqual(assess_integration(candidate).verdict, Verdict.HOLD_REVIEW)

    def test_valid_explicit_relation_allows_limited_integration(self):
        candidate = IntegrationCandidate("Place", "Facility", "within_distance_of", True, True, True, True)
        self.assertEqual(assess_integration(candidate).verdict, Verdict.ALLOW_LIMITED)

    def test_irrelevant_relationship_is_disregarded_not_deleted(self):
        result = assess_integration(IntegrationCandidate("A", "B", "related_to", False, True, True, True))
        self.assertEqual(result.verdict, Verdict.DISREGARD_FOR_PURPOSE)
        self.assertTrue(result.audit_required)

    def test_all_non_entailment_rules(self):
        cases = [
            ({"unknown", "conclude_false"}, "unknown_does_not_entail_false"),
            ({"no_results", "conclude_nonexistent"}, "no_results_do_not_entail_nonexistence"),
            ({"not_measured", "conclude_zero"}, "not_measured_does_not_entail_zero"),
            ({"not_recorded", "conclude_not_occurred"}, "not_recorded_does_not_entail_not_occurred"),
            ({"association", "conclude_endorsement"}, "association_does_not_entail_endorsement"),
            ({"association", "conclude_wrongdoing"}, "association_does_not_entail_wrongdoing"),
            ({"proximity", "conclude_contact"}, "proximity_does_not_entail_contact"),
            ({"proximity", "conclude_causation"}, "proximity_does_not_entail_causation"),
            ({"authenticated", "conclude_true"}, "authentication_does_not_entail_truth"),
            ({"coordinate", "conclude_occupancy"}, "coordinate_does_not_entail_occupancy"),
            ({"repeated_same_source", "conclude_independent"}, "repetition_does_not_entail_independence"),
        ]
        for facts, expected in cases:
            with self.subTest(expected=expected):
                self.assertIn(expected, non_entailment_checks(frozenset(facts)))

    def test_not_allows_claim_without_support(self):
        result = assess_finding(self.valid_finding(claim_supported=False), 3)
        self.assertEqual(result.verdict, Verdict.CORROBORATE)

    def test_source_provenance_missing_holds(self):
        self.assertEqual(assess_finding(self.valid_finding(source_characterized=False), 3).verdict, Verdict.HOLD_REVIEW)

    def test_out_of_scope_invocation_rejected(self):
        self.assertEqual(assess_invocation(self.valid_invocation(permitted_scope=False)).verdict, Verdict.REJECT_INVOCATION)


if __name__ == "__main__":
    unittest.main()

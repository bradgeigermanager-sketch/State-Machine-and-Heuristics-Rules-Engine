import unittest

from fact_check import (
    Claim, Evidence, PriorStatus, Verdict, assess_claim, bayesian_update, initial_prior,
)


class FactCheckTests(unittest.TestCase):
    def setUp(self):
        self.claim = Claim(
            exact_text="Claim X occurred in population P during period T.",
            claim_type="factual",
            operational_definition="Occurrence measured using definition D",
            reference_class="Population P during period T",
            time_scope="period T",
            geography="region G",
            population="population P",
        )
        self.prior = initial_prior(self.claim, 0.2, (0.1, 0.3), "official dataset citation")

    def evidence(self, evidence_id, direction="supports", group="g1", lineage="source-1",
                 directness="direct", method=True):
        return Evidence(evidence_id, evidence_id, lineage, direction, True,
                        directness, method, group)

    def test_missing_base_rate_is_unquantified_not_fifty_percent(self):
        prior = initial_prior(self.claim)
        self.assertEqual(prior.status, PriorStatus.UNQUANTIFIED_PRIOR)
        self.assertIsNone(prior.probability)

    def test_prior_requires_reference_class_and_scope(self):
        incomplete = Claim("X", "factual", operational_definition="D")
        self.assertEqual(initial_prior(incomplete, 0.4, base_rate_source="source").status,
                         PriorStatus.UNQUANTIFIED_PRIOR)

    def test_prior_interval_validation(self):
        with self.assertRaises(ValueError):
            initial_prior(self.claim, 0.2, (0.25, 0.3), "source")

    def test_prior_rejects_invalid_probability(self):
        with self.assertRaises(ValueError):
            initial_prior(self.claim, 1.0, base_rate_source="source")

    def test_bayes_update_with_neutral_lr(self):
        self.assertAlmostEqual(bayesian_update(0.2, (1.0,)), 0.2)

    def test_bayes_update_increases_with_supportive_lr(self):
        self.assertGreater(bayesian_update(0.2, (3.0,)), 0.2)

    def test_bayes_update_decreases_with_contradictory_lr(self):
        self.assertLess(bayesian_update(0.2, (0.25,)), 0.2)

    def test_opinion_not_checkable(self):
        claim = Claim("This is terrible", "opinion")
        self.assertEqual(assess_claim(claim, (), self.prior).verdict, Verdict.NOT_CHECKABLE)

    def test_no_results_not_false(self):
        result = assess_claim(self.claim, (), self.prior)
        self.assertEqual(result.verdict, Verdict.INSUFFICIENT_EVIDENCE)
        self.assertIn("not disproof", result.reasons[0])

    def test_one_source_not_enough_for_supported(self):
        result = assess_claim(self.claim, (self.evidence("e1"),), self.prior)
        self.assertEqual(result.verdict, Verdict.INSUFFICIENT_EVIDENCE)

    def test_independent_direct_support_can_support(self):
        items = (self.evidence("e1", group="A", lineage="L1"),
                 self.evidence("e2", group="B", lineage="L2"))
        self.assertEqual(assess_claim(self.claim, items, self.prior).verdict, Verdict.SUPPORTED)

    def test_copies_same_group_not_independent(self):
        items = (self.evidence("e1", group="A", lineage="L1"),
                 self.evidence("e2", group="A", lineage="L1"))
        self.assertEqual(assess_claim(self.claim, items, self.prior).verdict, Verdict.INSUFFICIENT_EVIDENCE)

    def test_conflicting_evidence_yields_mixed(self):
        items = (self.evidence("e1", "supports", "A", "L1"),
                 self.evidence("e2", "contradicts", "B", "L2"))
        self.assertEqual(assess_claim(self.claim, items, self.prior).verdict, Verdict.MIXED)

    def test_contradiction_only_is_not_automatically_contradicted(self):
        result = assess_claim(self.claim, (self.evidence("e1", "contradicts"),), self.prior)
        self.assertEqual(result.verdict, Verdict.INSUFFICIENT_EVIDENCE)

    def test_independent_direct_contradiction_can_contradict(self):
        items = (self.evidence("e1", "contradicts", "A", "L1"),
                 self.evidence("e2", "contradicts", "B", "L2"))
        self.assertEqual(assess_claim(self.claim, items, self.prior).verdict, Verdict.CONTRADICTED)

    def test_high_impact_requires_human_review(self):
        result = assess_claim(self.claim, (), self.prior, high_impact=True)
        self.assertTrue(result.human_review_required)
        self.assertEqual(result.verdict, Verdict.INSUFFICIENT_EVIDENCE)

    def test_numeric_update_requires_quantified_prior(self):
        unquantified = initial_prior(self.claim)
        result = assess_claim(self.claim, (), unquantified, likelihood_ratios=(2.0,))
        self.assertIsNone(result.posterior_probability)

    def test_numeric_update_uses_supplied_lr_only(self):
        result = assess_claim(self.claim, (), self.prior, likelihood_ratios=(2.0,))
        self.assertAlmostEqual(result.posterior_probability, 1/3)

    def test_duplicate_lineages_not_counted_twice(self):
        items = (self.evidence("e1", group="A", lineage="same"),
                 self.evidence("e2", group="B", lineage="same"))
        result = assess_claim(self.claim, items, self.prior)
        self.assertEqual(result.independent_lineage_count, 1)


if __name__ == "__main__":
    unittest.main()

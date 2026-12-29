import unittest

from public_notoriety import (
    Action, PortrayalRecord, State, assess_incentive_claim, assess_portrayal,
)


class PublicNotorietyTests(unittest.TestCase):
    def test_attention_alone_does_not_prove_incentive(self):
        result = assess_incentive_claim(PortrayalRecord())
        self.assertEqual(result.state, State.UNKNOWN)
        self.assertIn("causal incentive effect is not established", result.reasons[0])

    def test_glamorizing_framing_is_flagged(self):
        result = assess_portrayal(PortrayalRecord(status_conferring_framing_present=True))
        self.assertEqual(result.state, State.SUPPORTED)
        self.assertIn(Action.REMOVE_STATUS_CONFERRING_FRAMING, result.actions)

    def test_metrics_as_achievement_are_contextualized(self):
        result = assess_portrayal(PortrayalRecord(metrics_presented_as_achievement=True))
        self.assertIn(Action.CONTEXTUALIZE_METRICS, result.actions)

    def test_publisher_monetization_does_not_prove_subject_benefit(self):
        result = assess_incentive_claim(PortrayalRecord(
            monetization_or_engagement_reward_present=True,
            subject_benefit_evidence=None,
        ))
        self.assertEqual(result.state, State.UNKNOWN)
        self.assertIn("publisher monetization does not establish that the subject received a benefit",
                      result.non_entailments)

    def test_subject_benefit_and_response_still_need_causal_evidence(self):
        result = assess_incentive_claim(PortrayalRecord(
            subject_benefit_evidence=True,
            subject_sought_or_responded_to_benefit=True,
            incentive_causal_evidence=None,
        ))
        self.assertEqual(result.state, State.UNKNOWN)

    def test_causal_pathway_requires_subject_benefit_and_response(self):
        result = assess_incentive_claim(PortrayalRecord(
            subject_benefit_evidence=True,
            subject_sought_or_responded_to_benefit=True,
            incentive_causal_evidence=True,
        ))
        self.assertEqual(result.state, State.SUPPORTED)

    def test_conflicting_evidence_requires_review(self):
        result = assess_portrayal(PortrayalRecord(material_conflict=True))
        self.assertEqual(result.state, State.CONFLICTED)
        self.assertIn(Action.INDEPENDENT_REVIEW, result.actions)

    def test_unknown_safeguards_are_not_clean_bill(self):
        result = assess_portrayal(PortrayalRecord(
            public_interest_purpose_defined=True, factual_claims_verified=True,
            allegations_distinguished_from_findings=True,
            status_conferring_framing_present=False,
            metrics_presented_as_achievement=False,
            monetization_or_engagement_reward_present=False,
            amplification_mechanism_documented=False,
            victim_community_impact_assessed=True,
            necessity_and_proportionality_assessed=True,
        ))
        self.assertEqual(result.state, State.REFUTED)
        self.assertIn("does not prove absence of harmful effects", result.reasons[0])


if __name__ == "__main__":
    unittest.main()

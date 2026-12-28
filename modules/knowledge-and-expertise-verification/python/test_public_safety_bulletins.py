import unittest

from public_safety_bulletins import (
    Action, BulletinRecord, State, assess_bulletin,
)


class PublicSafetyBulletinTests(unittest.TestCase):
    def test_glamorizing_presentation_is_flagged(self):
        result = assess_bulletin(BulletinRecord(
            glamorizing_or_status_conferring_framing=True,
            issuer_identified=True, issuer_authority_verified=True,
            current_status_verified=True, corrections_and_withdrawals_checked=True,
            operational_purpose_defined=True, review_or_expiry_recorded=True,
            procedural_status_precise=True, identity_and_claims_verified=True,
            allegations_distinguished_from_findings=True,
            safe_reporting_channel_present=True,
            discourages_personal_confrontation=True, disclosure_proportionate=True,
        ))
        self.assertEqual(result.state, State.SUPPORTED)
        self.assertIn(Action.REMOVE_GLAMORIZING_FRAMING, result.actions)

    def test_publicity_does_not_prove_guilt_or_prestige(self):
        result = assess_bulletin(BulletinRecord())
        self.assertIn("a bulletin does not itself prove guilt or conviction",
                      result.prohibited_inferences)
        self.assertIn(
            "publicity or repeated circulation does not establish power, success, competence, legitimacy, or admiration",
            result.prohibited_inferences,
        )

    def test_stale_copy_must_be_labeled(self):
        result = assess_bulletin(BulletinRecord(
            historical_copy=True, issuer_identified=True,
            issuer_authority_verified=True, current_status_verified=True,
            corrections_and_withdrawals_checked=True,
        ))
        self.assertIn(Action.LABEL_HISTORICAL_OR_WITHDRAWN, result.actions)

    def test_missing_safe_reporting_guidance(self):
        result = assess_bulletin(BulletinRecord(
            issuer_identified=True, issuer_authority_verified=True,
            current_status_verified=True, corrections_and_withdrawals_checked=True,
            operational_purpose_defined=True, review_or_expiry_recorded=True,
            procedural_status_precise=True, identity_and_claims_verified=True,
            allegations_distinguished_from_findings=True,
            safe_reporting_channel_present=False,
            discourages_personal_confrontation=False, disclosure_proportionate=True,
            glamorizing_or_status_conferring_framing=False,
        ))
        self.assertIn(Action.ADD_SAFE_RESPONSE_GUIDANCE, result.actions)

    def test_material_conflict_requires_review(self):
        result = assess_bulletin(BulletinRecord(material_conflict=True))
        self.assertEqual(result.state, State.CONFLICTED)
        self.assertIn(Action.COMPETENT_REVIEW, result.actions)

    def test_unknown_is_not_a_clean_bill(self):
        result = assess_bulletin(BulletinRecord(
            operational_purpose_defined=True, issuer_identified=True,
            issuer_authority_verified=True, current_status_verified=True,
            review_or_expiry_recorded=True, procedural_status_precise=True,
            identity_and_claims_verified=True,
            allegations_distinguished_from_findings=True,
            corrections_and_withdrawals_checked=True,
            safe_reporting_channel_present=True,
            discourages_personal_confrontation=True,
            disclosure_proportionate=True,
            glamorizing_or_status_conferring_framing=False,
        ))
        self.assertEqual(result.state, State.REFUTED)
        self.assertIn("not a certification of legal validity or factual truth", result.reasons[0])


if __name__ == "__main__":
    unittest.main()

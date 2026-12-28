import unittest

from communication_trust import (
    Communication, Disclosure, Evidence, Integrity, Origin, Purpose, Risk,
    Transmission, Verification, Verdict, assess_communication,
    assess_transmission_lineage,
)


class CommunicationTrustTests(unittest.TestCase):
    def test_unknown_sender_does_not_make_claim_false(self):
        message = Communication("m1", ("claim-a",), disclosure=Disclosure.UNKNOWN)
        result = assess_communication(message)
        self.assertEqual(result.verdict, Verdict.ALLOW_LIMITED)
        self.assertIn("claim-a", result.unsupported_claims)
        self.assertFalse(result.content_truth_determined)

    def test_anonymous_independently_corroborated_claim_can_be_used_limitedly(self):
        message = Communication("m2", ("claim-a",), disclosure=Disclosure.ANONYMOUS)
        evidence = [
            Evidence("e1", "claim-a", "sensor-1", "sensor-network-a", True),
            Evidence("e2", "claim-a", "witness-2", "independent-witness", True),
        ]
        result = assess_communication(message, evidence)
        self.assertIn("claim-a", result.independently_supported_claims)
        self.assertEqual(result.verdict, Verdict.ALLOW_LIMITED)

    def test_repeated_copy_of_same_source_is_not_independent_corroboration(self):
        message = Communication("m3", ("claim-a",))
        evidence = [
            Evidence("e1", "claim-a", "post-a", "original-source", True),
            Evidence("e2", "claim-a", "repost-b", "original-source", True),
        ]
        result = assess_communication(message, evidence)
        self.assertIn("claim-a", result.unsupported_claims)

    def test_known_authenticated_sender_does_not_make_claim_true(self):
        message = Communication(
            "m4", ("claim-a",), disclosure=Disclosure.KNOWN,
            identity_verification=Verification.VERIFIED,
            message_authentication=Verification.VERIFIED,
            origin=Origin.VERIFIED, integrity=Integrity.VERIFIED,
        )
        result = assess_communication(message)
        self.assertIn("claim-a", result.unsupported_claims)
        self.assertIn("CLAIMS_LACK_INDEPENDENT_CORROBORATION", result.reason_codes)

    def test_authentication_does_not_imply_authority(self):
        message = Communication(
            "m5", ("instruction",), identity_verification=Verification.VERIFIED,
            message_authentication=Verification.VERIFIED, origin=Origin.VERIFIED,
            purpose=Purpose.AUTHORIZATION, authority_verified_for_scope=False,
        )
        result = assess_communication(message)
        self.assertEqual(result.verdict, Verdict.HOLD_VERIFY)
        self.assertIn("AUTHORITY_NOT_VERIFIED_FOR_SCOPE", result.reason_codes)

    def test_unknown_sender_high_impact_instruction_is_held_not_called_false(self):
        message = Communication(
            "m6", ("instruction",), risk=Risk.HIGH,
            purpose=Purpose.OPERATIONAL_INSTRUCTION,
        )
        result = assess_communication(message)
        self.assertEqual(result.verdict, Verdict.HOLD_VERIFY)
        self.assertFalse(result.content_truth_determined)

    def test_anonymous_warning_allows_reversible_precautions(self):
        message = Communication(
            "m7", ("warning",), disclosure=Disclosure.ANONYMOUS,
            purpose=Purpose.PROTECTIVE_ACTION, risk=Risk.HIGH,
            reversible_protective_step_available=True,
        )
        result = assess_communication(message)
        self.assertEqual(result.verdict, Verdict.ALLOW_LIMITED)

    def test_compromised_origin_blocks_action_without_labeling_all_claims_false(self):
        message = Communication("m8", ("claim-a",), origin=Origin.COMPROMISED)
        result = assess_communication(message)
        self.assertEqual(result.verdict, Verdict.REJECT_ACTION)
        self.assertFalse(result.content_truth_determined)

    def test_secret_request_is_held_even_if_sender_claims_known_identity(self):
        message = Communication(
            "m9", ("request",), disclosure=Disclosure.KNOWN,
            purpose=Purpose.CREDENTIALS, asks_for_secrets=True,
        )
        result = assess_communication(message)
        self.assertEqual(result.verdict, Verdict.HOLD_VERIFY)

    def test_forwarder_is_not_automatically_original_author(self):
        steps = [Transmission(
            "t1", "original", "forwarded", "intermediary", "forward",
            "sha256:abc", True, False,
        )]
        ok, reasons = assess_transmission_lineage(None, steps)
        self.assertTrue(ok)
        self.assertEqual(reasons, ())

    def test_unknown_author_must_not_be_filled_in_by_forwarder(self):
        steps = [Transmission(
            "t1", "original", "forwarded", "intermediary", "forward",
            "sha256:abc", True, True,
        )]
        ok, reasons = assess_transmission_lineage(None, steps)
        self.assertFalse(ok)
        self.assertIn("UNKNOWN_AUTHOR_MISATTRIBUTED", reasons)

    def test_transformation_without_fidelity_is_flagged(self):
        steps = [Transmission(
            "t1", "original", "summary", "summarizer", "summarize",
            "sha256:def", False, True,
        )]
        ok, reasons = assess_transmission_lineage("author-1", steps)
        self.assertFalse(ok)
        self.assertIn("TRANSFORMATION_FIDELITY_UNVERIFIED", reasons)

    def test_lineage_discontinuity_is_detected(self):
        steps = [
            Transmission("t1", "original", "copy-1", "a", "forward", "h1", True, True),
            Transmission("t2", "unrelated", "copy-2", "b", "quote", "h2", True, True),
        ]
        ok, reasons = assess_transmission_lineage("author-1", steps)
        self.assertFalse(ok)
        self.assertIn("LINEAGE_DISCONTINUITY", reasons)

    def test_same_source_cannot_be_counted_twice_under_different_group_labels(self):
        message = Communication("m11", ("claim-a",))
        evidence = [
            Evidence("e1", "claim-a", "same-source", "group-a", True),
            Evidence("e2", "claim-a", "same-source", "group-b", True),
        ]
        result = assess_communication(message, evidence)
        self.assertIn("claim-a", result.unsupported_claims)

    def test_conflicting_verified_evidence_escalates_instead_of_being_averaged(self):
        message = Communication("m12", ("claim-a",), risk=Risk.HIGH)
        evidence = [
            Evidence("e1", "claim-a", "source-a", "group-a", True, True),
            Evidence("e2", "claim-a", "source-b", "group-b", True, True),
            Evidence("e3", "claim-a", "source-c", "group-c", True, False),
        ]
        result = assess_communication(message, evidence)
        self.assertEqual(result.verdict, Verdict.ESCALATE)
        self.assertIn("claim-a", result.conflicting_claims)
        self.assertIn("CLAIMS_HAVE_CONTRADICTORY_EVIDENCE", result.reason_codes)

    def test_verification_discouragement_on_consequential_action_escalates(self):
        message = Communication(
            "m10", ("instruction",), purpose=Purpose.OPERATIONAL_INSTRUCTION,
            authority_verified_for_scope=True, discourages_verification=True,
        )
        result = assess_communication(message)
        self.assertEqual(result.verdict, Verdict.ESCALATE)


if __name__ == "__main__":
    unittest.main()

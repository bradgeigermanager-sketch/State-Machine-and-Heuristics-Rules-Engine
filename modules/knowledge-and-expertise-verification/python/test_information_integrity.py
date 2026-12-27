import unittest

from information_integrity import (
    Action, InformationRecord, State, assess_information_integrity,
    assess_knowledge_and_responsibility,
)


class InformationIntegrityTests(unittest.TestCase):
    def complete(self, **changes):
        values = dict(
            artifact_identified=True, source_and_version_identified=True,
            original_preserved_or_authorized_copy_located=True, provenance_verified=True,
            integrity_checked=True, substantive_accuracy_checked=True,
            currency_and_effective_date_checked=True, transformations_and_omissions_recorded=True,
            modifications_disclosed=True, derivative_linked_to_source=True,
            limitations_and_conflicts_disclosed=True, representation_matches_actual_status=True,
            downstream_copies_and_recipients_traced=True, downstream_reliance_assessed=True,
            material_inaccuracy_detected=False, inaccuracy_evidence_reliable=None,
            inaccurate_status_known_to_actor=None, actor_had_reasonable_notice=None,
            actor_control_or_responsibility_supported=None, correction_needed=False,
            correction_propagated=True)
        values.update(changes)
        return InformationRecord(**values)

    def test_undisclosed_modification_is_integrity_defect_not_proof_of_deception(self):
        a = assess_information_integrity(self.complete(modifications_disclosed=False))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.LABEL_AND_DISCLOSE))
        self.assertIn("does not by itself prove deception", " ".join(a.prohibited_inferences))

    def test_representation_must_match_artifact_status(self):
        a = assess_information_integrity(self.complete(representation_matches_actual_status=False))
        self.assertEqual(a.action, Action.LABEL_AND_DISCLOSE)

    def test_missing_original_copy_is_a_preservation_defect(self):
        a = assess_information_integrity(self.complete(
            original_preserved_or_authorized_copy_located=False))
        self.assertEqual(a.state, State.SUPPORTED)

    def test_missing_source_identity_is_not_silently_accepted(self):
        a = assess_information_integrity(self.complete(source_and_version_identified=False))
        self.assertEqual(a.state, State.SUPPORTED)

    def test_knowledge_assessment_does_not_run_without_established_inaccuracy(self):
        a = assess_knowledge_and_responsibility(self.complete(
            material_inaccuracy_detected=None, inaccuracy_evidence_reliable=True,
            inaccurate_status_known_to_actor=True, actor_control_or_responsibility_supported=True))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_derivative_requires_source_link(self):
        a = assess_information_integrity(self.complete(derivative_linked_to_source=False))
        self.assertEqual(a.state, State.SUPPORTED)

    def test_high_impact_unverified_accuracy_requires_qualification(self):
        a = assess_information_integrity(self.complete(
            substantive_accuracy_checked=False, high_impact_use=True))
        self.assertEqual(a.action, Action.QUALIFY_OR_WITHDRAW)

    def test_stale_information_must_be_checked(self):
        a = assess_information_integrity(self.complete(currency_and_effective_date_checked=False))
        self.assertEqual(a.state, State.SUPPORTED)

    def test_material_inaccuracy_reliably_established_requires_correction(self):
        a = assess_information_integrity(self.complete(
            material_inaccuracy_detected=True, inaccuracy_evidence_reliable=True,
            correction_needed=True, correction_propagated=False))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.CORRECT_AND_PROPAGATE))

    def test_unreliable_inaccuracy_allegation_remains_unknown(self):
        a = assess_information_integrity(self.complete(
            material_inaccuracy_detected=True, inaccuracy_evidence_reliable=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_correction_does_not_prove_prior_culpability(self):
        a = assess_information_integrity(self.complete(
            material_inaccuracy_detected=True, inaccuracy_evidence_reliable=True,
            correction_needed=True, correction_propagated=True))
        self.assertIn("correction does not by itself prove prior culpability",
                      " ".join(a.prohibited_inferences))

    def test_missing_disclosure_is_not_assumed_to_mean_no_change(self):
        a = assess_information_integrity(self.complete(modifications_disclosed=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_common_source_copies_are_not_independent_by_default(self):
        a = assess_information_integrity(self.complete(
            downstream_copies_and_recipients_traced=False))
        self.assertEqual(a.action, Action.TRACE_DOWNSTREAM_RELIANCE)

    def test_conflicting_versions_require_independent_review(self):
        a = assess_information_integrity(self.complete(material_conflict=True))
        self.assertEqual((a.state, a.action), (State.CONFLICTED, Action.INDEPENDENT_REVIEW))

    def test_knowledge_requires_reliable_inaccuracy_and_knowledge_evidence(self):
        a = assess_knowledge_and_responsibility(self.complete(
            material_inaccuracy_detected=True, inaccuracy_evidence_reliable=True,
            inaccurate_status_known_to_actor=True, actor_control_or_responsibility_supported=True))
        self.assertEqual(a.state, State.SUPPORTED)

    def test_reasonable_notice_is_not_automatically_actual_knowledge(self):
        a = assess_knowledge_and_responsibility(self.complete(
            material_inaccuracy_detected=True, inaccuracy_evidence_reliable=True,
            inaccurate_status_known_to_actor=False, actor_had_reasonable_notice=True))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_no_knowledge_evidence_is_bounded_not_universal_exoneration(self):
        a = assess_knowledge_and_responsibility(self.complete(
            material_inaccuracy_detected=True, inaccuracy_evidence_reliable=True,
            inaccurate_status_known_to_actor=False, actor_had_reasonable_notice=False))
        self.assertEqual(a.state, State.REFUTED)
        self.assertIn("not a universal exoneration", a.reasons[0])

    def test_knowledge_without_control_does_not_assign_responsibility(self):
        a = assess_knowledge_and_responsibility(self.complete(
            material_inaccuracy_detected=True, inaccuracy_evidence_reliable=True,
            inaccurate_status_known_to_actor=True, actor_control_or_responsibility_supported=False))
        self.assertEqual(a.state, State.UNKNOWN)


if __name__ == "__main__":
    unittest.main()

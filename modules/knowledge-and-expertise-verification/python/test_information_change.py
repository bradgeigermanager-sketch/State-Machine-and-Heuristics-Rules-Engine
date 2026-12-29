import unittest

from information_change import (
    Action, ChangeRecord, Equivalence, State,
    assess_change_and_substitution, assess_known_inaccuracy_retention,
)


class InformationChangeTests(unittest.TestCase):
    def complete(self, **changes):
        values = dict(
            operation_identified=True, operation_type="SUBSTITUTION",
            original_and_replacement_identified=True, purpose_and_authority_recorded=True,
            source_and_version_lineage_preserved=True, scope_and_effective_period_compared=True,
            equivalence=Equivalence.EQUIVALENT_FOR_DECLARED_PURPOSE,
            mapping_and_conversion_documented=True,
            uncertainty_and_information_loss_disclosed=True,
            missingness_state_preserved=True, recipient_disclosure_adequate=True,
            material_conflict=False, high_impact_use=False,
        )
        values.update(changes)
        return ChangeRecord(**values)

    def known_error(self, **changes):
        values = dict(
            known_inaccuracy=True, evidence_of_inaccuracy_reliable=True,
            actor_knowledge_supported=True, actor_control_or_ability_to_correct=True,
            applicable_correction_duty=True, reasonable_opportunity_to_correct=True,
            reason_for_retention_documented=True, continued_unqualified_use=False,
            downstream_use_traced=True, correction_or_restriction_propagated=True,
            audit_retention_needed=False,
        )
        values.update(changes)
        return ChangeRecord(**values)

    def test_validated_equivalent_substitution_has_no_specified_defect(self):
        a = assess_change_and_substitution(self.complete())
        self.assertEqual(a.state, State.REFUTED)

    def test_proxy_is_not_treated_as_equivalent(self):
        a = assess_change_and_substitution(self.complete(equivalence=Equivalence.PROXY_NOT_EQUIVALENT))
        self.assertEqual(a.action, Action.QUALIFY_SUBSTITUTION)

    def test_unassessed_equivalence_remains_unknown(self):
        a = assess_change_and_substitution(self.complete(equivalence=Equivalence.UNASSESSED))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_missing_mapping_requires_documentation(self):
        a = assess_change_and_substitution(self.complete(mapping_and_conversion_documented=False))
        self.assertEqual(a.state, State.SUPPORTED)

    def test_inadequate_disclosure_is_a_defect(self):
        a = assess_change_and_substitution(self.complete(recipient_disclosure_adequate=False))
        self.assertEqual(a.state, State.SUPPORTED)

    def test_missingness_must_not_be_silently_imputed_as_observed(self):
        a = assess_change_and_substitution(self.complete(missingness_state_preserved=False))
        self.assertEqual(a.state, State.SUPPORTED)

    def test_conflicting_equivalence_assessment(self):
        a = assess_change_and_substitution(self.complete(equivalence=Equivalence.CONFLICTED))
        self.assertEqual(a.state, State.CONFLICTED)

    def test_no_operation_history_is_unknown(self):
        a = assess_change_and_substitution(self.complete(operation_identified=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_known_error_without_reliable_underlying_evidence_is_unknown(self):
        a = assess_known_inaccuracy_retention(self.known_error(evidence_of_inaccuracy_reliable=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_knowledge_without_control_does_not_assign_failure_to_correct(self):
        a = assess_known_inaccuracy_retention(self.known_error(actor_control_or_ability_to_correct=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_knowledge_without_opportunity_does_not_assign_failure_to_correct(self):
        a = assess_known_inaccuracy_retention(self.known_error(reasonable_opportunity_to_correct=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_known_unqualified_use_triggers_correction(self):
        a = assess_known_inaccuracy_retention(self.known_error(continued_unqualified_use=True))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.CORRECT_OR_DISCLOSE))

    def test_audit_retention_is_distinct_from_unqualified_use(self):
        a = assess_known_inaccuracy_retention(self.known_error(
            audit_retention_needed=True, continued_unqualified_use=True))
        self.assertEqual(a.action, Action.LABEL_AND_RESTRICT)

    def test_audit_retention_requires_documented_reason(self):
        a = assess_known_inaccuracy_retention(self.known_error(
            audit_retention_needed=True, reason_for_retention_documented=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_correction_must_propagate_to_downstream_uses(self):
        a = assess_known_inaccuracy_retention(self.known_error(
            correction_or_restriction_propagated=False))
        self.assertEqual(a.action, Action.TRACE_DOWNSTREAM_USE)

    def test_knowledge_and_inaccuracy_are_separate_from_intent(self):
        a = assess_known_inaccuracy_retention(self.known_error(continued_unqualified_use=True))
        self.assertIn("failure to correct does not by itself prove deceptive intent",
                      " ".join(a.prohibited_inferences))


if __name__ == "__main__":
    unittest.main()

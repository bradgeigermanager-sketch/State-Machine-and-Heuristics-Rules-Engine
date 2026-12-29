import unittest

from analysis_integrity import (
    Action, AnalysisRecord, State, assess_analysis_integrity,
)


class AnalysisIntegrityTests(unittest.TestCase):
    def complete(self, **changes):
        values = dict(
            analysis_identified=True, purpose_and_decision_scope_defined=True,
            method_and_version_recorded=True, baseline_and_assumptions_recorded=True,
            inputs_and_sources_verified=True, units_denominators_and_time_windows_checked=True,
            relevant_changes_identified=True, changes_to_people_resources_or_context_assessed=True,
            actor_induced_changes_separated_from_external_changes=True,
            material_changes_incorporated_or_shown_irrelevant=True,
            causal_relationships_reassessed=True, confounding_and_spillovers_assessed=True,
            missingness_and_measurement_limits_assessed=True, uncertainty_and_sensitivity_assessed=True,
            affected_groups_and_distribution_assessed=True, independent_validation_completed=True,
            material_error_detected=False, error_evidence_reliable=None,
            error_caused_or_contributed_to_by_change=False, downstream_reliance_traced=True,
            correction_and_notification_assessed=True)
        values.update(changes)
        return AnalysisRecord(**values)

    def test_unaccounted_material_change_requires_recomputation(self):
        a = assess_analysis_integrity(self.complete(material_changes_incorporated_or_shown_irrelevant=False))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.RECOMPUTE))

    def test_unassessed_people_and_context_changes_are_a_defect(self):
        a = assess_analysis_integrity(self.complete(
            changes_to_people_resources_or_context_assessed=False))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.REASSESS_CAUSAL_MODEL))

    def test_actor_induced_changes_must_be_separated(self):
        a = assess_analysis_integrity(self.complete(
            actor_induced_changes_separated_from_external_changes=False))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.REASSESS_CAUSAL_MODEL))

    def test_unidentified_changes_remain_unknown_not_absent(self):
        a = assess_analysis_integrity(self.complete(relevant_changes_identified=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_missing_baseline_requires_qualification(self):
        a = assess_analysis_integrity(self.complete(baseline_and_assumptions_recorded=False))
        self.assertEqual(a.action, Action.QUALIFY_OR_SUSPEND)

    def test_unverified_inputs_require_correction(self):
        a = assess_analysis_integrity(self.complete(inputs_and_sources_verified=False))
        self.assertEqual(a.action, Action.CORRECT_INPUTS)

    def test_noncomparable_denominators_require_recalculation(self):
        a = assess_analysis_integrity(self.complete(units_denominators_and_time_windows_checked=False))
        self.assertEqual(a.action, Action.RECOMPUTE)

    def test_unreviewed_spillovers_require_causal_reassessment(self):
        a = assess_analysis_integrity(self.complete(confounding_and_spillovers_assessed=False))
        self.assertEqual(a.action, Action.REASSESS_CAUSAL_MODEL)

    def test_missingness_not_accounted_for_requires_input_correction(self):
        a = assess_analysis_integrity(self.complete(missingness_and_measurement_limits_assessed=False))
        self.assertEqual(a.action, Action.CORRECT_INPUTS)

    def test_uncertainty_not_assessed_requires_qualification(self):
        a = assess_analysis_integrity(self.complete(uncertainty_and_sensitivity_assessed=False))
        self.assertEqual(a.action, Action.QUALIFY_OR_SUSPEND)

    def test_reliable_change_related_error_is_supported(self):
        a = assess_analysis_integrity(self.complete(
            error_caused_or_contributed_to_by_change=True, error_evidence_reliable=True))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.RECOMPUTE))

    def test_unreliable_error_allegation_remains_unknown(self):
        a = assess_analysis_integrity(self.complete(
            error_caused_or_contributed_to_by_change=True, error_evidence_reliable=False))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_high_stakes_incomplete_analysis_is_qualified_or_suspended(self):
        a = assess_analysis_integrity(AnalysisRecord(high_stakes=True))
        self.assertEqual(a.action, Action.QUALIFY_OR_SUSPEND)

    def test_conflicting_inputs_require_independent_review(self):
        a = assess_analysis_integrity(self.complete(material_conflict=True))
        self.assertEqual((a.state, a.action), (State.CONFLICTED, Action.INDEPENDENT_REVIEW))

    def test_missing_independent_validation_does_not_prove_error(self):
        a = assess_analysis_integrity(self.complete(independent_validation_completed=None))
        self.assertEqual(a.state, State.UNKNOWN)

    def test_downstream_reliance_must_be_traced(self):
        a = assess_analysis_integrity(self.complete(downstream_reliance_traced=False))
        self.assertEqual(a.action, Action.TRACE_DOWNSTREAM_RELIANCE)

    def test_no_specified_defect_is_bounded(self):
        a = assess_analysis_integrity(self.complete())
        self.assertEqual((a.state, a.action), (State.REFUTED, Action.NO_SPECIFIED_DEFECT_FOUND))
        self.assertIn("within the assessed scope", a.reasons[0])

    def test_material_error_does_not_automatically_attribute_cause_to_change(self):
        a = assess_analysis_integrity(self.complete(
            material_error_detected=True, error_evidence_reliable=True,
            error_caused_or_contributed_to_by_change=None))
        self.assertEqual((a.state, a.action), (State.SUPPORTED, Action.RECOMPUTE))
        self.assertIn("material analytical error", a.reasons[0])
        self.assertNotIn("change contributed", a.reasons[0])


if __name__ == "__main__":
    unittest.main()

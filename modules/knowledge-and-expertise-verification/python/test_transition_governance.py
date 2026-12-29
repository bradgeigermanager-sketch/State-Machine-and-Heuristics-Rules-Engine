import unittest
from datetime import datetime, timezone, timedelta

from transition_governance import (
    AdjustmentKind, ExpectationBasisState, ExpectationDeclaration,
    PeriodAdjustment, ResolutionState, RuleCandidate,
    evaluate_adjustments, evaluate_expectation_basis, resolve_overlapping_rules,
)

NOW = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)


class ExpectationBasisTests(unittest.TestCase):
    def test_explicit_well_defined_expectation_is_assessable_not_a_finding(self):
        d = ExpectationDeclaration("x", explicit=True, role_or_policy_basis="policy 4",
            communicated=True, scope_defined=True, reasonable_opportunity=True)
        r = evaluate_expectation_basis(d)
        self.assertEqual(r.state, ExpectationBasisState.EXPLICIT)
        self.assertTrue(r.binding_for_assessment)
        self.assertFalse(r.may_support_adverse_finding)

    def test_implied_expectation_requires_multiple_signals_and_never_adverse(self):
        d = ExpectationDeclaration("x", role_or_policy_basis="role standard",
            communicated=True, reasonable_access=True, consistent_practice=True,
            reasonable_opportunity=True, scope_defined=True)
        r = evaluate_expectation_basis(d)
        self.assertEqual(r.state, ExpectationBasisState.IMPLIED_SUPPORTED)
        self.assertTrue(r.binding_for_assessment)
        self.assertFalse(r.may_support_adverse_finding)

    def test_partial_context_requires_review(self):
        r = evaluate_expectation_basis(ExpectationDeclaration("x", communicated=True))
        self.assertEqual(r.state, ExpectationBasisState.REVIEW_REQUIRED)
        self.assertFalse(r.binding_for_assessment)

    def test_no_context_is_unsupported(self):
        self.assertEqual(evaluate_expectation_basis(ExpectationDeclaration("x")).state,
                         ExpectationBasisState.UNSUPPORTED)

    def test_conflict_takes_precedence(self):
        r = evaluate_expectation_basis(ExpectationDeclaration("x", explicit=True,
            conflicting_evidence=True))
        self.assertEqual(r.state, ExpectationBasisState.CONFLICTED)


class AdjustmentTests(unittest.TestCase):
    def event(self, kind, **kwargs):
        defaults = dict(kind=kind, occurred_at=NOW, basis="approved transition plan",
            reason="documented access interruption", affected_expectations=("x",),
            approved_by="authorized manager", communicated=True)
        defaults.update(kwargs)
        return PeriodAdjustment(**defaults)

    def test_unapproved_interruption_does_not_pause_or_reset(self):
        e = self.event(AdjustmentKind.INTERRUPTION, approved_by=None, pause_clock=True)
        r = evaluate_adjustments(NOW + timedelta(days=5), [e], "x")
        self.assertFalse(r.changes_period_clock)
        self.assertEqual(r.effective_end, NOW + timedelta(days=5))

    def test_approved_interruption_does_not_invent_duration(self):
        e = self.event(AdjustmentKind.INTERRUPTION, pause_clock=True)
        r = evaluate_adjustments(NOW + timedelta(days=5), [e], "x")
        self.assertTrue(r.accepted)
        self.assertFalse(r.changes_period_clock)
        self.assertTrue(r.requires_quantification)
        self.assertEqual(r.effective_end, NOW + timedelta(days=5))
        self.assertIn("adjusted end remains unknown", r.reasons[0])

    def test_absence_does_not_automatically_extend(self):
        e = self.event(AdjustmentKind.INTERRUPTION, pause_clock=False)
        r = evaluate_adjustments(NOW + timedelta(days=5), [e], "x")
        self.assertFalse(r.changes_period_clock)
        self.assertFalse(r.requires_quantification)
        self.assertEqual(r.effective_end, NOW + timedelta(days=5))

    def test_extension_requires_explicit_later_end(self):
        e = self.event(AdjustmentKind.EXTENSION, revised_ends_at=NOW + timedelta(days=10))
        r = evaluate_adjustments(NOW + timedelta(days=5), [e], "x")
        self.assertEqual(r.effective_end, NOW + timedelta(days=10))
        self.assertTrue(r.changes_period_clock)

    def test_extension_without_approval_is_ineffective(self):
        e = self.event(AdjustmentKind.EXTENSION, revised_ends_at=NOW + timedelta(days=10),
                       approved_by=None)
        r = evaluate_adjustments(NOW + timedelta(days=5), [e], "x")
        self.assertEqual(r.effective_end, NOW + timedelta(days=5))

    def test_extension_after_period_end_requires_reopening(self):
        e = self.event(AdjustmentKind.EXTENSION, occurred_at=NOW + timedelta(days=6),
                       revised_ends_at=NOW + timedelta(days=12))
        r = evaluate_adjustments(NOW + timedelta(days=5), [e], "x")
        self.assertEqual(r.effective_end, NOW + timedelta(days=5))
        self.assertIn("cannot revive an elapsed period", r.reasons[0])

    def test_early_closure_can_close_open_ended_period(self):
        e = self.event(AdjustmentKind.EARLY_CLOSURE)
        r = evaluate_adjustments(None, [e], "x")
        self.assertTrue(r.accepted)
        self.assertTrue(r.changes_period_clock)
        self.assertEqual(r.effective_end, NOW)

    def test_adjustment_is_expectation_scoped(self):
        e = self.event(AdjustmentKind.EXTENSION, revised_ends_at=NOW + timedelta(days=10))
        r = evaluate_adjustments(NOW + timedelta(days=5), [e], "other")
        self.assertEqual(r.effective_end, NOW + timedelta(days=5))


class OverlapTests(unittest.TestCase):
    def c(self, period, phase, precedence=0, specificity=0):
        return RuleCandidate(period, "x", phase, "approved policy", True, True,
                             precedence, specificity)

    def test_specificity_resolves_only_when_declared(self):
        r = resolve_overlapping_rules([
            self.c("general", "ACTIVE", 1, 1),
            self.c("task-specific", "STAGED", 1, 2)], "x")
        self.assertEqual(r.state, ResolutionState.SELECTED)
        self.assertEqual(r.selected.phase, "STAGED")

    def test_equal_rank_conflicting_phases_surface_conflict(self):
        r = resolve_overlapping_rules([
            self.c("a", "ACTIVE", 2, 2), self.c("b", "PAUSED", 2, 2)], "x")
        self.assertEqual(r.state, ResolutionState.CONFLICTED)
        self.assertIsNone(r.selected)

    def test_recency_or_input_order_does_not_override_precedence(self):
        r = resolve_overlapping_rules([
            self.c("later-but-general", "ACTIVE", 1, 1),
            self.c("earlier-specific", "RESTRICTED", 1, 3)], "x")
        self.assertEqual(r.selected.phase, "RESTRICTED")

    def test_missing_authority_is_unknown(self):
        c = RuleCandidate("p", "x", "ACTIVE", "policy", False, True)
        self.assertEqual(resolve_overlapping_rules([c], "x").state,
                         ResolutionState.UNKNOWN)


if __name__ == "__main__":
    unittest.main()

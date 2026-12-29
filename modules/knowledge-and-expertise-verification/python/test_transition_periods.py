import unittest
from datetime import datetime, timezone, timedelta

from transition_periods import (
    ExpectationPhase, PeriodKind, PeriodState, PhaseRule,
    TransitionPeriod, evaluate_transition,
)

NOW = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)


def period(**kwargs):
    defaults = dict(
        kind=PeriodKind.ONBOARDING,
        basis="documented onboarding policy v2",
        purpose="role induction",
        starts_at=NOW - timedelta(days=2),
        planned_ends_at=NOW + timedelta(days=5),
        affected_expectations=("independent_output", "safety"),
        communicated=True,
        authoritative=True,
    )
    defaults.update(kwargs)
    return TransitionPeriod(**defaults)


def rule(expectation_id="independent_output", phase=ExpectationPhase.STAGED, **kwargs):
    defaults = dict(
        expectation_id=expectation_id,
        phase=phase,
        basis="approved role transition plan",
        communicated=True,
        milestone="complete supervised task set",
    )
    defaults.update(kwargs)
    return PhaseRule(**defaults)


class TransitionPeriodTests(unittest.TestCase):
    def test_no_record_does_not_infer_onboarding(self):
        result = evaluate_transition(None, None, "independent_output", NOW)
        self.assertEqual(result.period_state, PeriodState.NOT_ESTABLISHED)
        self.assertEqual(result.phase, ExpectationPhase.UNKNOWN)

    def test_future_period_is_scheduled_and_deferred(self):
        p = period(starts_at=NOW + timedelta(days=1))
        r = rule(phase=ExpectationPhase.DEFERRED)
        result = evaluate_transition(p, r, "independent_output", NOW)
        self.assertEqual(result.period_state, PeriodState.SCHEDULED)
        self.assertEqual(result.phase, ExpectationPhase.DEFERRED)

    def test_active_staged_expectation(self):
        result = evaluate_transition(period(), rule(), "independent_output", NOW)
        self.assertEqual(result.period_state, PeriodState.ACTIVE)
        self.assertEqual(result.phase, ExpectationPhase.STAGED)

    def test_safety_baseline_applies_immediately_without_period(self):
        r = rule("safety", ExpectationPhase.IMMEDIATE, minimum_safe_baseline=True)
        result = evaluate_transition(None, r, "safety", NOW)
        self.assertEqual(result.period_state, PeriodState.NOT_ESTABLISHED)
        self.assertEqual(result.phase, ExpectationPhase.IMMEDIATE)

    def test_uncommunicated_rule_is_unknown(self):
        r = rule(communicated=False)
        result = evaluate_transition(period(), r, "independent_output", NOW)
        self.assertEqual(result.phase, ExpectationPhase.UNKNOWN)

    def test_staged_rule_requires_milestone(self):
        r = rule(milestone=None)
        result = evaluate_transition(period(), r, "independent_output", NOW)
        self.assertEqual(result.phase, ExpectationPhase.UNKNOWN)

    def test_reduced_rule_requires_threshold(self):
        r = rule(phase=ExpectationPhase.REDUCED, threshold=None)
        result = evaluate_transition(period(), r, "independent_output", NOW)
        self.assertEqual(result.phase, ExpectationPhase.UNKNOWN)

    def test_closed_period_does_not_infer_active_expectation(self):
        p = period(planned_ends_at=NOW - timedelta(minutes=1))
        result = evaluate_transition(p, rule(phase=ExpectationPhase.ACTIVE), "independent_output", NOW)
        self.assertEqual(result.period_state, PeriodState.CLOSED)
        self.assertEqual(result.phase, ExpectationPhase.UNKNOWN)

    def test_explicit_residual_obligation_survives_closure(self):
        p = period(planned_ends_at=NOW - timedelta(minutes=1))
        r = rule(phase=ExpectationPhase.RESIDUAL)
        result = evaluate_transition(p, r, "independent_output", NOW)
        self.assertEqual(result.period_state, PeriodState.CLOSED)
        self.assertEqual(result.phase, ExpectationPhase.RESIDUAL)

    def test_period_does_not_affect_unlisted_expectation(self):
        result = evaluate_transition(period(), rule(), "unlisted_task", NOW)
        self.assertEqual(result.period_state, PeriodState.NOT_ESTABLISHED)
        self.assertEqual(result.phase, ExpectationPhase.UNKNOWN)

    def test_conflicting_periods_are_not_silently_resolved(self):
        result = evaluate_transition(period(conflicted=True), rule(), "independent_output", NOW)
        self.assertEqual(result.period_state, PeriodState.CONFLICTED)
        self.assertEqual(result.phase, ExpectationPhase.UNKNOWN)

    def test_review_due_is_visible(self):
        p = period(review_at=NOW - timedelta(minutes=1))
        result = evaluate_transition(p, rule(), "independent_output", NOW)
        self.assertEqual(result.period_state, PeriodState.REVIEW_DUE)
        self.assertEqual(result.phase, ExpectationPhase.STAGED)

    def test_missing_end_and_closure_condition_does_not_create_infinite_duration(self):
        p = period(planned_ends_at=None, closure_condition=None)
        result = evaluate_transition(p, rule(), "independent_output", NOW)
        self.assertEqual(result.phase, ExpectationPhase.UNKNOWN)

    def test_timezone_required(self):
        with self.assertRaises(ValueError):
            evaluate_transition(None, None, "x", datetime(2026, 12, 27, 12, 0))

    def test_naive_period_timestamp_rejected(self):
        with self.assertRaises(ValueError):
            period(starts_at=datetime(2026, 12, 25, 12, 0))


if __name__ == "__main__":
    unittest.main()

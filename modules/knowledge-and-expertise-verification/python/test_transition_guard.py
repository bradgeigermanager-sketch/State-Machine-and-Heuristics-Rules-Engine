import unittest
from transition_guard import (
    AuthorizationContext, GuardObservation, GuardRequirement, GuardState,
    LifecycleEvent, LifecycleState, TransitionHistory, TransitionPolicy,
    TransitionRequest, TransitionState, append_lifecycle_event,
    evaluate_transition,
)
from decision_validity import DecisionEvaluation, DecisionState, TruthState


def make_decision(state=DecisionState.VALID_FOR_RELIANCE):
    return DecisionEvaluation(state, TruthState.SUPPORTED, TruthState.SUPPORTED,
                              (), (), (), ())


def setup(**changes):
    policy = TransitionPolicy(
        "publish", "DRAFT", "PUBLISHED",
        (GuardRequirement("content_review", "content reviewed"),
         GuardRequirement("security", "security review")),
        minimum_approvals=2, require_independent_approval=True,
        require_decision_record=True, reversible=True,
        compensation_transition_id="unpublish",
    )
    auth = AuthorizationContext(
        "actor-1", ("publish",), ("document-9",), "release approved document",
        "2026-01-01T00:00:00Z", "2027-01-01T00:00:00Z",
        evidence_state=TruthState.SUPPORTED,
    )
    request = TransitionRequest(
        "req-1", "doc-9", "publish", "document-9",
        "release approved document", "actor-1", "DRAFT", "PUBLISHED",
        4, 4, "2026-06-01T10:00:00Z", auth, 2, True, make_decision(),
        (GuardObservation("content_review", GuardState.PASS, "ev-1", "review-1"),
         GuardObservation("security", GuardState.PASS, "ev-2", "scan-1")),
        (GuardObservation("no_open_incidents", GuardState.PASS),),
    )
    p = policy
    r = request
    if "policy" in changes:
        p = changes.pop("policy")
    if "request" in changes:
        r = changes.pop("request")
    if changes:
        from dataclasses import replace
        r = replace(r, **changes)
    return p, r


class TransitionGuardTests(unittest.TestCase):
    def test_all_guards_pass(self):
        p, r = setup()
        result = evaluate_transition(p, r, "2026-06-01T10:01:00Z")
        self.assertEqual(result.state, TransitionState.ALLOW)
        self.assertFalse(result.state_change_performed)

    def test_revision_mismatch_is_stale(self):
        p, r = setup(actual_revision=5)
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.STALE)

    def test_wrong_actor_fails(self):
        p, r = setup(actor_id="actor-2")
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DENY)

    def test_action_scope_is_exact(self):
        p, r = setup(action="delete")
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DENY)

    def test_resource_scope_is_exact(self):
        p, r = setup(resource="document-10")
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DENY)

    def test_purpose_mismatch_fails(self):
        p, r = setup(purpose="different purpose")
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DENY)

    def test_expired_authorization_fails(self):
        p, r = setup()
        auth = AuthorizationContext("actor-1", ("publish",), ("document-9",),
            "release approved document", "2025-01-01T00:00:00Z",
            "2026-01-01T00:00:00Z", evidence_state=TruthState.SUPPORTED)
        from dataclasses import replace
        r = replace(r, authorization=auth)
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DENY)

    def test_revoked_authorization_fails(self):
        p, r = setup()
        from dataclasses import replace
        r = replace(r, authorization=replace(r.authorization, revoked_at="2026-05-01T00:00:00Z"))
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DENY)

    def test_unknown_authorization_defers(self):
        p, r = setup()
        from dataclasses import replace
        r = replace(r, authorization=replace(r.authorization, evidence_state=TruthState.UNKNOWN))
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DEFER)

    def test_insufficient_approvals_defers(self):
        p, r = setup(approval_count=1)
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DEFER)

    def test_independent_approval_required(self):
        p, r = setup(independent_approval=False)
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DEFER)

    def test_decision_unknown_defers(self):
        p, r = setup(decision=make_decision(DecisionState.REQUIRES_REVIEW))
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DEFER)

    def test_decision_invalid_denies(self):
        p, r = setup(decision=make_decision(DecisionState.INVALID))
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DENY)

    def test_decision_conflict_blocks(self):
        p, r = setup(decision=make_decision(DecisionState.CONFLICTED))
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.CONFLICT)

    def test_missing_guard_defers(self):
        p, r = setup(observations=())
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DEFER)

    def test_failed_guard_denies(self):
        p, r = setup()
        from dataclasses import replace
        obs = (GuardObservation("content_review", GuardState.FAIL),
               GuardObservation("security", GuardState.PASS))
        r = replace(r, observations=obs)
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DENY)

    def test_conflicted_guard_returns_conflict(self):
        p, r = setup()
        from dataclasses import replace
        obs = (GuardObservation("content_review", GuardState.CONFLICTED),
               GuardObservation("security", GuardState.PASS))
        r = replace(r, observations=obs)
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.CONFLICT)

    def test_invariant_violation_denies(self):
        p, r = setup()
        from dataclasses import replace
        r = replace(r, invariant_observations=(GuardObservation("no_open_incidents", GuardState.FAIL),))
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DENY)

    def test_warmup_or_cooling_off_defers(self):
        p, r = setup()
        from dataclasses import replace
        p = replace(p, not_before="2026-06-02T00:00:00Z")
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DEFER)

    def test_elapsed_deadline_denies(self):
        p, r = setup()
        from dataclasses import replace
        p = replace(p, deadline="2026-05-31T00:00:00Z")
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DENY)

    def test_naive_timestamp_defers(self):
        p, r = setup(requested_at="2026-06-01T10:00:00")
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DEFER)

    def test_reversible_transition_requires_compensation(self):
        p, r = setup()
        from dataclasses import replace
        p = replace(p, compensation_transition_id=None)
        result = evaluate_transition(p, r, "2026-06-01T10:01:00Z")
        self.assertEqual(result.state, TransitionState.DEFER)
        self.assertIn("registered compensation transition for reversible operation",
                      result.missing_guards)

    def test_irreversible_transition_requires_recovery_plan(self):
        p, r = setup()
        from dataclasses import replace
        p = replace(p, reversible=False, compensation_transition_id=None)
        result = evaluate_transition(p, r, "2026-06-01T10:01:00Z")
        self.assertEqual(result.state, TransitionState.DEFER)
        self.assertIn("recovery plan for irreversible operation", result.missing_guards)

    def test_authorization_checked_at_execution_not_request_time(self):
        p, r = setup()
        from dataclasses import replace
        auth = replace(r.authorization, expires_at="2026-06-01T10:00:30Z")
        r = replace(r, authorization=auth)
        result = evaluate_transition(p, r, "2026-06-01T10:01:00Z")
        self.assertEqual(result.state, TransitionState.DENY)

    def test_revocation_between_request_and_execution_blocks(self):
        p, r = setup()
        from dataclasses import replace
        auth = replace(r.authorization, revoked_at="2026-06-01T10:00:30Z")
        r = replace(r, authorization=auth)
        result = evaluate_transition(p, r, "2026-06-01T10:01:00Z")
        self.assertEqual(result.state, TransitionState.DENY)

    def test_duplicate_guard_observations_conflict(self):
        p, r = setup()
        from dataclasses import replace
        duplicate = r.observations + (r.observations[0],)
        r = replace(r, observations=duplicate)
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.CONFLICT)

    def test_future_request_timestamp_defers(self):
        p, r = setup(requested_at="2026-06-02T10:00:00Z")
        self.assertEqual(evaluate_transition(p, r, "2026-06-01T10:01:00Z").state,
                         TransitionState.DEFER)


class LifecycleLedgerTests(unittest.TestCase):
    def event(self, source, target, event_id):
        return LifecycleEvent(event_id, "req-1", source, target,
            "2026-06-01T10:00:00Z", "operator-1", "workflow-policy-1", "recorded test event")

    def test_valid_lifecycle_progression(self):
        history = TransitionHistory("req-1")
        for source, target, eid in [
            (LifecycleState.PROPOSED, LifecycleState.EVALUATED, "e1"),
            (LifecycleState.EVALUATED, LifecycleState.AUTHORIZED, "e2"),
            (LifecycleState.AUTHORIZED, LifecycleState.COMMITTED, "e3"),
            (LifecycleState.COMMITTED, LifecycleState.VERIFIED, "e4"),
        ]:
            history = append_lifecycle_event(history, self.event(source, target, eid))
        self.assertEqual(history.events[-1].to_lifecycle, LifecycleState.VERIFIED)
        self.assertEqual(len(history.events), 4)

    def test_cannot_commit_without_authorization(self):
        history = TransitionHistory("req-1")
        bad = self.event(LifecycleState.PROPOSED, LifecycleState.COMMITTED, "e1")
        with self.assertRaises(ValueError):
            append_lifecycle_event(history, bad)

    def test_lifecycle_history_is_append_only(self):
        original = TransitionHistory("req-1")
        updated = append_lifecycle_event(original, self.event(
            LifecycleState.PROPOSED, LifecycleState.EVALUATED, "e1"))
        self.assertEqual(original.events, ())
        self.assertEqual(len(updated.events), 1)

    def test_failed_transition_requires_compensation_or_recovery(self):
        history = TransitionHistory("req-1")
        history = append_lifecycle_event(history, self.event(
            LifecycleState.PROPOSED, LifecycleState.EVALUATED, "e1"))
        history = append_lifecycle_event(history, self.event(
            LifecycleState.EVALUATED, LifecycleState.AUTHORIZED, "e2"))
        history = append_lifecycle_event(history, self.event(
            LifecycleState.AUTHORIZED, LifecycleState.COMMITTED, "e3"))
        history = append_lifecycle_event(history, self.event(
            LifecycleState.COMMITTED, LifecycleState.FAILED, "e4"))
        history = append_lifecycle_event(history, self.event(
            LifecycleState.FAILED, LifecycleState.RECOVERY_REQUIRED, "e5"))
        self.assertEqual(history.events[-1].to_lifecycle, LifecycleState.RECOVERY_REQUIRED)

    def test_duplicate_event_id_rejected(self):
        history = TransitionHistory("req-1")
        event = self.event(LifecycleState.PROPOSED, LifecycleState.EVALUATED, "e1")
        history = append_lifecycle_event(history, event)
        with self.assertRaises(ValueError):
            append_lifecycle_event(history, event)


if __name__ == "__main__":
    unittest.main()

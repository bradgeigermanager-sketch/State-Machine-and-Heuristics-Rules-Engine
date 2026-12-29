import unittest

from transition_taxonomy import (
    Evaluation, Observation, TemporalKind, TemporalRule, TemporalStatus,
    TraceEvent, TransitionClass, TransitionContext, TransitionSpec,
    analyze_state_graph, check_temporal_rule, evaluate_transition,
    verify_postconditions,
)


class TransitionTaxonomyTests(unittest.TestCase):
    def spec(self, classification=TransitionClass.CONDITIONAL, **kwargs):
        return TransitionSpec("t1", "DRAFT", "ACTIVE", classification, **kwargs)

    def test_permitted_only_after_all_prerequisites_and_invariants_pass(self):
        spec = self.spec(prerequisites=("notice",), invariants=("safety",))
        result = evaluate_transition(spec, TransitionContext(
            {"notice": Observation.PASS}, {"safety": Observation.PASS}))
        self.assertEqual(result.result, Evaluation.ALLOW)

    def test_prohibited_transition_never_passes(self):
        result = evaluate_transition(self.spec(TransitionClass.PROHIBITED), TransitionContext())
        self.assertEqual(result.result, Evaluation.BLOCK)

    def test_missing_condition_defers_not_allows(self):
        result = evaluate_transition(self.spec(prerequisites=("approval",)), TransitionContext())
        self.assertEqual(result.result, Evaluation.DEFER)

    def test_failed_condition_blocks(self):
        result = evaluate_transition(self.spec(prerequisites=("approval",)),
                                     TransitionContext({"approval": Observation.FAIL}))
        self.assertEqual(result.result, Evaluation.BLOCK)

    def test_conflicting_condition_remains_conflict(self):
        result = evaluate_transition(self.spec(prerequisites=("approval",)),
                                     TransitionContext({"approval": Observation.CONFLICTED}))
        self.assertEqual(result.result, Evaluation.CONFLICT)

    def test_reversible_transition_requires_compensation_link(self):
        with self.assertRaises(ValueError):
            self.spec(TransitionClass.REVERSIBLE)

    def test_compensation_link_not_allowed_on_other_class(self):
        with self.assertRaises(ValueError):
            self.spec(compensation_transition_id="undo")

    def test_self_transition_requires_explicit_noop_designation(self):
        with self.assertRaises(ValueError):
            TransitionSpec("noop", "READY", "READY", TransitionClass.PERMITTED)
        valid = TransitionSpec("noop", "READY", "READY", TransitionClass.PERMITTED,
                               terminal_transition=True)
        self.assertEqual(valid.source, valid.target)

    def test_postcondition_unknown_is_not_verified(self):
        result = verify_postconditions(self.spec(postconditions=("persisted",)), {})
        self.assertEqual(result.result, Evaluation.DEFER)

    def test_postcondition_failure_is_detected(self):
        result = verify_postconditions(self.spec(postconditions=("persisted",)),
                                       {"persisted": Observation.FAIL})
        self.assertEqual(result.result, Evaluation.BLOCK)

    def test_graph_reachability_and_dead_end_detection(self):
        edges = [
            TransitionSpec("a", "NEW", "READY", TransitionClass.PERMITTED),
            TransitionSpec("b", "READY", "DONE", TransitionClass.PERMITTED),
            TransitionSpec("c", "READY", "FORBIDDEN", TransitionClass.PROHIBITED),
        ]
        report = analyze_state_graph({"NEW", "READY", "DONE", "FORBIDDEN", "ORPHAN"},
                                     edges, {"NEW"}, {"DONE"})
        self.assertEqual(report.reachable, frozenset({"NEW", "READY", "DONE"}))
        self.assertEqual(report.unreachable, frozenset({"FORBIDDEN", "ORPHAN"}))
        self.assertEqual(report.dead_ends, frozenset())

    def test_nonterminal_dead_end_is_reported(self):
        edge = TransitionSpec("a", "NEW", "STUCK", TransitionClass.PERMITTED)
        report = analyze_state_graph({"NEW", "STUCK", "DONE"}, [edge], {"NEW"}, {"DONE"})
        self.assertEqual(report.dead_ends, frozenset({"STUCK"}))

    def test_invalid_graph_references_rejected(self):
        edge = TransitionSpec("a", "NEW", "MISSING", TransitionClass.PERMITTED)
        with self.assertRaises(ValueError):
            analyze_state_graph({"NEW"}, [edge], {"NEW"})

    def test_forbidden_event_temporal_rule(self):
        rule = TemporalRule("r1", TemporalKind.ALWAYS_FORBID, "DOUBLE_COMMIT")
        result = check_temporal_rule(rule, [TraceEvent(1, "COMMIT"), TraceEvent(2, "DOUBLE_COMMIT")])
        self.assertEqual(result.status, TemporalStatus.FAIL)

    def test_response_within_passes(self):
        rule = TemporalRule("r2", TemporalKind.RESPONSE_WITHIN, "COMMIT", "VERIFY", 2)
        result = check_temporal_rule(rule, [TraceEvent(1, "COMMIT"), TraceEvent(3, "VERIFY")],
                                     trace_complete=True)
        self.assertEqual(result.status, TemporalStatus.PASS)

    def test_response_missing_at_complete_trace_fails(self):
        rule = TemporalRule("r2", TemporalKind.RESPONSE_WITHIN, "COMMIT", "VERIFY", 2)
        result = check_temporal_rule(rule, [TraceEvent(1, "COMMIT")], trace_complete=True)
        self.assertEqual(result.status, TemporalStatus.FAIL)

    def test_response_pending_at_incomplete_trace_is_unknown(self):
        rule = TemporalRule("r2", TemporalKind.RESPONSE_WITHIN, "COMMIT", "VERIFY", 3)
        result = check_temporal_rule(rule, [TraceEvent(1, "COMMIT"), TraceEvent(2, "WORKING")])
        self.assertEqual(result.status, TemporalStatus.UNKNOWN)

    def test_response_after_deadline_fails_even_if_trace_incomplete(self):
        rule = TemporalRule("r2", TemporalKind.RESPONSE_WITHIN, "COMMIT", "VERIFY", 2)
        result = check_temporal_rule(rule, [TraceEvent(1, "COMMIT"), TraceEvent(4, "WORKING")])
        self.assertEqual(result.status, TemporalStatus.FAIL)

    def test_precedence(self):
        rule = TemporalRule("r3", TemporalKind.PRECEDES, "APPROVAL", "COMMIT")
        bad = check_temporal_rule(rule, [TraceEvent(1, "COMMIT")])
        good = check_temporal_rule(rule, [TraceEvent(1, "APPROVAL"), TraceEvent(2, "COMMIT")])
        self.assertEqual(bad.status, TemporalStatus.FAIL)
        self.assertEqual(good.status, TemporalStatus.PASS)

    def test_mutual_exclusion(self):
        rule = TemporalRule("r4", TemporalKind.MUTEX, "COMMIT", "ABORT")
        result = check_temporal_rule(rule, [TraceEvent(1, "COMMIT"), TraceEvent(2, "ABORT")])
        self.assertEqual(result.status, TemporalStatus.FAIL)

    def test_terminal_state_is_absorbing(self):
        rule = TemporalRule("r5", TemporalKind.TERMINAL_ABSORBING, "CLOSED")
        bad = check_temporal_rule(rule, [TraceEvent(1, "CLOSED"), TraceEvent(2, "REOPEN")])
        self.assertEqual(bad.status, TemporalStatus.FAIL)

    def test_duplicate_ticks_and_rule_ids_rejected(self):
        with self.assertRaises(ValueError):
            check_temporal_rule(TemporalRule("r", TemporalKind.ALWAYS_FORBID, "X"),
                                [TraceEvent(1, "A"), TraceEvent(1, "B")])
        from transition_taxonomy import analyze_temporal_rules
        with self.assertRaises(ValueError):
            analyze_temporal_rules([
                TemporalRule("same", TemporalKind.ALWAYS_FORBID, "X"),
                TemporalRule("same", TemporalKind.ALWAYS_FORBID, "Y"),
            ], [])


if __name__ == "__main__":
    unittest.main()

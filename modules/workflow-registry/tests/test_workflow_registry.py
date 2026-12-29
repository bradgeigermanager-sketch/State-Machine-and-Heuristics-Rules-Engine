import os
import tempfile
import unittest

from workflow_registry import (
    EvidenceRecord, EvidenceRequirement, RegistryError, TransitionRule,
    WorkflowDefinition, WorkflowRegistry, evaluate_transition,
)


NOW = "2026-01-01T12:00:00Z"
LATER = "2026-01-01T12:05:00Z"


def definition(requires_authorization=False):
    return WorkflowDefinition(
        "test.generic", "1.0.0", "DRAFT",
        ("DRAFT", "READY", "AUTHORIZED", "EXECUTING", "VERIFIED", "BLOCKED"),
        (
            TransitionRule("DRAFT", "READY", ("assessor",),
                           (EvidenceRequirement("scope-defined"),)),
            TransitionRule("READY", "AUTHORIZED", ("approver",),
                           distinct_roles=(("requester", "current_actor"),)),
            TransitionRule("AUTHORIZED", "EXECUTING", ("executor",),
                           requires_authorization=requires_authorization,
                           distinct_roles=(("approver", "current_actor"),)),
            TransitionRule("EXECUTING", "VERIFIED", ("verifier",),
                           (EvidenceRequirement("result-verified"),),
                           distinct_roles=(("executor", "current_actor"),)),
        ),
    )


class WorkflowRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.temp.name, "registry.sqlite")
        self.registry = WorkflowRegistry(self.db)
        self.registry.register_definition(definition(True), NOW)
        self.registry.create_instance("wf-1", "test.generic", "1.0.0",
                                       "scope-A", "requester-1", NOW)

    def tearDown(self):
        self.temp.cleanup()

    def evidence(self, evidence_id, requirement, disposition="SUPPORTS", scope="scope-A"):
        return EvidenceRecord(evidence_id, "wf-1", requirement, scope, disposition,
                              "source:1", "actor:evidence", NOW, LATER)

    def test_definition_versions_are_immutable_and_idempotent(self):
        self.registry.register_definition(definition(True), NOW)
        with self.assertRaises(RegistryError):
            self.registry.register_definition(definition(False), NOW)

    def test_instance_binds_to_exact_definition_version(self):
        with self.assertRaises(RegistryError):
            self.registry.create_instance("wf-2", "test.generic", "9.9",
                                          "scope-A", "requester", NOW)

    def test_evidence_scope_must_match_exactly(self):
        with self.assertRaises(RegistryError):
            self.registry.add_evidence(self.evidence("e-1", "scope-defined", scope="scope-B"))

    def test_evidence_is_append_only(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined"))
        import sqlite3
        with sqlite3.connect(self.db) as db:
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE evidence SET disposition='CONTRADICTS' WHERE evidence_id='e-1'")

    def test_missing_evidence_needs_evidence(self):
        result = self.registry.transition("wf-1", "READY", "assessor-1",
                                           ("assessor",), LATER)
        self.assertEqual(result.outcome, "NEEDS_EVIDENCE")

    def test_supporting_evidence_allows_declared_transition(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined"))
        result = self.registry.transition("wf-1", "READY", "assessor-1",
                                           ("assessor",), LATER)
        self.assertEqual(result.outcome, "ALLOW")
        self.assertEqual(self.registry.get_instance("wf-1")["state"], "READY")

    def test_contradiction_blocks_transition(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined", "CONTRADICTS"))
        result = self.registry.transition("wf-1", "READY", "assessor-1",
                                           ("assessor",), LATER)
        self.assertEqual(result.outcome, "BLOCKED")

    def test_not_performed_is_not_a_pass(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined", "NOT_PERFORMED"))
        result = self.registry.transition("wf-1", "READY", "assessor-1",
                                           ("assessor",), LATER)
        self.assertEqual(result.outcome, "NEEDS_EVIDENCE")

    def test_unavailable_is_not_evidence_of_absence(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined", "UNAVAILABLE"))
        result = self.registry.transition("wf-1", "READY", "assessor-1",
                                           ("assessor",), LATER)
        self.assertEqual(result.outcome, "NEEDS_EVIDENCE")

    def test_not_applicable_requires_explicit_rule_permission(self):
        rule = TransitionRule("A", "B", evidence_requirements=(
            EvidenceRequirement("optional-check", ("SUPPORTS", "NOT_APPLICABLE"), True),))
        evidence = [EvidenceRecord("e", "wf", "optional-check", "s", "NOT_APPLICABLE",
                                   "source", "actor", NOW, LATER)]
        result = evaluate_transition(rule, scope="s", actor_ref="actor",
                                     actor_roles=(), role_actors={}, evidence=evidence,
                                     occurred_at=LATER)
        self.assertEqual(result.outcome, "ALLOW")

    def test_wrong_role_blocks_transition(self):
        result = self.registry.transition("wf-1", "READY", "user", ("requester",), LATER)
        self.assertEqual(result.outcome, "BLOCKED")

    def test_undeclared_edge_blocks_transition(self):
        result = self.registry.transition("wf-1", "BLOCKED", "user", (), LATER)
        self.assertEqual(result.outcome, "BLOCKED")

    def test_authorization_must_be_scoped_versioned_and_unexpired(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined"))
        self.registry.transition("wf-1", "READY", "assessor-1", ("assessor",), LATER)
        self.registry.record_authorization("auth-1", "wf-1", "scope-A", "EXECUTING",
                                           "approver-1", "executor-1", LATER,
                                           "2026-01-01T13:00:00Z", "1")
        # Advance state to AUTHORIZED; this transition has no authorization requirement.
        result = self.registry.transition("wf-1", "AUTHORIZED", "approver-1",
                                          ("approver",), "2026-01-01T12:06:00Z",
                                          role_actors={"requester": "requester-1"})
        self.assertEqual(result.outcome, "ALLOW")
        result = self.registry.transition("wf-1", "EXECUTING", "executor-1",
                                          ("executor",), "2026-01-01T12:07:00Z",
                                          role_actors={"approver": "approver-1"},
                                          authorization_id="auth-1")
        self.assertEqual(result.outcome, "ALLOW")

    def test_expired_authorization_blocks(self):
        rule = TransitionRule("A", "B", requires_authorization=True)
        result = evaluate_transition(
            rule, scope="s", actor_ref="actor", actor_roles=(), role_actors={},
            evidence=[], authorization={"scope": "s", "to_state": "B",
            "status": "ACTIVE", "expires_at": "2026-01-01T12:00:00Z"},
            occurred_at=LATER)
        self.assertEqual(result.outcome, "BLOCKED")

    def test_authorization_scope_mismatch_blocks(self):
        rule = TransitionRule("A", "B", requires_authorization=True)
        result = evaluate_transition(
            rule, scope="s1", actor_ref="actor", actor_roles=(), role_actors={},
            evidence=[], authorization={"scope": "s2", "to_state": "B",
            "status": "ACTIVE", "expires_at": "2026-01-01T13:00:00Z"},
            occurred_at=LATER)
        self.assertEqual(result.outcome, "BLOCKED")

    def test_event_chain_verifies_and_preserves_sequence(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined"))
        self.registry.transition("wf-1", "READY", "assessor-1", ("assessor",), LATER)
        events = self.registry.list_events("wf-1")
        self.assertEqual([e["sequence"] for e in events], list(range(1, len(events) + 1)))
        self.assertTrue(self.registry.verify_event_chain("wf-1"))

    def test_duplicate_event_id_rejected(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined"))
        self.registry.transition("wf-1", "READY", "assessor-1", ("assessor",),
                                 LATER, event_id="fixed-event")
        with self.assertRaises(Exception):
            self.registry.transition("wf-1", "AUTHORIZED", "approver-1",
                                     ("approver",), "2026-01-01T12:06:00Z",
                                     role_actors={"requester": "requester-1"},
                                     event_id="fixed-event")

    def test_support_plus_not_performed_does_not_satisfy_requirement(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined", "SUPPORTS"))
        self.registry.add_evidence(self.evidence("e-2", "scope-defined", "NOT_PERFORMED"))
        result = self.registry.transition("wf-1", "READY", "assessor-1",
                                          ("assessor",), LATER)
        self.assertEqual(result.outcome, "NEEDS_EVIDENCE")

    def test_authorization_must_name_the_acting_recipient(self):
        rule = TransitionRule("A", "B", requires_authorization=True)
        result = evaluate_transition(
            rule, scope="s", actor_ref="executor-A", actor_roles=(), role_actors={},
            evidence=[], authorization={"scope": "s", "to_state": "B",
            "status": "ACTIVE", "issued_at": NOW, "expires_at": "2026-01-01T13:00:00Z",
            "recipient_ref": "executor-B"}, occurred_at=LATER)
        self.assertEqual(result.outcome, "BLOCKED")

    def test_future_issued_authorization_cannot_be_used(self):
        rule = TransitionRule("A", "B", requires_authorization=True)
        result = evaluate_transition(
            rule, scope="s", actor_ref="executor", actor_roles=(), role_actors={},
            evidence=[], authorization={"scope": "s", "to_state": "B",
            "status": "ACTIVE", "issued_at": "2026-01-01T13:00:00Z",
            "expires_at": "2026-01-01T14:00:00Z",
            "recipient_ref": "executor"}, occurred_at=LATER)
        self.assertEqual(result.outcome, "BLOCKED")

    def test_event_chain_detects_payload_tampering(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined"))
        events = self.registry.list_events("wf-1")
        self.assertTrue(self.registry.verify_event_chain("wf-1"))
        import sqlite3
        with sqlite3.connect(self.db) as db:
            db.execute("DROP TRIGGER events_no_update")
            db.execute("UPDATE events SET payload_json='{}' WHERE workflow_id='wf-1' AND sequence=1")
        self.assertFalse(self.registry.verify_event_chain("wf-1"))

    def test_revoked_authorization_cannot_be_used(self):
        self.registry.add_evidence(self.evidence("e-1", "scope-defined"))
        self.registry.transition("wf-1", "READY", "assessor-1", ("assessor",), LATER)
        self.registry.transition("wf-1", "AUTHORIZED", "approver-1",
                                 ("approver",), "2026-01-01T12:06:00Z",
                                 role_actors={"requester": "requester-1"})
        self.registry.record_authorization(
            "auth-revoke", "wf-1", "scope-A", "EXECUTING",
            "approver-1", "executor-1", "2026-01-01T12:07:00Z",
            "2026-01-01T13:00:00Z", "1")
        self.registry.revoke_authorization(
            "auth-revoke", "wf-1", "revoke-1", "approver-1",
            "2026-01-01T12:08:00Z", "reason:withdrawn")
        result = self.registry.transition(
            "wf-1", "EXECUTING", "executor-1", ("executor",),
            "2026-01-01T12:09:00Z",
            role_actors={"approver": "approver-1"},
            authorization_id="auth-revoke")
        self.assertEqual(result.outcome, "BLOCKED")

    def test_generic_domain_event_is_append_only_and_does_not_change_state(self):
        self.registry.record_workflow_event(
            "wf-1", "review-note-1", "REVIEW_NOTE_RECORDED", "reviewer-1",
            LATER, {"note_ref": "note:1", "classification": "OBSERVATION"})
        self.assertEqual(self.registry.get_instance("wf-1")["state"], "DRAFT")
        self.assertEqual(self.registry.list_events("wf-1")[-1]["event_type"],
                         "REVIEW_NOTE_RECORDED")
        self.assertTrue(self.registry.verify_event_chain("wf-1"))

    def test_policy_version_is_captured_on_instance_and_events(self):
        events = self.registry.list_events("wf-1")
        self.assertTrue(all(e["policy_version"] == "1" for e in events))


if __name__ == "__main__":
    unittest.main()

"""Executable standard-library tests: python -m unittest discover -s modules/progressive-authority/python -v"""
import unittest
from datetime import datetime, timedelta, timezone

from progressive_authority import (
    DenialCode, Evidence, Grant, Policy, ProgressiveAuthority, Record, State,
)


class ProgressiveAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)
        self.policy = Policy(
            policy_id="test-policy",
            required_evidence=frozenset({"training", "supervised_tasks"}),
            minimum_warmup=timedelta(days=2),
            provisional_permissions=frozenset({"sandbox.read", "sandbox.execute"}),
            max_grant_duration=timedelta(days=10),
        )
        self.engine = ProgressiveAuthority(self.policy)
        self.record = Record("principal-1", created_at=self.now - timedelta(days=5))

    def add_valid_evidence(self):
        self.record.evidence.extend([
            Evidence("e1", "training", "principal-1", "training-system", self.now - timedelta(days=2), verified=True),
            Evidence("e2", "supervised_tasks", "principal-1", "supervisor", self.now - timedelta(days=1), verified=True),
        ])

    def advance_to_provisional(self):
        self.assertTrue(self.engine.transition(
            self.record, State.PREPARATION, actor_id="registrar", reason="identity checked",
            now=self.now - timedelta(days=4), identity_verified=True).allowed)
        self.assertTrue(self.engine.transition(
            self.record, State.PROVISIONAL, actor_id="sponsor", reason="prerequisites met",
            now=self.now - timedelta(days=3), prerequisites_satisfied=True).allowed)

    def test_waiting_alone_does_not_demonstrate_readiness(self):
        self.advance_to_provisional()
        result = self.engine.transition(
            self.record, State.READINESS_DEMONSTRATED, actor_id="system",
            reason="timer elapsed", now=self.now)
        self.assertFalse(result.allowed)
        self.assertEqual(result.code, DenialCode.EVIDENCE_INCOMPLETE)

    def test_warmup_is_a_separate_required_guard(self):
        self.advance_to_provisional()
        self.add_valid_evidence()
        result = self.engine.transition(
            self.record, State.READINESS_DEMONSTRATED, actor_id="system",
            reason="early attempt", now=self.now - timedelta(days=2))
        self.assertFalse(result.allowed)
        self.assertEqual(result.code, DenialCode.WARMUP_INCOMPLETE)

    def test_stale_evidence_blocks_readiness(self):
        self.advance_to_provisional()
        self.record.evidence.append(Evidence(
            "e1", "training", "principal-1", "training-system",
            self.now - timedelta(days=3), valid_until=self.now - timedelta(seconds=1), verified=True))
        self.record.evidence.append(Evidence(
            "e2", "supervised_tasks", "principal-1", "supervisor",
            self.now - timedelta(days=1), verified=True))
        result = self.engine.transition(
            self.record, State.READINESS_DEMONSTRATED, actor_id="system",
            reason="assess", now=self.now)
        self.assertFalse(result.allowed)
        self.assertEqual(result.code, DenialCode.EVIDENCE_STALE)

    def test_full_path_requires_independent_assessor_and_explicit_grant(self):
        self.advance_to_provisional()
        self.add_valid_evidence()
        self.assertTrue(self.engine.transition(
            self.record, State.READINESS_DEMONSTRATED, actor_id="system",
            reason="evidence accepted", now=self.now).allowed)
        self.assertEqual(self.engine.transition(
            self.record, State.QUALIFIED, actor_id="assessor",
            reason="self assessment", now=self.now, assessor_id="principal-1").code,
            DenialCode.ASSESSOR_NOT_INDEPENDENT)
        self.assertTrue(self.engine.transition(
            self.record, State.QUALIFIED, actor_id="assessor",
            reason="independent assessment", now=self.now, assessor_id="assessor-2").allowed)
        self.assertEqual(self.engine.transition(
            self.record, State.AUTHORIZED, actor_id="system",
            reason="no grant", now=self.now).code, DenialCode.APPROVAL_REQUIRED)

    def qualified_record(self):
        self.advance_to_provisional()
        self.add_valid_evidence()
        self.assertTrue(self.engine.transition(
            self.record, State.READINESS_DEMONSTRATED, actor_id="system",
            reason="evidence accepted", now=self.now).allowed)
        self.assertTrue(self.engine.transition(
            self.record, State.QUALIFIED, actor_id="assessor",
            reason="independent assessment", now=self.now, assessor_id="assessor-2").allowed)

    def valid_grant(self):
        return Grant(
            "g1", "principal-1", frozenset({"records.read"}),
            frozenset({"resource-A"}), "case-review", "manager-1", True,
            self.now - timedelta(minutes=1), self.now + timedelta(days=2),
            "test-policy",
        )

    def test_self_approval_is_denied(self):
        self.qualified_record()
        g = self.valid_grant()
        g = Grant(**{**g.__dict__, "approver_id": "principal-1"})
        result = self.engine.transition(
            self.record, State.AUTHORIZED, actor_id="principal-1",
            reason="self approve", now=self.now, grant=g)
        self.assertEqual(result.code, DenialCode.SELF_APPROVAL_PROHIBITED)

    def test_valid_grant_and_per_operation_check(self):
        self.qualified_record()
        self.assertTrue(self.engine.transition(
            self.record, State.AUTHORIZED, actor_id="manager-1",
            reason="approved", now=self.now, grant=self.valid_grant()).allowed)
        self.assertTrue(self.engine.transition(
            self.record, State.MONITORED, actor_id="system",
            reason="monitoring enabled", now=self.now).allowed)
        self.assertTrue(self.engine.authorize_operation(
            self.record, permission="records.read", resource="resource-A",
            purpose="case-review", now=self.now).allowed)
        self.assertFalse(self.engine.authorize_operation(
            self.record, permission="records.write", resource="resource-A",
            purpose="case-review", now=self.now).allowed)

    def test_expired_grant_fails_at_operation_time(self):
        self.qualified_record()
        expired = Grant(
            "g-expired", "principal-1", frozenset({"records.read"}),
            frozenset({"resource-A"}), "case-review", "manager-1", True,
            self.now - timedelta(days=3), self.now - timedelta(seconds=1),
            "test-policy",
        )
        # Grant cannot be used to enter AUTHORIZED.
        result = self.engine.transition(
            self.record, State.AUTHORIZED, actor_id="manager-1",
            reason="expired approval", now=self.now, grant=expired)
        self.assertEqual(result.code, DenialCode.GRANT_EXPIRED)

    def test_provisional_scope_is_explicit_allowlist(self):
        self.assertTrue(self.engine.provisional_permission_allowed("sandbox.execute"))
        self.assertFalse(self.engine.provisional_permission_allowed("production.admin"))

    def test_revision_conflict_blocks_stale_writer(self):
        result = self.engine.transition(
            self.record, State.PREPARATION, actor_id="registrar",
            reason="identity checked", now=self.now, identity_verified=True,
            expected_revision=99)
        self.assertEqual(result.code, DenialCode.REVISION_CONFLICT)

    def test_invalid_transition_is_denied(self):
        result = self.engine.transition(
            self.record, State.AUTHORIZED, actor_id="system",
            reason="skip all stages", now=self.now)
        self.assertEqual(result.code, DenialCode.INVALID_TRANSITION)


if __name__ == "__main__":
    unittest.main()

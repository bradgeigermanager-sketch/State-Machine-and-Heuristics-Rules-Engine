import os
import tempfile
import unittest

from workflow_registry import RegistryError, WorkflowDefinition, WorkflowRegistry
from wellbeing_reassessment_workflow import WellbeingReassessmentWorkflow


NOW = "2026-01-01T12:00:00Z"
DUE = "2026-01-01T13:00:00Z"
LATER = "2026-01-01T14:00:00Z"
TRIGGER = {"state": "MANDATORY_REASSESSMENT", "policy_ref": "p1",
           "policy_version": "1.0.0", "assessment_ref": "a1",
           "triggers": [{"trigger": "EXPLICIT_CORRECTION"}],
           "automatic_disposition": "NONE"}


class WellbeingReassessmentWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.registry = WorkflowRegistry(os.path.join(self.temp.name, "r.sqlite"))
        definition = WorkflowDefinition("wellbeing.test", "1.0", "OPEN",
                                        ("OPEN", "CLOSED"), ())
        self.registry.register_definition(definition, NOW)
        self.registry.create_instance("wf", "wellbeing.test", "1.0", "scope",
                                       "requester", NOW)
        self.adapter = WellbeingReassessmentWorkflow(self.registry)
        self.adapter.create_trigger("wf", "rr1", "trigger1", "system", NOW,
                                    TRIGGER, "reviewer", DUE, ("evidence:1",))

    def tearDown(self):
        self.temp.cleanup()

    def test_trigger_is_append_only_event_not_state_transition(self):
        self.assertEqual("OPEN", self.registry.get_instance("wf")["state"])
        self.assertEqual("OPEN", self.adapter.status("wf", "rr1", NOW)["state"])
        self.assertTrue(self.registry.verify_event_chain("wf"))

    def test_only_assigned_owner_can_acknowledge(self):
        with self.assertRaises(RegistryError):
            self.adapter.acknowledge("wf", "rr1", "ack1", "other", NOW)
        self.adapter.acknowledge("wf", "rr1", "ack1", "reviewer", NOW)
        self.assertEqual("ACKNOWLEDGED", self.adapter.status("wf", "rr1", NOW)["state"])

    def test_outcome_requires_acknowledgment(self):
        with self.assertRaises(RegistryError):
            self.adapter.record_outcome("wf", "rr1", "out1", "reviewer", NOW,
                                        "REASSESSMENT_COMPLETED", ("note:1",))

    def test_completed_outcome_requires_reference(self):
        self.adapter.acknowledge("wf", "rr1", "ack1", "reviewer", NOW)
        with self.assertRaises(RegistryError):
            self.adapter.record_outcome("wf", "rr1", "out1", "reviewer", LATER,
                                        "REASSESSMENT_COMPLETED")

    def test_valid_outcome_does_not_change_workflow_state(self):
        self.adapter.acknowledge("wf", "rr1", "ack1", "reviewer", NOW)
        self.adapter.record_outcome("wf", "rr1", "out1", "reviewer", LATER,
                                    "REASSESSMENT_COMPLETED", ("note:1",))
        self.assertEqual("OUTCOME_RECORDED",
                         self.adapter.status("wf", "rr1", LATER)["state"])
        self.assertEqual("OPEN", self.registry.get_instance("wf")["state"])

    def test_deadline_status_is_computed_not_automatically_escalated(self):
        status = self.adapter.status("wf", "rr1", LATER)
        self.assertEqual("OVERDUE", status["state"])
        self.assertFalse(status["escalated"])

    def test_escalation_cannot_precede_deadline(self):
        with self.assertRaises(RegistryError):
            self.adapter.record_escalation("wf", "rr1", "esc1", "reviewer", NOW,
                                           "not yet due", "supervisor")

    def test_escalation_is_explicit_audited_event(self):
        self.adapter.record_escalation("wf", "rr1", "esc1", "reviewer", LATER,
                                       "deadline exceeded", "supervisor")
        status = self.adapter.status("wf", "rr1", LATER)
        self.assertEqual("ESCALATED", status["state"])
        self.assertTrue(self.registry.verify_event_chain("wf"))

    def test_acknowledgment_cannot_precede_trigger(self):
        with self.assertRaises(RegistryError):
            self.adapter.acknowledge("wf", "rr1", "ack-early", "reviewer",
                                     "2026-01-01T11:59:00Z")

    def test_outcome_cannot_precede_acknowledgment(self):
        self.adapter.acknowledge("wf", "rr1", "ack1", "reviewer", NOW)
        with self.assertRaises(RegistryError):
            self.adapter.record_outcome("wf", "rr1", "out-early", "reviewer",
                                        "2026-01-01T11:59:00Z", "UNABLE_TO_COMPLETE")

    def test_unknown_outcome_is_rejected(self):
        self.adapter.acknowledge("wf", "rr1", "ack1", "reviewer", NOW)
        with self.assertRaises(RegistryError):
            self.adapter.record_outcome("wf", "rr1", "out1", "reviewer", LATER,
                                        "AUTOMATICALLY_CLEARED")

    def test_duplicate_trigger_reference_is_rejected(self):
        with self.assertRaises(RegistryError):
            self.adapter.create_trigger("wf", "rr1", "trigger2", "system", NOW,
                                        TRIGGER, "reviewer", DUE)

    def test_no_outcome_can_be_written_before_acknowledgment_or_after_close(self):
        self.adapter.acknowledge("wf", "rr1", "ack1", "reviewer", NOW)
        self.adapter.record_outcome("wf", "rr1", "out1", "reviewer", LATER,
                                    "UNABLE_TO_COMPLETE")
        with self.assertRaises(RegistryError):
            self.adapter.record_outcome("wf", "rr1", "out2", "reviewer", LATER,
                                        "NO_CHANGE_REPORTED")


if __name__ == "__main__":
    unittest.main()

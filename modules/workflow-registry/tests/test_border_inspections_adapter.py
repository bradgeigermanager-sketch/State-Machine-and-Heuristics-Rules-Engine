import unittest

from workflow_registry import RegistryError
from adapters.border_inspections_adapter import (
    COMMON_STATES, build_border_workflow_definition,
    build_border_workflow_definitions,
)


class BorderInspectionAdapterTests(unittest.TestCase):
    def test_domains_have_separate_versioned_definitions(self):
        definitions = build_border_workflow_definitions()
        self.assertEqual(len(definitions), 3)
        self.assertEqual(len({d.definition_id for d in definitions}), 3)
        self.assertTrue(all(d.version == "1.0.0" for d in definitions))
        self.assertTrue(all(d.states == COMMON_STATES for d in definitions))

    def test_domain_requirements_do_not_bleed_across_workflows(self):
        traveler = build_border_workflow_definition("traveler")
        cargo = build_border_workflow_definition("cargo")
        traveler_reqs = {r.requirement_id for edge in traveler.transitions
                         for r in edge.evidence_requirements}
        cargo_reqs = {r.requirement_id for edge in cargo.transitions
                      for r in edge.evidence_requirements}
        self.assertIn("traveler-rights-and-protection-review", traveler_reqs)
        self.assertIn("cargo-owner-notice-and-review-safeguards", cargo_reqs)
        self.assertNotIn("cargo-owner-notice-and-review-safeguards", traveler_reqs)
        self.assertNotIn("traveler-rights-and-protection-review", cargo_reqs)

    def test_all_disposition_paths_require_independent_review_and_authorization(self):
        for definition in build_border_workflow_definitions():
            edges = {(r.from_state, r.to_state): r for r in definition.transitions}
            authorize = edges[("FINDINGS_REVIEWED", "DISPOSITION_AUTHORIZED")]
            execute = edges[("DISPOSITION_AUTHORIZED", "DISPOSITION_RECORDED")]
            verify = edges[("DISPOSITION_RECORDED", "INDEPENDENTLY_VERIFIED")]
            self.assertIn(("requester", "current_actor"), authorize.distinct_roles)
            self.assertTrue(execute.requires_authorization)
            self.assertIn(("approver", "current_actor"), execute.distinct_roles)
            self.assertIn(("executor", "current_actor"), verify.distinct_roles)

    def test_authority_and_effective_date_are_explicit_gates(self):
        for definition in build_border_workflow_definitions():
            edges = {(r.from_state, r.to_state): r for r in definition.transitions}
            scope = edges[("DRAFT", "SCOPE_ESTABLISHED")]
            authority = edges[("SCOPE_ESTABLISHED", "AUTHORITY_REVIEWED")]
            self.assertIn("jurisdiction-and-effective-date",
                          {e.requirement_id for e in scope.evidence_requirements})
            self.assertIn("current-primary-authority",
                          {e.requirement_id for e in authority.evidence_requirements})
            self.assertIn("policy-version-and-applicability",
                          {e.requirement_id for e in authority.evidence_requirements})

    def test_no_direct_transition_from_draft_to_disposition(self):
        for definition in build_border_workflow_definitions():
            self.assertNotIn(("DRAFT", "DISPOSITION_AUTHORIZED"),
                             {(r.from_state, r.to_state) for r in definition.transitions})

    def test_unsupported_domain_is_rejected(self):
        with self.assertRaises(ValueError):
            build_border_workflow_definition("all-in-one")

    def test_every_transition_references_declared_states(self):
        for definition in build_border_workflow_definitions():
            self.assertTrue(all(r.from_state in definition.states and
                                r.to_state in definition.states
                                for r in definition.transitions))


if __name__ == "__main__":
    unittest.main()

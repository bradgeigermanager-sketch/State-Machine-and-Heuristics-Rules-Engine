import unittest
from planned_references import *

class PlannedReferenceTests(unittest.TestCase):
    def base(self, **kw):
        d=dict(reference_id="R1",intended_use="support claim C1",material=True,
               candidate_source_id="SRC-1",required_by_milestone="draft-review",
               earliest_dependent_milestone="drafting",acquisition_task_created=True)
        d.update(kw); return PlannedReference(**d)
    def test_no_candidate_is_planned(self):
        r=evaluate_planned_reference(self.base(candidate_source_id=""))
        self.assertEqual(r.readiness,Readiness.PLANNED); self.assertFalse(r.may_finalize_dependent_work)
    def test_candidate_is_not_automatically_verified(self):
        r=evaluate_planned_reference(self.base(acquisition_task_created=False))
        self.assertEqual(r.readiness,Readiness.ACQUISITION_REQUIRED); self.assertFalse(r.may_finalize_dependent_work)
    def test_existing_package_reuse_requires_all_gates(self):
        r=evaluate_planned_reference(self.base(existing_package_match=True,package_verified=True,
            package_version_matches=True,coverage_complete=True,use_authorized=True,
            required_checks_complete=True))
        self.assertEqual(r.readiness,Readiness.VERIFIED_READY); self.assertTrue(r.may_finalize_dependent_work)
    def test_incomplete_package_blocks(self):
        r=evaluate_planned_reference(self.base(existing_package_match=True,package_verified=True))
        self.assertEqual(r.readiness,Readiness.PARTIALLY_READY); self.assertFalse(r.may_finalize_dependent_work)
    def test_no_task_blocks(self):
        r=evaluate_planned_reference(self.base(acquisition_task_created=False))
        self.assertFalse(r.may_finalize_dependent_work)
    def test_missing_milestone_blocks(self):
        r=evaluate_planned_reference(self.base(required_by_milestone=""))
        self.assertFalse(r.may_finalize_dependent_work)
    def test_unavailable_requires_replan_or_exception(self):
        r=evaluate_planned_reference(self.base(source_unavailable=True))
        self.assertEqual(r.readiness,Readiness.BLOCKED); self.assertFalse(r.may_finalize_dependent_work)
    def test_verified_alternative_is_not_silently_assumed_ready(self):
        r=evaluate_planned_reference(self.base(source_unavailable=True,verified_alternative_available=True))
        self.assertEqual(r.readiness,Readiness.ALTERNATIVE_REQUIRED); self.assertFalse(r.may_finalize_dependent_work)
    def test_authorized_exception_is_explicit(self):
        r=evaluate_planned_reference(self.base(source_unavailable=True,approved_exception=True))
        self.assertTrue(r.may_finalize_dependent_work)
    def test_removed_claim_closes_dependency(self):
        r=evaluate_planned_reference(self.base(claim_removed_or_rescoped=True))
        self.assertEqual(r.readiness,Readiness.NO_LONGER_NEEDED)
    def test_nonmaterial_reference_not_a_hard_gate(self):
        r=evaluate_planned_reference(self.base(material=False,candidate_source_id=""))
        self.assertTrue(r.may_finalize_dependent_work)
    def test_plan_gate_requires_all_material_refs(self):
        ready=self.base(existing_package_match=True,package_verified=True,package_version_matches=True,
            coverage_complete=True,use_authorized=True,required_checks_complete=True)
        blocked=self.base(reference_id="R2",acquisition_task_created=False)
        self.assertFalse(may_finalize((ready,blocked)))
        self.assertTrue(may_finalize((ready,)))

if __name__ == "__main__": unittest.main()

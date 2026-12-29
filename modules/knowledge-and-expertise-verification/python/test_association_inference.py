import unittest
from association_inference import AssociationClaim, AssociationClass, AssociationEvidence, AssociationKind, ClaimKind, association_is_transitive, evaluate_association
from knowledge_expertise import Status


def ev(kind=AssociationKind.AFFILIATION, **kw):
    values=dict(kind=kind,subject="A",related_entity="B",topic="safety",verified=True,direct=True,current=True,scope_match=True,level_match=True,demonstrated=True,reliable_method=True)
    values.update(kw)
    return AssociationEvidence(**values)


def expected(**kw):
    values=dict(kind=ClaimKind.EXPECTED_FAMILIARITY,topic="safety",required_level="basic",expectation_basis="published role standard",expectation_explicit=True,expectation_communicated=True,reasonable_access=True,reasonable_opportunity=True,role_relevance=True,scope_defined=True,proportionate=True)
    values.update(kw)
    return AssociationClaim(**values)


class AssociationInferenceTests(unittest.TestCase):
    def test_affiliation_does_not_prove_familiarity(self):
        r=evaluate_association(ev(direct=False,demonstrated=False),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety","basic"))
        self.assertEqual(r.status,Status.UNKNOWN); self.assertEqual(r.classification,AssociationClass.NON_ENTAILING)
    def test_proximity_does_not_transfer_knowledge(self):
        self.assertEqual(evaluate_association(ev(AssociationKind.PROXIMITY,direct=False,demonstrated=False),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety")).status,Status.UNKNOWN)
    def test_associated_expert_does_not_transfer_expertise(self):
        self.assertEqual(evaluate_association(ev(AssociationKind.ASSOCIATED_EXPERT,direct=False,demonstrated=False),AssociationClaim(ClaimKind.EXPERTISE,"safety",evidence_standard="standard")).status,Status.UNKNOWN)
    def test_access_does_not_prove_use(self):
        self.assertEqual(evaluate_association(ev(AssociationKind.ACCESS,direct=False,demonstrated=False),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety")).status,Status.UNKNOWN)
    def test_document_ownership_does_not_prove_reading(self):
        self.assertEqual(evaluate_association(ev(AssociationKind.DOCUMENT_OWNERSHIP,direct=False,demonstrated=False),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety")).status,Status.UNKNOWN)
    def test_shared_project_does_not_prove_every_member_knows_every_part(self):
        self.assertEqual(evaluate_association(ev(AssociationKind.SHARED_PROJECT,direct=False,demonstrated=False),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety")).status,Status.UNKNOWN)
    def test_role_alone_does_not_create_expectation(self):
        r=evaluate_association(ev(AssociationKind.SHARED_ROLE,direct=False,demonstrated=False),expected(expectation_explicit=False,expectation_communicated=False))
        self.assertEqual(r.status,Status.UNKNOWN); self.assertIn("No adverse inference",r.permitted_conclusion)
    def test_fair_expectation_is_prospective_only(self):
        r=evaluate_association(ev(AssociationKind.SHARED_ROLE,direct=False,demonstrated=False),expected())
        self.assertEqual(r.status,Status.SUPPORTED); self.assertEqual(r.classification,AssociationClass.CONDITIONAL_EXPECTATION)
        self.assertIn("actual familiarity remains unproven",r.permitted_conclusion)
    def test_no_opportunity_blocks_expectation(self):
        self.assertEqual(evaluate_association(ev(),expected(reasonable_opportunity=False)).status,Status.UNKNOWN)
    def test_topic_mismatch_blocks_inference(self):
        self.assertEqual(evaluate_association(ev(topic="finance"),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety")).status,Status.UNKNOWN)
    def test_direct_assessment_supports_bounded_familiarity(self):
        r=evaluate_association(ev(AssociationKind.DIRECT_EXPOSURE),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety","basic"))
        self.assertEqual(r.status,Status.SUPPORTED); self.assertIn("time window",r.permitted_conclusion)
    def test_exposure_without_assessment_is_unknown(self):
        self.assertEqual(evaluate_association(ev(AssociationKind.DIRECT_EXPOSURE,demonstrated=False),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety","basic")).status,Status.UNKNOWN)
    def test_familiarity_does_not_establish_competence(self):
        self.assertEqual(evaluate_association(ev(AssociationKind.INSTRUCTION),AssociationClaim(ClaimKind.COMPETENCE,"safety","operational")).status,Status.UNKNOWN)
    def test_task_performance_supports_only_scoped_competence(self):
        r=evaluate_association(ev(AssociationKind.DEMONSTRATED_PERFORMANCE),AssociationClaim(ClaimKind.COMPETENCE,"safety","operational"))
        self.assertEqual(r.status,Status.SUPPORTED); self.assertIn("Task-specific",r.permitted_conclusion)
    def test_single_performance_not_expertise(self):
        self.assertEqual(evaluate_association(ev(AssociationKind.DEMONSTRATED_PERFORMANCE,repeated=False),AssociationClaim(ClaimKind.EXPERTISE,"safety",evidence_standard="standard")).status,Status.UNKNOWN)
    def test_repeated_performance_and_standard_support_expertise(self):
        self.assertEqual(evaluate_association(ev(AssociationKind.DEMONSTRATED_PERFORMANCE,repeated=True),AssociationClaim(ClaimKind.EXPERTISE,"safety",evidence_standard="standard")).status,Status.SUPPORTED)
    def test_missing_expertise_standard_blocks_claim(self):
        self.assertEqual(evaluate_association(ev(AssociationKind.DEMONSTRATED_PERFORMANCE,repeated=True),AssociationClaim(ClaimKind.EXPERTISE,"safety")).status,Status.UNKNOWN)
    def test_stale_unverified_or_level_mismatch_is_unknown(self):
        for change in ({"verified":False},{"current":False},{"level_match":False}):
            with self.subTest(change=change):
                self.assertEqual(evaluate_association(ev(AssociationKind.DIRECT_EXPOSURE,**change),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety","basic")).status,Status.UNKNOWN)
    def test_conflicts_are_preserved(self):
        self.assertEqual(evaluate_association(ev(conflicting=True),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety")).status,Status.CONFLICTED)
    def test_contrary_evidence_is_not_averaged(self):
        self.assertEqual(evaluate_association(ev(),AssociationClaim(ClaimKind.ACTUAL_FAMILIARITY,"safety",contrary_evidence=True)).status,Status.CONFLICTED)
    def test_association_is_not_transitive(self):
        self.assertFalse(association_is_transitive(True,True))
    def test_required_identifiers_and_nonnegative_age(self):
        with self.assertRaises(ValueError): AssociationEvidence(AssociationKind.AFFILIATION,"","B","safety")
        with self.assertRaises(ValueError): AssociationEvidence(AssociationKind.AFFILIATION,"A","B","safety",age_days=-1)


if __name__=="__main__":
    unittest.main()

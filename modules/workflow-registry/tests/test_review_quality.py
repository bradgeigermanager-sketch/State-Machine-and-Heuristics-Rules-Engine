import unittest, os, tempfile
from workflow_registry import WorkflowDefinition, WorkflowRegistry
from review_quality import ReviewQualityLedger
from review_quality import (QualityObservation, ReviewQualityError,
    summarize_reviewer_observations, validate_competence_evidence, compare_review_findings)

def obs(ref="o1", typ="FINDING_CORROBORATED", disposition="CONFIRMED",
        dimension="REASONING", reviewer="r1", applicable=True):
    return QualityObservation(ref,reviewer,"review:1","domain:law","rubric:1",
        typ,disposition,dimension,("evidence:"+ref,),"assessor:1","MODERATE",
        applicable)

class ReviewQualityTests(unittest.TestCase):
    def test_summary_is_descriptive_and_scoped(self):
        result=summarize_reviewer_observations([obs(),obs("o2","REQUIRED_CHECK_OMITTED","CONFIRMED","COVERAGE")],"r1","domain:law","rubric:1")
        self.assertEqual(2,result["applicable_observation_count"])
        self.assertFalse(result["competence_determined"])
        self.assertEqual("DESCRIPTIVE_ONLY",result["interpretation"])
    def test_non_applicable_check_cannot_be_omission(self):
        with self.assertRaises(ReviewQualityError):
            obs(typ="REQUIRED_CHECK_OMITTED",applicable=False).validate()
    def test_self_assessment_not_accepted(self):
        item=QualityObservation("o","r1","rev","dom","v1","REASONING_GAP","CONFIRMED","REASONING",("e",),"r1","HIGH")
        with self.assertRaises(ReviewQualityError): item.validate()
    def test_duplicate_observation_refs_rejected(self):
        with self.assertRaises(ReviewQualityError):
            summarize_reviewer_observations([obs(),obs()],"r1","domain:law","rubric:1")
    def test_scope_is_not_pooled_across_rubrics(self):
        result=summarize_reviewer_observations([obs()],"r1","domain:law","rubric:2")
        self.assertEqual(0,result["observation_count"])
    def test_competence_requires_separate_evidence(self):
        with self.assertRaises(ReviewQualityError): validate_competence_evidence({"person_ref":"r1"})
        validate_competence_evidence({"person_ref":"r1","domain_ref":"law","competency_ref":"x",
          "evidence_refs":["certificate:1"],"assessor_ref":"assessor","assessment_method":"observed task",
          "valid_from":"2026-01-01","status":"DEMONSTRATED"})
    def test_review_disagreement_is_not_a_credibility_judgment(self):
        result=compare_review_findings({"finding_ref":"f","reviewer_ref":"a","criterion_ref":"c","position":"YES","evidence_refs":["e1"]},
          {"finding_ref":"f","reviewer_ref":"b","criterion_ref":"c","position":"NO","evidence_refs":["e2"]})
        self.assertEqual("DISAGREEMENT_REQUIRES_RECONCILIATION",result["classification"])
        self.assertFalse(result["credibility_determined"])
    def test_criterion_mismatch_separated_from_disagreement(self):
        result=compare_review_findings({"finding_ref":"f1","reviewer_ref":"a","criterion_ref":"c1","position":"YES","evidence_refs":["e1"]},
          {"finding_ref":"f2","reviewer_ref":"b","criterion_ref":"c2","position":"NO","evidence_refs":["e2"]})
        self.assertEqual("CRITERION_MISMATCH",result["classification"])

class ReviewQualityLedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.registry=WorkflowRegistry(os.path.join(self.tmp.name,"quality.sqlite"))
        definition=WorkflowDefinition("quality.test","1.0","OPEN",("OPEN",),())
        self.registry.register_definition(definition,"2026-01-01T00:00:00Z")
        self.registry.create_instance("wf","quality.test","1.0","scope","creator","2026-01-01T00:00:00Z")
        self.ledger=ReviewQualityLedger(self.registry)
    def tearDown(self):
        self.tmp.cleanup()
    def test_observations_are_persisted_and_summarized(self):
        self.ledger.record_observation("wf","event:1","2026-01-01T00:01:00Z",obs())
        result=self.ledger.summarize("wf","r1","domain:law","rubric:1")
        self.assertEqual(1,result["observation_count"])
        self.assertTrue(self.registry.verify_event_chain("wf"))
    def test_duplicate_observation_ref_rejected(self):
        self.ledger.record_observation("wf","event:1","2026-01-01T00:01:00Z",obs())
        with self.assertRaises(Exception):
            self.ledger.record_observation("wf","event:2","2026-01-01T00:02:00Z",obs())

if __name__=="__main__": unittest.main()

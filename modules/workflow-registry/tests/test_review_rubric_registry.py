import os,tempfile,unittest
from review_rubric_registry import ReviewRubricRegistry,RubricRegistryError,calculate_pairwise_agreement
NOW="2026-01-01T12:00:00Z"
CRITERIA=[{"criterion_ref":"scope","description":"Evaluate declared scope","response_type":"CATEGORICAL","applicability":{"when":"scope is present","otherwise":"INDETERMINATE"}}]
class RubricRegistryTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.r=ReviewRubricRegistry(os.path.join(self.tmp.name,"rubrics.sqlite"))
  self.r.register_rubric_version("rubric:alpha","1.0","domain:research","Research review",CRITERIA,"author",NOW,("source:policy",))
 def tearDown(self): self.tmp.cleanup()
 def add_case(self):
  return self.r.register_benchmark_case("case:alpha@1","rubric:alpha","1.0","domain:research","1",
   {"prompt":"Synthetic sample","materials":["artifact:sample"]},
   {"scope":{"reference_position":"IN_SCOPE","applicability":"APPLICABLE"}},
   ("rationale:1",),("evidence:1",),("Synthetic and narrow; not universal.",),"author",NOW)
 def test_rubric_is_versioned_and_immutable(self):
  with self.assertRaises(RubricRegistryError):
   self.r.register_rubric_version("rubric:alpha","1.0","domain:research","Changed",CRITERIA,"author",NOW)
  self.assertEqual("DRAFT",self.r.get_rubric("rubric:alpha","1.0")["status"])
 def test_approval_requires_independent_actor(self):
  with self.assertRaises(RubricRegistryError): self.r.approve_rubric("approve1","rubric:alpha@1.0","author",NOW,"review:1")
  self.r.approve_rubric("approve1","rubric:alpha@1.0","approver",NOW,"review:1")
  self.assertEqual("APPROVED",self.r.get_rubric("rubric:alpha","1.0")["status"])
 def test_new_version_is_separate(self):
  result=self.r.register_rubric_version("rubric:alpha","1.1","domain:research","Research review revised",CRITERIA,"author",NOW)
  self.assertEqual("rubric:alpha@1.1",result["record_ref"])
 def test_benchmark_reference_is_hidden_by_default(self):
  self.add_case()
  self.assertNotIn("reference_answers",self.r.get_benchmark_case("case:alpha@1")["payload"])
  self.assertIn("reference_answers",self.r.get_benchmark_case("case:alpha@1",True)["payload"])
 def test_benchmark_requires_existing_rubric_and_criterion(self):
  with self.assertRaises(RubricRegistryError):
   self.r.register_benchmark_case("case:x","missing","1","domain:research","1",{"p":1},{"scope":{"reference_position":"YES","applicability":"APPLICABLE"}},("r",),("e",),("limitation",),"author",NOW)
 def test_benchmark_approval_and_immutable_case_ref(self):
  self.add_case(); self.r.approve_benchmark_case("approve-case","case:alpha@1","assessor",NOW,"benchmark-check:1")
  self.assertEqual("APPROVED",self.r.get_benchmark_case("case:alpha@1")["status"])
  with self.assertRaises(RubricRegistryError): self.add_case()
 def test_hash_chains_verify(self):
  self.add_case(); self.r.approve_rubric("approve","rubric:alpha@1.0","approver",NOW,"review:1")
  self.assertTrue(self.r.verify_integrity()["valid"])
 def test_payload_tampering_is_detected(self):
  self.add_case()
  with self.r._connect() as db:
   db.execute("UPDATE rubric_records SET payload_json=? WHERE record_ref=?",
     ('{"tampered":true}',"rubric:alpha@1.0"))
  result=self.r.verify_integrity()
  self.assertFalse(result["valid"])
  self.assertEqual("CONTENT_HASH_MISMATCH",result["reason"])
 def test_unapproved_rubric_cannot_be_retired(self):
  with self.assertRaises(RubricRegistryError):
   self.r.retire_rubric("retire","rubric:alpha@1.0","reviewer",NOW,"reason:1")
 def test_criterion_applicability_must_be_explicit(self):
  with self.assertRaises(RubricRegistryError):
   self.r.register_rubric_version("rubric:bad","1","d","Bad",[{"criterion_ref":"x","description":"x","response_type":"BOOLEAN","applicability":{}}],"a",NOW)
class AgreementStatisticsTests(unittest.TestCase):
 def test_pairwise_raw_agreement_and_kappa(self):
  a={"case1|criterion1":"YES","case2|criterion1":"NO","case3|criterion1":"YES","case4|criterion1":"NO"}
  b={"case1|criterion1":"YES","case2|criterion1":"NO","case3|criterion1":"NO","case4|criterion1":"NO"}
  result=calculate_pairwise_agreement(a,b)
  self.assertEqual(4,result["sample_size"])
  self.assertEqual(0.75,result["raw_agreement"])
  self.assertIsNotNone(result["cohens_kappa"])
  self.assertEqual("DESCRIPTIVE_ONLY",result["interpretation"])
 def test_unknown_and_unassessed_not_scored_as_no(self):
  result=calculate_pairwise_agreement({"x":"UNKNOWN","y":"YES"},{"x":"NO","y":"YES"})
  self.assertEqual(1,result["sample_size"])
  self.assertEqual(1,result["excluded_pair_count"])
  self.assertEqual(1.0,result["raw_agreement"])
 def test_mismatched_case_sets_rejected(self):
  with self.assertRaises(RubricRegistryError):
   calculate_pairwise_agreement({"case1":"YES"},{"case2":"YES"})
 def test_all_unknown_returns_insufficient(self):
  result=calculate_pairwise_agreement({"x":"UNKNOWN"},{"x":"INCONCLUSIVE"})
  self.assertIsNone(result["cohens_kappa"])
  self.assertEqual("INSUFFICIENT_COMPARABLE_RATINGS",result["interpretation"])

if __name__=="__main__": unittest.main()

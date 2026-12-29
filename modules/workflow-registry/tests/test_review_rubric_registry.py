import os,tempfile,unittest
from review_rubric_registry import ReviewRubricRegistry,RubricRegistryError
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
 def test_criterion_applicability_must_be_explicit(self):
  with self.assertRaises(RubricRegistryError):
   self.r.register_rubric_version("rubric:bad","1","d","Bad",[{"criterion_ref":"x","description":"x","response_type":"BOOLEAN","applicability":{}}],"a",NOW)
if __name__=="__main__": unittest.main()

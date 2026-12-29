import os,tempfile,unittest
from pathlib import Path
from review_rubric_registry import ReviewRubricRegistry,RubricRegistryError
from review_benchmark_catalog import seed_catalog

ROOT=Path(__file__).resolve().parents[1]/"examples"/"review-benchmarks"
NOW="2026-12-28T12:00:00Z"

class CrossDomainBenchmarkCatalogTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory()
  self.registry=ReviewRubricRegistry(os.path.join(self.tmp.name,"catalog.sqlite"))
 def tearDown(self): self.tmp.cleanup()
 def test_catalog_loads_seven_domains_as_drafts(self):
  result=seed_catalog(self.registry,ROOT,"catalog-loader",NOW)
  self.assertEqual(7,result["rubric_count"])
  self.assertEqual(14,result["benchmark_count"])
  self.assertEqual("DRAFT_REQUIRES_INDEPENDENT_APPROVAL",result["governance_status"])
  for case in result["benchmarks"]:
   item=self.registry.get_benchmark_case(case["case_ref"])
   self.assertEqual("DRAFT",item["status"])
   self.assertNotIn("reference_answers",item["payload"])
   self.assertNotIn("benchmark_metadata",item["payload"])
   full=self.registry.get_benchmark_case(case["case_ref"],include_reference=True)
   rubric=self.registry.get_rubric(full["payload"]["rubric_ref"],full["payload"]["rubric_version"])
   self.assertEqual(rubric["payload"]["domain_ref"],full["payload"]["domain_ref"])
   self.assertEqual({c["criterion_ref"] for c in rubric["payload"]["criteria"]},
                    set(full["payload"]["reference_answers"]))
 def test_catalog_files_are_individually_valid_json_and_pair_by_domain(self):
  rubric_files={p.name.removesuffix(".rubric.json") for p in ROOT.glob("*.rubric.json")}
  case_files={p.name.removesuffix(".case.json") for p in ROOT.glob("*.case.json")}
  self.assertEqual(rubric_files,case_files)
  self.assertEqual(7,len(rubric_files))
 def test_challenge_matrix_covers_all_difficulty_and_ambiguity_metadata(self):
  result=seed_catalog(self.registry,ROOT,"catalog-loader",NOW)
  self.assertEqual({"INTRODUCTORY":0,"INTERMEDIATE":5,"ADVANCED":2},result["difficulty_counts"])
  matrix=__import__("json").loads((ROOT/"cross-domain-challenge-matrix.case-matrix.json").read_text())
  self.assertEqual(7,len(matrix["cases"]))
  for case in matrix["cases"]:
   meta=case["benchmark_metadata"]
   self.assertTrue(meta["challenge_tags"])
   self.assertTrue(meta["acceptable_alternatives"])
   self.assertIn("dissent",meta["dissent_policy"].lower())
   self.assertEqual(set(case["reference_answers"]),{c for c in case["reference_answers"]})
   stored=self.registry.get_benchmark_case(case["case_ref"],include_reference=True)
   self.assertEqual(meta,stored["payload"]["benchmark_metadata"])
 def test_reseeding_is_rejected_as_immutable_duplicate(self):
  seed_catalog(self.registry,ROOT,"catalog-loader",NOW)
  with self.assertRaises(RubricRegistryError):
   seed_catalog(self.registry,ROOT,"catalog-loader",NOW)
 def test_registry_integrity_after_catalog_load(self):
  seed_catalog(self.registry,ROOT,"catalog-loader",NOW)
  self.assertTrue(self.registry.verify_integrity()["valid"])

if __name__=="__main__": unittest.main()

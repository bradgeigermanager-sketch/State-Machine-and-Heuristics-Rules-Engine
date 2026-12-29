import json,tempfile,unittest
from pathlib import Path
from review_benchmark_coverage import build_coverage_report,BenchmarkCoverageError

ROOT=Path(__file__).resolve().parents[1]/"examples"/"review-benchmarks"


class ReviewBenchmarkCoverageTests(unittest.TestCase):
 def test_coverage_report_counts_cases_difficulty_and_criteria(self):
  report=build_coverage_report(ROOT)
  self.assertEqual(14,report["case_count"])
  self.assertEqual({"INTRODUCTORY":7,"INTERMEDIATE":5,"ADVANCED":2},report["difficulty_counts"])
  self.assertEqual(7,len(report["domains"]))
  for domain in report["domains"]:
   self.assertEqual(2,domain["case_count"])
   self.assertEqual({2},set(domain["criterion_case_counts"].values()))
   self.assertEqual({"SEED_COVERED"},set(domain["criterion_status"].values()))
  self.assertFalse(report["is_validation"])
  self.assertFalse(report["is_competence_measure"])

 def test_evidence_state_coverage_is_based_on_explicit_case_tags(self):
  report=build_coverage_report(ROOT)
  states={item["state"]:item for item in report["evidence_states"]}
  self.assertEqual((1,"PARTIAL"),(states["UNKNOWN"]["case_count"],states["UNKNOWN"]["status"]))
  self.assertEqual((3,"SEED_COVERED"),(states["CONFLICTING"]["case_count"],states["CONFLICTING"]["status"]))
  self.assertEqual((1,"PARTIAL"),(states["UNAVAILABLE"]["case_count"],states["UNAVAILABLE"]["status"]))
  self.assertEqual((1,"PARTIAL"),(states["NOT_ASSESSED"]["case_count"],states["NOT_ASSESSED"]["status"]))
  self.assertEqual((0,"NOT_COVERED"),(states["NOT_APPLICABLE"]["case_count"],states["NOT_APPLICABLE"]["status"]))
  self.assertEqual((0,"NOT_COVERED"),(states["INCONCLUSIVE"]["case_count"],states["INCONCLUSIVE"]["status"]))

 def test_generic_states_to_test_metadata_does_not_count_as_scenario_coverage(self):
  report=build_coverage_report(ROOT)
  states={item["state"]:item for item in report["evidence_states"]}
  self.assertEqual(0,states["NOT_APPLICABLE"]["case_count"])
  self.assertEqual(0,states["INCONCLUSIVE"]["case_count"])

 def test_report_surfaces_gaps_instead_of_averaging_them_away(self):
  report=build_coverage_report(ROOT)
  self.assertTrue(any(gap=="STATE:NOT_APPLICABLE:NOT_COVERED" for gap in report["gaps"]))
  self.assertTrue(any(gap=="STATE:INCONCLUSIVE:NOT_COVERED" for gap in report["gaps"]))


if __name__=="__main__": unittest.main()

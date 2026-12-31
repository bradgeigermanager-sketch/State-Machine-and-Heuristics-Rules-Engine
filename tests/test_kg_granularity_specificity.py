import unittest
from rdflib import Graph, Namespace

KG = Namespace("https://example.org/kg/")
EX = Namespace("https://example.org/kg/example/")
GRAPH = "modules/owl-turtle-shacl-kg-linkage/example-graph.ttl"

class GranularitySpecificityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = Graph().parse(GRAPH, format="turtle")

    def test_same_profile_has_purpose_specific_outcomes(self):
        rough = EX["assessment-rough-inventory"]
        calibration = EX["assessment-calibration"]
        self.assertEqual(str(self.graph.value(rough, KG.fitOutcome)), "within_tolerance")
        self.assertEqual(str(self.graph.value(calibration, KG.fitOutcome)), "too_coarse")
        self.assertEqual(
            self.graph.value(rough, KG.assessesGranularity),
            self.graph.value(calibration, KG.assessesGranularity),
        )

    def test_assessments_declare_requirements_and_tolerance(self):
        for assessment in (EX["assessment-rough-inventory"], EX["assessment-calibration"]):
            self.assertIsNotNone(self.graph.value(assessment, KG.hasSpecificityRequirement))
            self.assertIsNotNone(self.graph.value(assessment, KG.usesTolerancePolicy))
            self.assertIsNotNone(self.graph.value(assessment, KG.fitPurpose))
            self.assertIsNotNone(self.graph.value(assessment, KG.fitLimitation))
            self.assertIsNotNone(self.graph.value(assessment, KG.assessmentEvidence))

    def test_profiles_preserve_resolution_and_aggregation_loss(self):
        profile = EX["profile-rounded-whole"]
        self.assertEqual(str(self.graph.value(profile, KG.granularityLevel)), "rounded_to_nearest_whole_unit")
        self.assertIsNotNone(self.graph.value(profile, KG.granularityUncertainty))
        self.assertIsNotNone(self.graph.value(profile, KG.aggregationMethod))
        self.assertIsNotNone(self.graph.value(profile, KG.aggregationLoss))

    def test_granularity_dimensions_are_explicit(self):
        dimensions = list(self.graph.subjects(KG.specificityDimension, None))
        self.assertIn(EX["dimension-numeric"], dimensions)
        self.assertEqual(str(self.graph.value(EX["dimension-numeric"], KG.specificityDimension)), "numeric")

if __name__ == "__main__":
    unittest.main()

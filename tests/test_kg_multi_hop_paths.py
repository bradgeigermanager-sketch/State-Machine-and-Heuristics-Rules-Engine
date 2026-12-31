import unittest
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF

KG = Namespace("https://example.org/kg/")
EX = Namespace("https://example.org/kg/example/")
GRAPH = "modules/owl-turtle-shacl-kg-linkage/example-graph.ttl"

class MultiHopPathSemanticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = Graph().parse(GRAPH, format="turtle")

    def test_three_hop_path_preserves_ordered_assertions(self):
        path = EX["path-002"]
        steps = list(self.graph.objects(path, KG.hasPathStep))
        self.assertEqual(len(steps), 3)
        indexes = sorted(int(self.graph.value(step, KG.stepIndex)) for step in steps)
        self.assertEqual(indexes, [1, 2, 3])
        self.assertEqual(int(self.graph.value(path, KG.pathHopCount)), 3)
        for step in steps:
            self.assertIsNotNone(self.graph.value(step, KG.stepAssertion))
            self.assertIsNotNone(self.graph.value(step, KG.stepSourceLineage))

    def test_reachability_does_not_create_direct_endpoint_assertion(self):
        start = self.graph.value(EX["path-002"], KG.pathStart)
        end = self.graph.value(EX["path-002"], KG.pathEnd)
        direct = [
            claim for claim in self.graph.subjects(KG.subject, start)
            if (claim, KG.object, end) in self.graph
        ]
        self.assertEqual(direct, [])
        evaluation = EX["path-evaluation-002"]
        self.assertEqual(
            str(self.graph.value(evaluation, KG.relationshipSupport)),
            "not_a_direct_relationship",
        )

    def test_independent_lineages_are_not_path_count(self):
        evaluation = EX["path-evaluation-002"]
        self.assertEqual(int(self.graph.value(evaluation, KG.independentLineageCount)), 3)
        steps = list(self.graph.objects(EX["path-002"], KG.hasPathStep))
        self.assertEqual(len(steps), 3)

    def test_path_search_boundary_is_explicit(self):
        run = EX["discovery-run-002"]
        self.assertIsNotNone(self.graph.value(run, KG.discoveryVersion))
        self.assertIsNotNone(self.graph.value(run, KG.discoveryScope))
        self.assertIsNotNone(self.graph.value(run, KG.searchTruncated))

if __name__ == "__main__":
    unittest.main()

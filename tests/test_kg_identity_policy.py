import unittest
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, OWL, XSD, DCTERMS
from pyshacl import validate

KG = Namespace("https://example.org/kg/")
EX = Namespace("https://example.org/test/")
SHAPES = "modules/owl-turtle-shacl-kg-linkage/shapes.ttl"

class IdentityGovernanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shapes = Graph().parse(SHAPES, format="turtle")

    def test_unreviewed_owl_same_as_fails(self):
        data = Graph()
        data.add((EX.recordA, OWL.sameAs, EX.recordB))
        conforms, _, report = validate(data, shacl_graph=self.shapes, inference="none")
        self.assertFalse(conforms)
        self.assertIn("confirmed_same IdentityAssertion", report)

    def test_evidence_backed_confirmed_identity_passes(self):
        data = Graph()
        data.add((EX.recordA, OWL.sameAs, EX.recordB))
        assertion = EX.identityAssertion
        evidence = EX.evidence
        source = EX.sourceRecord
        data.add((assertion, RDF.type, KG.IdentityAssertion))
        data.add((assertion, KG.comparedResource, EX.recordA))
        data.add((assertion, KG.comparedResource, EX.recordB))
        data.add((assertion, KG.identityStatus, Literal("confirmed_same")))
        data.add((assertion, KG.subject, EX.recordA))
        data.add((assertion, KG.predicate, URIRef("https://example.org/vocab/identityAssertion")))
        data.add((assertion, KG.object, EX.recordB))
        data.add((assertion, KG.scope, Literal("Identity within the cited registry and version.")))
        data.add((assertion, KG.claimStatus, Literal("supported")))
        data.add((assertion, KG.hasEvidence, evidence))
        data.add((assertion, KG.assessmentScope, Literal("Identity within the cited registry and version.")))
        data.add((assertion, KG.assessmentRationale, Literal("The authoritative registry documents the shared stable identifier.")))
        data.add((assertion, KG.assessedAt, Literal("2026-12-31T17:00:00Z", datatype=XSD.dateTime)))
        data.add((assertion, KG.assessmentEvidence, evidence))
        data.add((evidence, RDF.type, KG.EvidenceItem))
        data.add((evidence, KG.hasSourceRecord, source))
        data.add((evidence, KG.independenceStatus, Literal("independent")))
        data.add((source, RDF.type, KG.SourceRecord))
        data.add((source, DCTERMS.source, URIRef("https://data.example.org/registry/record")))
        data.add((source, KG.sourceLocator, Literal("Registry record R-001, stable identifier field")))
        data.add((source, DCTERMS.format, Literal("application/json")))
        conforms, _, report = validate(data, shacl_graph=self.shapes, inference="none")
        self.assertTrue(conforms, report)

if __name__ == "__main__":
    unittest.main()

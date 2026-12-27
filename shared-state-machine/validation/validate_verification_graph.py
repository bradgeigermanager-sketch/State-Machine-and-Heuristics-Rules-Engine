"""Validate the formal-test catalogue as RDF using OWL vocabulary and SHACL."""
from __future__ import annotations
import json
from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDF, URIRef
from rdflib.namespace import XSD
from pyshacl import validate

ROOT = Path(__file__).resolve().parents[1]
FV = ROOT / "formal-verification"
BASE = "https://bradgeigermanager-sketch.github.io/usms/verification#"
V = Namespace(BASE)

def catalogue_graph() -> Graph:
    catalogue = json.loads((FV / "test-catalogue.json").read_text(encoding="utf-8"))
    graph = Graph()
    graph.bind("usmsv", V)
    graph.bind("xsd", XSD)
    graph.add((URIRef(BASE + "catalogue"), RDF.type, V.TestCatalogue))
    categories = {}
    for item in catalogue["categories"]:
        node = URIRef(BASE + "category/" + item["id"])
        categories[item["id"]] = node
        graph.add((node, RDF.type, V.TestCategory))
    for item in catalogue["tests"]:
        node = URIRef(BASE + "test/" + item["id"])
        graph.add((node, RDF.type, V.VerificationTest))
        cls = {"implemented":V.ImplementedTest,"partially_implemented":V.PartialTest,
               "catalogue":V.PlannedTest,"planned":V.PlannedTest}[item["implementation_status"]]
        graph.add((node, RDF.type, cls))
        for prop, value in ((V.testId,item["id"]),(V.implementationStatus,item["implementation_status"]),
                            (V.expectedResult,item["expected_result"]),(V.verificationLayer,item["verification_layer"])):
            graph.add((node, prop, Literal(value)))
        graph.add((node, V.hasCategory, categories[item["category"]]))
        graph.add((URIRef(BASE + "catalogue"), V.hasTest, node))
    policy = json.loads((FV / "guardrails" / "verification-gate.json").read_text(encoding="utf-8"))
    for profile in policy["profiles"]:
        operation = URIRef(BASE + "operation/" + profile["id"])
        requirement = URIRef(BASE + "requirement/" + profile["id"])
        graph.add((operation, RDF.type, V.GuardedOperation))
        graph.add((requirement, RDF.type, V.VerificationRequirement))
        graph.add((operation, V.hasRequirement, requirement))
        graph.add((requirement, V.guardsOperation, operation))
        graph.add((requirement, V.failClosed, Literal(bool(profile["fail_closed"]))))
        graph.add((requirement, V.requiredForRelease, Literal(True)))
        for test_id in profile["required_test_ids"]:
            graph.add((requirement, V.requiresTest, URIRef(BASE + "test/" + test_id)))
    return graph

def main() -> int:
    ontology = Graph().parse(FV / "ontology" / "usms-verification.ttl", format="turtle")
    data = catalogue_graph()
    data += ontology
    shapes = Graph().parse(FV / "shapes" / "verification-shapes.ttl", format="turtle")
    conforms, _, report = validate(data_graph=data, shacl_graph=shapes, inference="owlrl",
                                   abort_on_first=False, allow_infos=False, allow_warnings=False)
    if not conforms:
        raise SystemExit(report)
    count = len(json.loads((FV / "test-catalogue.json").read_text())["tests"])
    print(f"RDF/SHACL validation passed for {len(data)} triples and {count} tests.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

"""Validate a captured verification report as an RDF graph using OWL RL and SHACL."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDF, URIRef
from rdflib.namespace import XSD
from pyshacl import validate

ROOT = Path(__file__).resolve().parents[1]
FV = ROOT / "formal-verification"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_verification_graph import catalogue_graph

BASE = "https://bradgeigermanager-sketch.github.io/usms/verification#"
V = Namespace(BASE)


def report_graph(report: dict) -> Graph:
    graph = Graph()
    graph.bind("usmsv", V)
    run_id = report.get("run_id")
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("report run_id is required")
    run = URIRef(BASE + "run/" + run_id)
    graph.add((run, RDF.type, V.VerificationRun))
    fields = (
        (V.machineVersion, report.get("machine_definition_version"), XSD.string),
        (V.catalogueVersion, report.get("catalogue_version"), XSD.string),
        (V.evaluatorVersion, report.get("evaluator_version"), XSD.string),
        (V.runIdentifier, run_id, XSD.string),
        (V.generatedAt, report.get("generated_at"), XSD.dateTime),
    )
    for predicate, value, datatype in fields:
        if value is not None:
            graph.add((run, predicate, Literal(value, datatype=datatype)))
    for index, record in enumerate(report.get("executions", [])):
        if not isinstance(record, dict):
            raise ValueError("execution records must be objects")
        test_id = record.get("test_id")
        if not isinstance(test_id, str) or not test_id:
            raise ValueError("each execution requires a test_id")
        execution = URIRef(BASE + "execution/" + run_id + "/" + str(index))
        evidence = URIRef(BASE + "evidence/" + run_id + "/" + str(index))
        test = URIRef(BASE + "test/" + test_id)
        graph.add((execution, RDF.type, V.TestExecution))
        graph.add((execution, V.executesTest, test))
        graph.add((execution, V.resultStatus, Literal(record.get("result", ""))))
        graph.add((execution, V.executionEvaluatorVersion,
                   Literal(record.get("evaluator_version", ""))))
        graph.add((execution, V.evidenceDigest,
                   Literal(record.get("evidence_sha256", ""))))
        size = record.get("evidence_size_bytes")
        if isinstance(size, int) and not isinstance(size, bool) and size >= 0:
            graph.add((execution, V.evidenceSizeBytes, Literal(size, datatype=XSD.nonNegativeInteger)))
        graph.add((execution, V.hasEvidence, evidence))
        graph.add((evidence, RDF.type, V.EvidenceArtifact))
        graph.add((run, V.hasExecution, execution))
    return graph


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    ontology = Graph().parse(FV / "ontology" / "usms-verification.ttl", format="turtle")
    shapes = Graph().parse(FV / "shapes" / "verification-shapes.ttl", format="turtle")
    data = catalogue_graph()
    data += ontology
    data += report_graph(report)
    conforms, _, validation_report = validate(
        data_graph=data, shacl_graph=shapes, inference="owlrl",
        abort_on_first=False, allow_infos=False, allow_warnings=False,
    )
    if not conforms:
        raise SystemExit(validation_report)
    print("Verification report RDF/SHACL validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

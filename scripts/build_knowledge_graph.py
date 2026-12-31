#!/usr/bin/env python3
"""Deterministic repository-to-RDF builder with evidence-backed claims."""
import argparse, hashlib, json, mimetypes, re, sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, RDF, SKOS, XSD, PROV
from jsonschema import Draft202012Validator, FormatChecker

KG = Namespace("https://example.org/kg/")
EX = Namespace("https://example.org/kg/generated/")
EXTS = {".md", ".rst", ".txt", ".json", ".yaml", ".yml", ".ttl", ".py"}
SKIP = {".git", ".venv", "venv", "__pycache__", "node_modules", "build", "dist", ".pytest_cache"}
HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
LINK = re.compile(r"!?(?:\[([^\]]*)\])\(([^)]+)\)")

def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()

def file_url(repo, revision, rel):
    return repo.rstrip("/") + "/blob/" + revision + "/" + "/".join(quote(p) for p in rel.split("/"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--repo-url", required=True)
    ap.add_argument("--revision", required=True)
    ap.add_argument("--mapping-file", default="knowledge-graph/mappings.json")
    ap.add_argument("--output-dir", default="build")
    ap.add_argument("--validate", action="store_true")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    output = root / args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    graph = Graph()
    graph.bind("kg", KG); graph.bind("ex", EX); graph.bind("prov", PROV)
    graph.bind("dcterms", DCTERMS); graph.bind("skos", SKOS); graph.bind("xsd", XSD)

    ontology = root / "modules/owl-turtle-shacl-kg-linkage/ontology.ttl"
    if ontology.exists():
        graph.parse(ontology, format="turtle")

    extraction = EX["extraction-" + args.revision[:12]]
    graph.add((extraction, RDF.type, PROV.Activity))
    graph.add((extraction, RDF.type, KG.ExtractionActivity))
    graph.add((extraction, PROV.startedAtTime, Literal(now, datatype=XSD.dateTime)))
    sources, warnings, ambiguous_links = {}, [], []
    heading_count = link_count = 0

    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in EXTS:
            continue
        rel = path.relative_to(root).as_posix()
        if any(part in SKIP for part in Path(rel).parts) or rel.startswith("knowledge-graph/generated/"):
            continue
        try:
            raw = path.read_bytes()
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            warnings.append("Skipped non-UTF-8 file: " + rel)
            continue
        key = hashlib.sha256(rel.encode()).hexdigest()[:20]
        source, version, record = EX["source-" + key], EX["version-" + key + "-" + digest(raw)[7:19]], EX["record-" + key]
        sources[rel] = {"source": source, "version": version, "record": record, "text": text}
        uri = URIRef(file_url(args.repo_url, args.revision, rel))
        graph.add((source, RDF.type, PROV.Entity))
        graph.add((source, DCTERMS.title, Literal(Path(rel).name)))
        graph.add((source, DCTERMS.identifier, Literal(rel)))
        graph.add((source, DCTERMS.source, uri))
        graph.add((version, RDF.type, KG.SourceVersion))
        graph.add((version, KG.contentHash, Literal(digest(raw))))
        graph.add((version, KG.retrievedAt, Literal(now, datatype=XSD.dateTime)))
        graph.add((version, PROV.wasDerivedFrom, source))
        graph.add((version, PROV.wasGeneratedBy, extraction))
        graph.add((record, RDF.type, KG.SourceRecord))
        graph.add((record, DCTERMS.source, uri))
        graph.add((record, KG.sourceLocator, Literal(rel + " (whole file)")))
        graph.add((record, DCTERMS.format, Literal(mimetypes.guess_type(rel)[0] or "text/plain")))
        graph.add((record, KG.hasSourceVersion, version))
        graph.add((record, PROV.wasDerivedFrom, source))
        graph.add((extraction, PROV.used, source))

        in_fence = False
        for line_no, line in enumerate(text.splitlines(), 1):
            if path.suffix.lower() not in {".md", ".rst"}:
                continue
            stripped = line.lstrip()
            if stripped.startswith("```") or stripped.startswith("~~~"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            match = HEADING.match(line)
            if match and match.group(1).strip():
                concept = EX["heading-" + hashlib.sha256((rel + ":" + str(line_no)).encode()).hexdigest()[:20]]
                graph.add((concept, RDF.type, SKOS.Concept))
                graph.add((concept, SKOS.prefLabel, Literal(match.group(1).strip())))
                graph.add((concept, DCTERMS.source, source))
                graph.add((concept, KG.sourceSelector, Literal(rel + "#L" + str(line_no))))
                graph.add((concept, PROV.wasGeneratedBy, extraction))
                heading_count += 1
            for label, target in LINK.findall(line):
                target = target.split("#", 1)[0].strip()
                if not target or re.match(r"^(https?:|mailto:|#)", target, re.I):
                    continue
                if target.startswith("<") or any(char.isspace() for char in target) or target in {"link", "path", "URL", "url", "**kwargs"}:
                    ambiguous_links.append(rel + ":" + str(line_no) + " -> " + target)
                    continue
                target_path = (path.parent / target).resolve()
                try:
                    target_rel = target_path.relative_to(root).as_posix()
                except ValueError:
                    warnings.append("Link escapes repository root: " + rel + ":" + str(line_no))
                    continue
                if not target_path.exists():
                    if "/" in target or "." in Path(target).name:
                        warnings.append("Broken path-like local link: " + rel + ":" + str(line_no) + " -> " + target)
                    else:
                        ambiguous_links.append(rel + ":" + str(line_no) + " -> " + target)
                    continue
                edge = EX["reference-" + hashlib.sha256((rel + ":" + str(line_no) + ":" + target).encode()).hexdigest()[:20]]
                evidence = EX["reference-evidence-" + hashlib.sha256((rel + ":" + str(line_no)).encode()).hexdigest()[:20]]
                graph.add((edge, RDF.type, KG.RelationshipAssertion))
                graph.add((edge, RDF.type, KG.Claim))
                graph.add((edge, KG.subject, source))
                graph.add((edge, KG.predicate, KG.references))
                graph.add((edge, KG.object, Literal(target_rel)))
                graph.add((edge, KG.scope, Literal("Navigation reference only; not factual support.")))
                graph.add((edge, KG.claimStatus, Literal("proposed")))
                graph.add((edge, KG.hasEvidence, evidence))
                graph.add((evidence, RDF.type, KG.EvidenceItem))
                graph.add((evidence, KG.hasSourceRecord, record))
                graph.add((evidence, KG.independenceStatus, Literal("unknown")))
                graph.add((evidence, KG.sourceSelector, Literal(rel + "#L" + str(line_no))))
                link_count += 1

    imports_path = root / "knowledge-graph/imports.json"
    imports = json.loads(imports_path.read_text(encoding="utf-8")) if imports_path.exists() else {"graphs": []}
    if not isinstance(imports.get("graphs"), list):
        raise ValueError("RDF import manifest must contain a graphs array.")
    imported_graph_count = imported_triple_count = 0
    for rel in imports["graphs"]:
        rel = Path(rel).as_posix()
        if rel not in sources:
            raise ValueError("RDF import references undiscovered source file: " + rel)
        imported = Graph().parse(root / rel, format="turtle")
        graph += imported
        snapshot = EX["imported-graph-" + hashlib.sha256(rel.encode()).hexdigest()[:20]]
        graph.add((snapshot, RDF.type, PROV.Entity))
        graph.add((snapshot, RDF.type, KG.ImportedGraphSnapshot))
        graph.add((snapshot, PROV.wasDerivedFrom, sources[rel]["source"]))
        graph.add((snapshot, PROV.wasGeneratedBy, extraction))
        graph.add((extraction, PROV.used, sources[rel]["source"]))
        imported_graph_count += 1
        imported_triple_count += len(imported)

    mapping_path = root / args.mapping_file
    mapping = json.loads(mapping_path.read_text(encoding="utf-8")) if mapping_path.exists() else {"version": "0", "mappings": []}
    schema_path = root / "modules/kg-auto-construction-sync/mappings.schema.json"
    if schema_path.exists():
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        errors = sorted(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(mapping), key=lambda error: list(error.path))
        if errors:
            raise ValueError("Mapping schema validation failed: " + "; ".join(error.message for error in errors))
    if not isinstance(mapping.get("mappings"), list):
        raise ValueError("Mapping file must contain a mappings array.")
    for item in mapping["mappings"]:
        claim = EX["claim-" + item["id"]]
        graph.add((claim, RDF.type, KG.Claim))
        graph.add((claim, KG.subject, URIRef(item["subject"])))
        graph.add((claim, KG.predicate, URIRef(item["predicate"])))
        graph.add((claim, KG.object, URIRef(item["object_iri"]) if item.get("object_iri") else Literal(item["object"])))
        graph.add((claim, KG.scope, Literal(item["scope"])))
        graph.add((claim, KG.claimStatus, Literal(item.get("status", "proposed"))))
        for i, evidence in enumerate(item["evidence"]):
            rel = Path(evidence["path"]).as_posix()
            if rel not in sources:
                raise ValueError("Mapping " + item["id"] + " references undiscovered source: " + rel)
            lines = sources[rel]["text"].splitlines()
            start, end = evidence["start_line"], evidence["end_line"]
            if end < start or end > len(lines):
                raise ValueError("Invalid evidence line range for " + item["id"] + ": " + rel)
            ev = EX["evidence-" + item["id"] + "-" + str(i + 1)]
            graph.add((ev, RDF.type, KG.EvidenceItem))
            graph.add((ev, KG.hasSourceRecord, sources[rel]["record"]))
            graph.add((ev, KG.independenceStatus, Literal(evidence["independence"])))
            graph.add((ev, KG.sourceSelector, Literal(rel + "#L" + str(start) + "-L" + str(end))))
            predicate = {"supports": KG.supports, "contradicts": KG.contradicts, "qualifies": KG.qualifies}[evidence["role"]]
            graph.add((ev, predicate, claim))
            graph.add((claim, KG.hasEvidence, ev))

    ttl = output / "knowledge-graph.ttl"
    graph.serialize(destination=str(ttl), format="turtle")
    summary = {"revision": args.revision, "generated_at": now, "source_file_count": len(sources),
               "heading_candidate_count": heading_count, "local_reference_count": link_count,
               "curated_claim_count": len(mapping["mappings"]), "imported_graph_count": imported_graph_count,\n               "imported_triple_count": imported_triple_count, "triple_count": len(graph),
               "warnings": warnings, "broken_link_count": len(warnings),
               "ambiguous_link_candidates": ambiguous_links, "ambiguous_link_count": len(ambiguous_links), "graph_file": ttl.name,
               "policy": "Headings and links are candidates/navigation only; factual claims require curated mappings and precise evidence."}
    (output / "knowledge-graph-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    if args.validate:
        from pyshacl import validate
        shapes_path = root / "modules/owl-turtle-shacl-kg-linkage/shapes.ttl"
        shapes = Graph().parse(shapes_path, format="turtle")
        conforms, report, report_text = validate(graph, shacl_graph=shapes, inference="none", abort_on_first=False)
        (output / "knowledge-graph-validation.json").write_text(json.dumps({
            "conforms": bool(conforms), "revision": args.revision, "generated_at": now,
            "validator": "pySHACL", "shapes_file": str(shapes_path.relative_to(root)),
            "data_graph": ttl.name, "report_turtle": report.serialize(format="turtle"),
            "report_text": report_text}, indent=2) + "\n", encoding="utf-8")
        print(report_text)
        if not conforms:
            return 2
    print(json.dumps(summary, indent=2))
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print("ERROR: " + str(error), file=sys.stderr)
        raise SystemExit(1)

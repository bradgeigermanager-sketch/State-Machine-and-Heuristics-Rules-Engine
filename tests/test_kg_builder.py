import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_knowledge_graph.py"

class BuilderTests(unittest.TestCase):
    def setup_root(self, root):
        (root / "modules/owl-turtle-shacl-kg-linkage").mkdir(parents=True)
        (root / "modules/owl-turtle-shacl-kg-linkage/ontology.ttl").write_text(
            '@prefix owl: <http://www.w3.org/2002/07/owl#> . <https://example.org/kg/ontology> a owl:Ontology .',
            encoding="utf-8")
        (root / "docs").mkdir()
        (root / "docs/a.md").write_text("# Concept A\n\nSee [B](b.md) and [placeholder](link).\n", encoding="utf-8")
        (root / "docs/b.md").write_text("# Concept B\n", encoding="utf-8")
        (root / "knowledge-graph").mkdir()
        (root / "knowledge-graph/mappings.json").write_text(
            json.dumps({"version":"1","mappings":[]}), encoding="utf-8")

    def run_builder(self, root):
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root),
            "--repo-url", "https://github.com/example/repo", "--revision", "abc123"],
            capture_output=True, text=True)

    def test_builds_candidate_concepts_without_asserting_facts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.setup_root(root)
            result = self.run_builder(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            ttl = (root / "build/knowledge-graph.ttl").read_text(encoding="utf-8")
            self.assertIn("Concept A", ttl)
            self.assertIn("Concept B", ttl)
            self.assertIn("Navigation reference only", ttl)
            summary = json.loads((root / "build/knowledge-graph-summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["ambiguous_link_count"], 1)
            self.assertEqual(summary["broken_link_count"], 0)


    def test_imports_only_allowlisted_turtle_graphs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.setup_root(root)
            sample = root / "docs/sample.ttl"
            sample.write_text('@prefix ex: <https://example.org/test/> . ex:s ex:label "Imported Example" .', encoding="utf-8")
            (root / "knowledge-graph/imports.json").write_text(
                json.dumps({"version":"1","graphs":["docs/sample.ttl"]}), encoding="utf-8")
            result = self.run_builder(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            ttl = (root / "build/knowledge-graph.ttl").read_text(encoding="utf-8")
            self.assertIn("Imported Example", ttl)
            summary = json.loads((root / "build/knowledge-graph-summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["imported_graph_count"], 1)
            self.assertEqual(summary["imported_triple_count"], 1)

    def test_rejects_mapping_with_missing_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.setup_root(root)
            mapping = {"version":"1","mappings":[{
                "id":"claim1","subject":"https://example.org/s","predicate":"https://example.org/p",
                "object":"value","scope":"test scope","evidence":[{"path":"missing.md","start_line":1,
                "end_line":1,"role":"supports","independence":"unknown"}]}]}
            (root / "knowledge-graph/mappings.json").write_text(json.dumps(mapping), encoding="utf-8")
            result = self.run_builder(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("undiscovered source", result.stderr)

if __name__ == "__main__":
    unittest.main()

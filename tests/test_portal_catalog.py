import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.build_portal_catalog import build_catalog


class PortalCatalogTests(unittest.TestCase):
    def test_commit_pinned_categorized_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "workflow-generator/templates"
            folder.mkdir(parents=True)
            (folder / "workflow.yaml").write_text("name: example\n", encoding="utf-8")
            data = build_catalog(root, "owner/repo", "a" * 40)
            self.assertEqual(data["resource_count"], 1)
            item = data["items"][0]
            self.assertEqual(item["category"], "Workflow templates")
            self.assertIn("/" + "a" * 40 + "/workflow-generator/templates/workflow.yaml", item["source_url"])
            self.assertEqual(data["schema_version"], 2)

    def test_absent_collections_are_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = build_catalog(Path(tmp), "owner/repo", "b" * 40)
            self.assertEqual(data["items"], [])
            self.assertEqual(data["relationships"], [])

    def test_invalid_sha_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                build_catalog(Path(tmp), "owner/repo", "invalid")

    def test_schema_summary_and_required_properties(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "workflow-generator/schemas"
            folder.mkdir(parents=True)
            (folder / "sample.schema.json").write_text(json.dumps({
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "title": "Sample",
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Stable name"},
                    "count": {"type": "integer"},
                },
                "required": ["name"],
            }), encoding="utf-8")
            item = build_catalog(root, "owner/repo", "c" * 40)["items"][0]
            summary = item["schema_summary"]
            self.assertEqual(summary["property_count"], 2)
            self.assertTrue(summary["properties"][0]["required"])

    def test_relationships_only_include_existing_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "workflow-generator/schemas/elements"
            folder.mkdir(parents=True)
            (folder / "base.schema.json").write_text('{"type":"object"}', encoding="utf-8")
            (folder / "child.schema.json").write_text(json.dumps({
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "$ref": "base.schema.json"
            }), encoding="utf-8")
            (folder / "notes.md").write_text("See workflow-generator/schemas/elements/base.schema.json and workflow-generator/missing.json.", encoding="utf-8")
            data = build_catalog(root, "owner/repo", "d" * 40)
            edges = {(edge["source_path"], edge["target_path"]) for edge in data["relationships"]}
            self.assertIn(("workflow-generator/schemas/elements/child.schema.json", "workflow-generator/schemas/elements/base.schema.json"), edges)
            self.assertIn(("workflow-generator/schemas/elements/notes.md", "workflow-generator/schemas/elements/base.schema.json"), edges)
            self.assertEqual(len(edges), 2)

    def test_cli_writes_valid_newline_terminated_json(self):
        project = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "catalog.json"
            subprocess.run([
                sys.executable,
                str(project / "scripts" / "build_portal_catalog.py"),
                "--root", str(project),
                "--repository", "bradgeigermanager-sketch/State-Machine-and-Heuristics-Rules-Engine",
                "--commit", "e" * 40,
                "--output", str(output),
            ], check=True, capture_output=True, text=True)
            raw = output.read_text(encoding="utf-8")
            self.assertTrue(raw.endswith("\n"))
            data = json.loads(raw)
            self.assertEqual(data["resource_count"], len(data["items"]))
            self.assertEqual(data["relationship_count"], len(data["relationships"]))


if __name__ == "__main__":
    unittest.main()

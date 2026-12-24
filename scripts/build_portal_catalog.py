#!/usr/bin/env python3
"""Build a deterministic, commit-pinned catalogue and evidence-backed resource graph."""
import argparse
import json
import re
import posixpath
from pathlib import Path

COLLECTIONS = {
    "Workflow templates": "workflow-generator/templates",
    "Workflow examples": "workflow-generator/examples",
    "Procedure specifications": "workflow-generator/specifications",
    "JSON schemas": "workflow-generator/schemas",
    "Ontology and element models": "workflow-generator/ontology",
}
TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".json", ".txt", ".csv", ".py"}
PATH_TOKEN = re.compile(r"(?<![A-Za-z0-9_.-])(workflow-generator/[A-Za-z0-9_./-]+)")
SCHEMA_KEYS = ("$defs", "definitions", "properties", "allOf", "anyOf", "oneOf", "$ref")


def _schema_summary(path: Path) -> dict | None:
    if path.suffix.lower() != ".json":
        return None
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(value, dict) or not any(key in value for key in SCHEMA_KEYS):
        return None
    properties = value.get("properties", {})
    required = value.get("required", [])
    return {
        "title": value.get("title", path.stem),
        "description": value.get("description", ""),
        "type": value.get("type", "object"),
        "draft": value.get("$schema", ""),
        "property_count": len(properties) if isinstance(properties, dict) else 0,
        "properties": [
            {
                "name": name,
                "type": spec.get("type", "unspecified") if isinstance(spec, dict) else "unspecified",
                "description": spec.get("description", "") if isinstance(spec, dict) else "",
                "required": name in required if isinstance(required, list) else False,
                "reference": spec.get("$ref", "") if isinstance(spec, dict) else "",
            }
            for name, spec in (properties.items() if isinstance(properties, dict) else [])
        ],
    }


def _json_refs(value, found: set[str]) -> None:
    if isinstance(value, dict):
        ref = value.get("$ref")
        if isinstance(ref, str) and not ref.startswith("#"):
            found.add(ref.split("#", 1)[0])
        for child in value.values():
            _json_refs(child, found)
    elif isinstance(value, list):
        for child in value:
            _json_refs(child, found)


def build_catalog(root: Path, repository: str, commit: str) -> dict:
    if not repository or not re.fullmatch(r"[^/\\s]+/[^/\\s]+", repository):
        raise ValueError("repository must be owner/name")
    if not re.fullmatch(r"[0-9a-fA-F]{40,64}", commit or ""):
        raise ValueError("commit must be a 40- or 64-character hexadecimal Git SHA")

    discovered = []
    for category, relative in COLLECTIONS.items():
        folder = root / relative
        if not folder.is_dir():
            continue
        for path in sorted(folder.rglob("*")):
            if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
                rel = path.relative_to(root).as_posix()
                discovered.append((category, path, rel))

    known_paths = {rel for _, _, rel in discovered}
    items = []
    relationships = []
    for category, path, rel in discovered:
        item = {
            "name": path.name,
            "path": rel,
            "category": category,
            "extension": path.suffix.lower().lstrip("."),
            "size_bytes": path.stat().st_size,
            "source_url": f"https://raw.githubusercontent.com/{repository}/{commit}/{rel}",
            "github_url": f"https://github.com/{repository}/blob/{commit}/{rel}",
        }
        schema = _schema_summary(path)
        if schema is not None:
            item["schema_summary"] = schema

        text = path.read_text(encoding="utf-8", errors="replace")
        candidates = set(PATH_TOKEN.findall(text))
        if path.suffix.lower() == ".json":
            try:
                _json_refs(json.loads(text), candidates)
            except json.JSONDecodeError:
                pass
        for target in sorted(candidates):
            normalized = posixpath.normpath((Path(rel).parent / target).as_posix()) if not target.startswith("workflow-generator/") else target
            if "://" not in target and normalized in known_paths and normalized != rel:
                relationships.append({
                    "source_path": rel,
                    "target_path": normalized,
                    "relation_type": "references",
                    "evidence": "explicit repository path or JSON Schema $ref",
                })
        items.append(item)

    items.sort(key=lambda x: (x["category"].casefold(), x["path"].casefold()))
    relationships.sort(key=lambda x: (x["source_path"], x["target_path"], x["relation_type"]))
    return {
        "schema_version": 2,
        "repository": repository,
        "commit": commit,
        "resource_count": len(items),
        "relationship_count": len(relationships),
        "collections": list(COLLECTIONS),
        "items": items,
        "relationships": relationships,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--repository", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    data = build_catalog(args.root.resolve(), args.repository, args.commit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    print(f"Wrote {data['resource_count']} resources and {data['relationship_count']} relationships to {args.output}")


if __name__ == "__main__":
    main()

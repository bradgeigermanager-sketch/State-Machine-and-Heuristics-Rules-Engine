"""Command-line entry point for the reference workflow generator."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .generator import build_definition
from .requirements import load_source, normalize_requirements
from .simulator import enumerate_paths
from .tracker import tracker_projection
from .validator import validate_definition


def _read_json(path: str) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _write(value: Any, path: str | None) -> None:
    rendered = json.dumps(value, indent=2, ensure_ascii=False) + chr(10)
    if path:
        Path(path).write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)


def main() -> int:
    parser = argparse.ArgumentParser(prog="workflow-generator")
    sub = parser.add_subparsers(dest="command", required=True)
    intake = sub.add_parser("intake", help="Normalize a text source into a requirements register.")
    intake.add_argument("source")
    intake.add_argument("-o", "--output")
    intake.add_argument("--generation-id", default="GEN-LOCAL")
    generate = sub.add_parser("generate", help="Generate a draft definition from a requirements register.")
    generate.add_argument("register")
    generate.add_argument("-o", "--output")
    generate.add_argument("--name")
    generate.add_argument("--domain", default="unspecified")
    validate = sub.add_parser("validate", help="Run baseline structural validation.")
    validate.add_argument("definition")
    validate.add_argument("-o", "--output")
    simulate = sub.add_parser("simulate", help="Enumerate graph paths without executing conditions.")
    simulate.add_argument("definition")
    simulate.add_argument("--max-paths", type=int, default=100)
    simulate.add_argument("--max-depth", type=int, default=100)
    simulate.add_argument("-o", "--output")
    tracker = sub.add_parser("tracker", help="Generate a read-only tracker projection.")
    tracker.add_argument("definition")
    tracker.add_argument("-o", "--output")
    args = parser.parse_args()

    if args.command == "intake":
        source, digest = load_source(args.source)
        result = normalize_requirements(source, source_ref=args.source, generation_id=args.generation_id)
        result["source"]["sha256"] = digest
        _write(result, args.output)
        return 0
    if args.command == "generate":
        _write(build_definition(_read_json(args.register), name=args.name, domain=args.domain), args.output)
        return 0
    if args.command == "validate":
        result = validate_definition(_read_json(args.definition))
        _write(result, args.output)
        return 1 if result["overall"] == "FAIL" else 0
    if args.command == "simulate":
        _write(enumerate_paths(_read_json(args.definition), max_paths=args.max_paths, max_depth=args.max_depth), args.output)
        return 0
    if args.command == "tracker":
        _write(tracker_projection(_read_json(args.definition)), args.output)
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

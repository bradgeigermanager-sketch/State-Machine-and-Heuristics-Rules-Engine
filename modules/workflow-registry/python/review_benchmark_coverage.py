"""Descriptive coverage analysis for the synthetic review benchmark catalog.

Coverage means only that a declared criterion/state appears in case metadata.
It is not evidence of benchmark validity, representative sampling, or competence.
"""
from __future__ import annotations
import json
from pathlib import Path


class BenchmarkCoverageError(ValueError):
    pass


def _load_cases(root: Path) -> list[dict]:
    cases = [json.loads(p.read_text(encoding="utf-8"))
             for p in sorted(root.glob("*.case.json"))]
    for path in sorted(root.glob("*.case-matrix.json")):
        matrix = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(matrix, dict) or not isinstance(matrix.get("cases"), list):
            raise BenchmarkCoverageError(f"{path.name} must contain a cases array")
        cases.extend(matrix["cases"])
    refs = [case.get("case_ref") for case in cases]
    if None in refs or len(refs) != len(set(refs)):
        raise BenchmarkCoverageError("case references must be present and unique")
    return cases


def build_coverage_report(examples_dir, coverage_spec_path=None) -> dict:
    root = Path(examples_dir)
    spec_path = Path(coverage_spec_path) if coverage_spec_path else root / "coverage-matrix.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    cases = _load_cases(root)
    rubrics = {}
    for path in sorted(root.glob("*.rubric.json")):
        rubric = json.loads(path.read_text(encoding="utf-8"))
        if rubric["rubric_ref"] in rubrics:
            raise BenchmarkCoverageError("duplicate rubric reference")
        rubrics[rubric["rubric_ref"]] = rubric

    difficulty_counts = {level: 0 for level in ("INTRODUCTORY", "INTERMEDIATE", "ADVANCED")}
    for case in cases:
        metadata = case.get("benchmark_metadata") or {}
        level = metadata.get("difficulty", "INTRODUCTORY")
        if level not in difficulty_counts:
            raise BenchmarkCoverageError(f"unknown difficulty level: {level}")
        difficulty_counts[level] += 1

    domain_reports = []
    gaps = []
    for domain in spec["domains"]:
        rubric = rubrics.get(domain["rubric_ref"])
        if rubric is None or rubric["domain_ref"] != domain["domain_ref"]:
            raise BenchmarkCoverageError(f"missing or mismatched rubric: {domain['rubric_ref']}")
        actual_criteria = {criterion["criterion_ref"] for criterion in rubric["criteria"]}
        required = set(domain["required_criteria"])
        if required != actual_criteria:
            raise BenchmarkCoverageError(f"coverage requirements do not match rubric criteria: {domain['domain_ref']}")
        matching = [case for case in cases if case.get("domain_ref") == domain["domain_ref"]]
        criterion_counts = {
            criterion: sum(1 for case in matching if criterion in case.get("reference_answers", {}))
            for criterion in domain["required_criteria"]
        }
        criterion_status = {
            criterion: ("NOT_COVERED" if count == 0 else
                        "PARTIAL" if count < spec["minimum_cases_per_coverage_dimension"] else
                        "SEED_COVERED")
            for criterion, count in criterion_counts.items()
        }
        for criterion, status in criterion_status.items():
            if status != "SEED_COVERED":
                gaps.append(f"{domain['domain_ref']}:{criterion}:{status}")
        domain_reports.append({
            "domain_ref": domain["domain_ref"],
            "case_count": len(matching),
            "criterion_case_counts": criterion_counts,
            "criterion_status": criterion_status
        })

    state_reports = []
    for state in spec["required_evidence_states"]:
        tags = set(spec["state_tag_map"].get(state, []))
        refs = [case["case_ref"] for case in cases
                if tags.intersection((case.get("benchmark_metadata") or {}).get("challenge_tags", []))]
        status = ("NOT_COVERED" if not refs else
                  "PARTIAL" if len(refs) < spec["minimum_cases_per_coverage_dimension"] else
                  "SEED_COVERED")
        if status != "SEED_COVERED":
            gaps.append(f"STATE:{state}:{status}")
        state_reports.append({"state": state, "case_count": len(refs),
                              "case_refs": refs, "status": status})

    return {
        "coverage_ref": spec["coverage_ref"],
        "coverage_spec_version": spec["version"],
        "case_count": len(cases),
        "difficulty_counts": difficulty_counts,
        "domains": domain_reports,
        "evidence_states": state_reports,
        "gaps": gaps,
        "interpretation": spec["interpretation"],
        "is_validation": False,
        "is_competence_measure": False
    }

def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples-dir", required=True)
    parser.add_argument("--coverage-spec")
    args = parser.parse_args()
    print(json.dumps(build_coverage_report(args.examples_dir, args.coverage_spec), indent=2))


if __name__ == "__main__":
    main()

"""Load the checked-in synthetic cross-domain benchmark catalog into a registry.

The loader creates draft records only. It never approves, publishes, or exposes
reference answers to candidate-facing workflows.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from review_rubric_registry import ReviewRubricRegistry


def seed_catalog(registry: ReviewRubricRegistry, examples_dir, actor_ref: str,
                 created_at: str) -> dict:
    root=Path(examples_dir)
    rubric_files=sorted(root.glob("*.rubric.json"))
    case_files=sorted(root.glob("*.case.json"))
    matrix_files=sorted(root.glob("*.case-matrix.json"))
    if not rubric_files or (not case_files and not matrix_files):
        raise ValueError("catalog must contain rubric files and case records")
    cases=[]
    for path in case_files:
        cases.append(json.loads(path.read_text(encoding="utf-8")))
    for path in matrix_files:
        matrix=json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(matrix,dict) or not isinstance(matrix.get("cases"),list):
            raise ValueError(f"{path.name} must contain a cases array")
        cases.extend(matrix["cases"])
    rubric_results=[]
    for path in rubric_files:
        item=json.loads(path.read_text(encoding="utf-8"))
        rubric_results.append(registry.register_rubric_version(
            item["rubric_ref"],item["version"],item["domain_ref"],item["title"],
            item["criteria"],actor_ref,created_at,item.get("source_refs",[])))
    case_results=[]
    for item in cases:
        case_results.append(registry.register_benchmark_case(
            item["case_ref"],item["rubric_ref"],item["rubric_version"],
            item["domain_ref"],item["case_version"],item["candidate_packet"],
            item["reference_answers"],item["rationale_refs"],item["evidence_refs"],
            item["limitations"],actor_ref,created_at,item.get("benchmark_metadata") or {
                "difficulty":"INTRODUCTORY","challenge_tags":["FOUNDATIONAL"],
                "acceptable_alternatives":["A reviewer may provide a defensible alternative with evidence and rationale."],
                "adjudication_notes":"Foundational seed case; assess only the supplied scope and materials.",
                "dissent_policy":"Preserve evidence-backed disagreement; do not force a universal answer."
            }))
    return {"rubric_count":len(rubric_results),"benchmark_count":len(case_results),
            "difficulty_counts":{level:sum(1 for item in cases if (item.get("benchmark_metadata") or {}).get("difficulty", "INTRODUCTORY")==level) for level in ("INTRODUCTORY","INTERMEDIATE","ADVANCED")},
            "rubrics":rubric_results,"benchmarks":case_results,
            "governance_status":"DRAFT_REQUIRES_INDEPENDENT_APPROVAL"}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True)
    parser.add_argument("--examples-dir",required=True)
    parser.add_argument("--actor-ref",required=True)
    parser.add_argument("--created-at",required=True)
    args=parser.parse_args()
    registry=ReviewRubricRegistry(args.database)
    print(json.dumps(seed_catalog(registry,args.examples_dir,args.actor_ref,args.created_at),indent=2))


if __name__=="__main__":
    main()

# Decision-tree compiler and formal tests

## Scope

The compiler validates declarative tree definitions, generates branch-coverage test cases, and traverses a tree using answers explicitly supplied by a caller. It does not infer answers, decide legal questions, authenticate actors, or execute actions.

## Python interface

Set `PYTHONPATH=modules/workflow-registry/python`:

```python
import json
from decision_tree_compiler import compile_tree, evaluate_path

tree = json.load(open("domain-packs/border-arrival-decision-tree.example.json"))
compiled = compile_tree(tree)
if not compiled["valid"]:
    raise ValueError(compiled["issues"])

path = evaluate_path(tree, {
    "Q_AUTHORITY": "YES",
    "Q_IDENTITY": "UNKNOWN",
})
assert path.status == "UNRESOLVED"
```

## Compiler outputs

- Structural validation issues with stable error codes.
- Branch-coverage test cases for every node/outcome pair.
- Explicit execution boundary: answer routing only.
- Validation for required metadata, unique IDs, complete answer vocabulary, edge targets, reachability, terminal behavior, and acyclic graphs.
- Unresolved-answer routing checks: UNKNOWN, CONFLICTING, NOT_ASSESSED, UNAVAILABLE, and INCONCLUSIVE may not terminate in an adverse or ordinary-success terminal behavior.

## Traversal semantics

Traversal follows only caller-provided answers. If the current node has no supplied answer, it returns `ANSWER_REQUIRED`. Unsupported answers raise an error. If an unresolved answer is supplied, it remains in the result and marks the path `UNRESOLVED`, even if later nodes are traversed. No default answer is inferred.

## Primary / secondary inspection example

`domain-packs/border-primary-secondary-inspection.example.json` models:
1. Encounter context and scope.
2. Specific legal authority.
3. Purpose, scope, and duration.
4. Documented and reviewable referral basis.
5. Separate authority for each additional step.
6. Applicable safeguards.
7. Human disposition decision.

A referral is not a finding of wrongdoing. Authority for one procedural step does not automatically authorize a different or more intrusive step. This is an illustrative process-integrity model, not current legal guidance or an operational enforcement algorithm.

## Tests

The deterministic test suite covers complete branch coverage, unknown-vs-no separation, missing branches, unsafe unresolved routes, unreachable nodes, cycles, explicit answer requirements, protected referral routing, and rejection of unsupported answers.

## Limits and future extensions

This initial compiler accepts DAGs only; bounded loops, parallel joins, temporal guards, external policy resolution, formal model checking, graphical rendering, and live registry integration are future work. Decision outcomes are not themselves authorization to perform an action.

## Extended framework

The companion `DECISION-TREE-FRAMEWORK.md` now defines conformance levels D0–D4, the canonical v1 data contract, question design, evidence and contradiction models, temporal validity, future multi-path constructs, action preconditions/invariants/postconditions, authority and role separation, accessibility and procedural safeguards, expertise/familiarity assumptions, traceability, formal test families, risk tiers, migration governance, and deployment readiness.

These sections are normative design requirements or future capability specifications where stated. They do not imply that the current compiler implements them. In particular, the current compiler remains a single-entry DAG validator and answer router; it does not execute loops, joins, subprocesses, temporal checks, authorization enforcement, or external policy resolution.

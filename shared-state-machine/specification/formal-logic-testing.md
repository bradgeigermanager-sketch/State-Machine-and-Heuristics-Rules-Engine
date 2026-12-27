# Formal Logic Testing and Conformance

**Status:** Draft test-layer specification for USMS 1.0.0-draft.1.

## Purpose

Formal logic tests make rule semantics explicit and testable. They complement JSON Schema validation, semantic validation, runtime unit tests, integration tests, and application-level policy review.

The initial implementation provides a safe, finite propositional-logic evaluator. It uses a data-only formula grammar and exhaustive truth-table evaluation. It does not execute Python expressions, use `eval`, or accept arbitrary code from machine definitions.

## Formula grammar

- Atom: `"p"` (a non-empty proposition identifier).
- Constant: `true` or `false`.
- Negation: `["not", p]`.
- Conjunction: `["and", p, q, ...]` (two or more operands).
- Disjunction: `["or", p, q, ...]` (two or more operands).
- Implication: `["implies", p, q]`.
- Biconditional: `["iff", p, q]`.
- Exclusive OR: `["xor", p, q]`.

## Initial proof/test capabilities

1. **Satisfiability:** determine whether at least one truth assignment satisfies a formula.
2. **Tautology:** determine whether every assignment satisfies a formula.
3. **Contradiction:** determine whether no assignment satisfies a formula.
4. **Entailment:** determine whether a conclusion follows from a set of premises.
5. **Counterexample:** return a concrete assignment where all premises hold and the conclusion fails.
6. **Equivalence:** compare two formulas across every assignment.
7. **Three-valued evaluation:** use strong Kleene semantics for True, False, and Unknown; unknown must not silently become true or false.

The finite evaluator is exponential in the number of distinct atoms (2^n assignments). It is intended for small and medium rule sets, bounded test cases, and explainable diagnostics. Add a SAT/SMT backend only when scale or richer theories require it; preserve the same semantics and conformance vectors.

## Runtime integration

The logic module can be used to define and test registered guard/invariant predicates. The engine continues to enforce invariants at its existing checkpoints. A failed invariant must prevent the staged transition/context from committing.

The initial integration test checks a mutually exclusive outcome invariant: a case cannot be both approved and rejected. The test deliberately stages a contradictory context and verifies that the engine rejects the macrostep and preserves the previous state/context.

## Formal test categories to grow

### Propositional and rule logic
- tautology, satisfiability, contradiction, entailment, equivalence;
- rule overlap and conflicting conclusions;
- missing premises and unknown inputs;
- precedence, exception and override consistency.

### State-machine properties
- invariant preservation across every reachable transition;
- unreachable states and transitions;
- deadlocks and unintended terminal states;
- determinism and transition overlap;
- bounded reachability and cycle detection;
- parallel-region consistency.

### Workflow and policy properties
- authorization is required for protected actions;
- prohibited actions are unreachable under every applicable policy;
- required evidence is present before approval/closure;
- conflicting policies produce an explicit conflict/indeterminate result;
- policy scope, version and effective dates are respected.

### Temporal properties (next phase)
Express safety and liveness properties using an explicitly versioned temporal-logic profile (for example, LTL):
- Safety: something bad never happens.
- Liveness: an eligible process can eventually make progress.
- Bounded response: a required event occurs within a declared bound.

Temporal properties require a transition-system model and bounded or symbolic model checker. They are not proven by the current propositional truth-table evaluator.

## Required evidence in test results

Every formal check should eventually record:
- stable test/property ID and version;
- formula or property reference;
- assumptions and atom/variable definitions;
- model or state-space bounds;
- result: PASS, FAIL, UNKNOWN, or NOT_APPLICABLE;
- counterexample/witness when available;
- evaluator and semantics version;
- source machine, policy and rule versions;
- test run identifier and timestamp.

A PASS applies only to the stated formula, assumptions, model and explored bounds. It must not be described as a proof of the entire deployed system unless the model and proof method actually cover that system.

## Non-goals and limitations

- This is not a first-order theorem prover.
- It does not prove arbitrary Python guard functions.
- It does not yet perform temporal model checking, unbounded reachability, SAT/SMT solving, probabilistic verification, or proof-carrying authorization.
- It does not establish that input facts are true; it reasons over the supplied propositions and assumptions.
- It does not replace security review, human approval, or domain-specific legal/policy interpretation.

## Run

From `shared-state-machine/runtime`:

```bash
python -m pytest -q
```

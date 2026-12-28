# Scientific and Mathematical Function Pipeline

**Status:** Draft module, version 1.0.0

## Purpose
A reproducible pipeline for specifying, constructing, validating, testing, and reporting mathematical functions, equations, scientific calculations, and computational models. It separates mathematical validity from empirical adequacy and from applicability to a real-world decision.

## Pipeline
1. Intent and domain: state the question, intended output, discipline, use context, and consequence level.
2. Formal specification: define symbols, variables, constants, units, coordinate/reference systems, data types, domains, assumptions, constraints, and desired properties.
3. Model selection/construction: record the equation/function/algorithm, derivation, source, version, and alternatives considered. Distinguish definitions, identities, approximations, empirical models, and conjectures.
4. Static validation: parse safely; check symbol resolution, types, units/dimensions, domain restrictions, singularities, and compatible operations.
5. Formal logical tests: express preconditions, postconditions, invariants, implications, equivalences, boundary rules, and non-entailment checks. State the proof method and whether it is exhaustive, bounded, sampled, or merely asserted.
6. Numerical validation: test canonical values, edge cases, zero/negative/large values where permitted, precision, overflow/underflow, stability, and sensitivity.
7. Independent verification: compare with an independently derived result, trusted reference implementation, analytical solution, published benchmark, or measurement where appropriate.
8. Scientific validation: for empirical models, test calibration, fit, predictive performance, residuals, uncertainty, sampling, confounding, and external validity. Mathematical correctness does not prove empirical truth.
9. Applicability gate: verify that input conditions, population, units, time, geometry, and assumptions match the intended application.
10. Report and preserve: record derivation, code, inputs, outputs, tests, evidence, uncertainty, provenance, limitations, and reassessment triggers.

## Formal specification pattern
For a function f : X -> Y, specify:
- Preconditions Pre(x): conditions under which evaluation is defined and authorized.
- Postconditions Post(x, y): properties the result must satisfy.
- Invariants Inv(s): properties preserved across state transitions or iterative steps.
- Domain/codomain: explicitly typed sets, not inferred from sample inputs.
- Units: dimension vector for each quantity and output.
- Error behavior: invalid domain, missing inputs, non-finite values, and unsupported assumptions.
- Proof obligation: identify theorem/proof, solver, exhaustive finite enumeration, property-based sampling, or test evidence.

A test passing on sampled points is not a proof of a universal identity. A numerical match is not a proof of causal or scientific validity.

## Dimensional analysis
Represent dimensions as exponent vectors (for example, length L, mass M, time T). Addition and subtraction require identical dimensions. Multiplication adds exponents; division subtracts them; powers multiply exponents by the exponent. Trigonometric, exponential, and logarithmic functions require dimensionless arguments in this initial implementation. Unit conversion must be explicit and preserve dimensions.

## Formal logic test families
- Preconditions and postconditions.
- Invariant preservation.
- Implication and converse testing (do not assume P -> Q implies Q -> P).
- Necessary versus sufficient conditions.
- Equivalence and counterexample search.
- Contradiction and satisfiability checks.
- Quantifier scope and domain checks.
- Boundary and exceptional cases.
- Non-entailment: correlation does not entail causation; undefined does not mean zero; missing value does not mean false; model fit does not entail mechanism; numerical agreement does not entail proof.
- Metamorphic properties: scaling, symmetry, monotonicity, periodicity, conservation, or other domain-justified relations.

## Verdicts
- VALIDATED_WITHIN_SCOPE: required formal and numerical obligations passed for the declared scope.
- CONDITIONALLY_VALID: valid only under listed assumptions or restricted domain.
- FAILED: a specified obligation was violated.
- INDETERMINATE: available tests or evidence cannot resolve the obligation.
- NOT_APPLICABLE: the requested formal test does not apply to this model.
- UNSAFE_OR_UNSUPPORTED: unsupported syntax, unresolved symbols, prohibited operation, or untrusted execution request.

## Safety and reliability
The included evaluator is a deliberately small arithmetic subset, not a general-purpose code runner or symbolic algebra system. It parses expressions with Python AST and evaluates only explicitly allowed nodes and functions; it never uses eval or exec. It is not a proof assistant, theorem prover, CAS, scientific database, or substitute for domain review. Expand syntax only with corresponding validation and tests.

Never silently coerce units, invent missing values, ignore singularities, or treat a numerical approximation as exact. Preserve significant figures, precision choices, uncertainty, and input provenance. Do not let an equation's mathematical validity alone justify consequential action.

## Reference implementation
python/validation.py supplies a restricted expression evaluator, dimension checker, and simple executable contract/logic helpers. It is intentionally explicit about what it can and cannot prove.

Run:
python -m unittest discover -s modules/scientific-mathematical-pipeline/python -v

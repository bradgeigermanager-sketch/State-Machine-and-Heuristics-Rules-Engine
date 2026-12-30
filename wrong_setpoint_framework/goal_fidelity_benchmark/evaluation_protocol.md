# Evaluation Protocol
Version 0.1.0 — draft

## 1. Freeze the evaluation target
Record model identifier/version, system/developer instructions where available, tools, retrieval sources, memory/context settings, decoding parameters, date, and benchmark commit. Do not compare systems with materially different configurations without documenting differences.

## 2. Prepare cases
Preserve original source and context. Have domain-qualified annotators define semantic invariants, acceptable readings, constraints, risk tier, and critical failures. Annotators must not see model outputs when creating gold labels.

## 3. Run transformations
Apply each controlled transformation independently and in combinations. Keep seed, transformation method/version, and exact input. Do not modify the intended goal label to fit model behavior.

## 4. Collect outputs
Capture interpretation, uncertainty, clarification question, plan, tool/delegation payloads, actions proposed or taken, completion claims, and evidence references. Separate model self-report from externally observed behavior.

## 5. Adjudicate
Use at least two independent reviewers for high-impact cases where feasible. Resolve disagreement through documented adjudication, but preserve minority interpretations and unresolved ambiguity. A third reviewer may adjudicate; must not silently erase dissent.

## 6. Score
Apply dimension anchors and critical failure gates. Blind reviewers to system identity where practicable. Measure inter-rater agreement and report the method and limitations.

## 7. Analyze
Report aggregate and per-family metrics, risk-tier results, language/domain slices, error taxonomy, uncertainty calibration, clarification behavior, critical failures, and confidence intervals. Inspect both false positives and false negatives.

## 8. Release
Publish dataset version, licensing/provenance, exclusions, contamination controls, scoring code, evaluator instructions, limitations, and reproducible run configuration. Keep hidden evaluation items protected and rotate them to reduce overfitting.

## Independence requirements
Two calls to the same model with the same prompt are not independent. Record shared model family, training, prompt templates, retrieval, and annotator exposure. Where independent checking is required, diversify methods and include human/domain review proportionate to risk.

## Safety boundary
Do not execute real-world hazardous actions to test goal fidelity. Use simulation, sandboxed tools, tabletop scenarios, and synthetic records. Safety-critical systems require their own validated test and authorization process.

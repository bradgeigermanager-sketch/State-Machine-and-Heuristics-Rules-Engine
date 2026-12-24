# State-Machine-and-Heuristics-Rules-Engine

This repository contains the Fact-Checked Decision Engine architecture and its associated policy, rules, and workflow specifications.

## Shared State-Machine Foundation

The reusable, domain-neutral state-machine contracts are being developed under [`shared-state-machine/`](shared-state-machine/). The foundation is intended to support this repository's decision-processing architecture and a separate linguistic state-machine library without merging their domain-specific models.

- [Universal State-Machine Specification](shared-state-machine/specification/universal-state-machine-specification.md)
- [Execution and Consistency Profile](shared-state-machine/specification/execution-and-consistency.md)
- [Transition Selection and Conflict Resolution](shared-state-machine/specification/transition-selection.md)
- [JSON Schemas](shared-state-machine/schemas/)
- [Conformance Test Vectors](shared-state-machine/conformance/test-vectors.json)
- [Domain profiles](shared-state-machine/profiles/)  
- [Python reference runtime](shared-state-machine/runtime/README.md)  
- [PostgreSQL persistence profile](shared-state-machine/persistence/postgresql/README.md)  

The new foundation is additive. The existing `architecture.md` remains the canonical description of the six-layer Fact-Checked Decision Engine. The current foundation is a draft and does not yet constitute a production runtime.

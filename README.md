# State Machine and Heuristics Rules Engine

A generalized architecture for stateful decision-making, workflow orchestration, information processing, policy evaluation, and evidence-grounded adaptation.

## Start here

- [Workflow & Template Library Portal](docs/portal/index.html) — browser-based catalog for templates, examples, specifications, schemas, and ontology resources. The deployed site requires GitHub Pages to be enabled and changes merged to `main`.

- [Workflow Generator and Processing System](workflow-generator/README.md) — convert requirements and existing procedures into formal, reusable workflow definitions.
- [Workflow generation procedure](workflow-generator/specifications/generator-procedure.md)
- [Framework operating procedures](workflow-generator/specifications/framework-operating-procedures.md)
- [Procedure execution record template](workflow-generator/templates/procedure-execution-record.yaml)
- [Requirements intake template](workflow-generator/templates/requirements-intake.md)
- [Canonical workflow definition template](workflow-generator/templates/workflow-template.yaml)
- [Workflow definition JSON Schema](workflow-generator/schemas/workflow-definition.schema.json)
- [Generator self-hosting example](workflow-generator/examples/workflow-generator-self-hosting.yaml)

## Architecture documents

- [Workflow orchestration and process model](docs/architecture/workflow-orchestration-and-process-model.md)
- [Data processing and pipeline model](docs/architecture/data-processing-and-pipeline-model.md)
- [Recent paradigm integration](docs/architecture/recent-paradigm-integration.md)
- [Canonical contracts proposal](docs/architecture/canonical-contracts-proposal.md)
- [Workflow and processing test matrix](docs/testing/workflow-processing-test-matrix.md)
- [Recent paradigm test matrix](docs/testing/recent-paradigm-test-matrix.md)
- [Framework operating-procedure test matrix](docs/testing/framework-operating-procedure-test-matrix.md)

## Development status

The workflow generator includes workflow construction, validation, simulation, tracker projection, framework and registry interfaces, a design-time procedure engine, durable local procedure-run storage, templates, schemas, examples, and operating specifications. External side-effect execution, distributed coordination, and production authorization remain outside the current implementation. The GitHub Pages portal is a read-only browser for repository resources; it does not execute workflows.

All development additions on the current work branch are proposals until reviewed and integrated.

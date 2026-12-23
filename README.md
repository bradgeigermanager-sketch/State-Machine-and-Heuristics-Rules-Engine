# State Machine and Heuristics Rules Engine

A generalized architecture for stateful decision-making, workflow orchestration, information processing, policy evaluation, and evidence-grounded adaptation.

## Start here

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

The workflow generator currently has a formal design-time procedure, intake template, canonical YAML template, JSON Schema contract, and a self-hosting workflow example. These artifacts are specifications and templates; they are not yet a production execution engine. Runtime, parser, validator, simulator, tracker generation, and processing execution are planned implementation milestones.

All development additions on the current work branch are proposals until reviewed and integrated.

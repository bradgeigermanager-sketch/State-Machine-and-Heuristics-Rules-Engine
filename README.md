# State Machine and Heuristics Rules Engine

A generalized architecture for stateful decision-making, workflow orchestration, information processing, policy evaluation, and evidence-grounded adaptation.

## Start here

- [Workflow & Template Library](docs/portal/index.html) — read-only catalogue of workflow templates, examples, procedures, schemas, and ontology models.
- [Workflow Generator and Processing System](workflow-generator/README.md) — convert requirements and existing procedures into formal, reusable workflow definitions.
- [Workflow generation procedure](workflow-generator/specifications/generator-procedure.md)
- [Framework operating procedures](workflow-generator/specifications/framework-operating-procedures.md)
- [Procedure execution record template](workflow-generator/templates/procedure-execution-record.yaml)
- [Requirements intake template](workflow-generator/templates/requirements-intake.md)
- [Canonical workflow definition template](workflow-generator/templates/workflow-template.yaml)
- [Workflow definition JSON Schema](workflow-generator/schemas/workflow-definition.schema.json)

## Architecture and assurance

- [Workflow orchestration and process model](docs/architecture/workflow-orchestration-and-process-model.md)
- [Data processing and pipeline model](docs/architecture/data-processing-and-pipeline-model.md)
- [Recent paradigm integration](docs/architecture/recent-paradigm-integration.md)
- [Canonical contracts proposal](docs/architecture/canonical-contracts-proposal.md)
- [Workflow and processing test matrix](docs/testing/workflow-processing-test-matrix.md)
- [Recent paradigm test matrix](docs/testing/recent-paradigm-test-matrix.md)
- [Framework operating-procedure test matrix](docs/testing/framework-operating-procedure-test-matrix.md)

## Portal and implementation status

The portal is a static, read-only browser. Its catalogue is generated at build time and every source link is pinned to the exact commit used for the build. A branch preview workflow validates and packages the site without publishing it; production Pages deployment is restricted to `main`.

The workflow generator includes construction, validation, simulation, tracker projection, framework and registry interfaces, a design-time procedure engine, durable local procedure-run storage, templates, schemas, examples, and operating specifications. External side-effect execution, distributed coordination, and production authorization remain outside the current implementation.

Development-branch additions remain proposals until reviewed and integrated.

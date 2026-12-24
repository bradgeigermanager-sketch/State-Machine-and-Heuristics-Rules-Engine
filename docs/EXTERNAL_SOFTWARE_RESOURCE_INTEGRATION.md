# External software resource integration

## Purpose

Define how this engine can discover, assess, and orchestrate external software resources catalogued by the Repository Registry, beginning with the U.S. Census Bureau collection.

Registry source:
- https://github.com/bradgeigermanager-sketch/Repository-Registry/blob/main/registry/resources/census-bureau-software.json
- https://www.census.gov/data/software.html

## Architectural boundary

The state machine is an orchestration and policy engine. It is not a package installer, arbitrary shell runner, or implicit executor of catalogue entries. A catalogue record describes a candidate resource; it does not grant execution permission.

## Resource lifecycle

`DISCOVERED -> METADATA_REVIEWED -> LICENSE_REVIEWED -> SECURITY_REVIEWED -> COMPATIBILITY_CHECKED -> APPROVED_FOR_WORKFLOW -> CONFIGURED -> EXECUTED -> OUTPUT_VALIDATED`

Alternative terminal or holding states include `REJECTED`, `DEFERRED`, `BLOCKED`, `DEPRECATED`, and `RETIRED`. Each transition must record its actor/system, timestamp, evidence references, policy version, and reason. Failed checks must not be silently bypassed.

## Adapter contract

An executable integration must declare:

- stable resource ID and exact version/revision;
- adapter implementation and adapter version;
- supported operating systems/runtime;
- required permissions and isolation boundary;
- typed input schema and validation rules;
- output schema and validation rules;
- dependency and configuration manifest;
- timeout, resource limits, cancellation, and failure semantics;
- provenance, logs, and output artifact capture;
- test fixtures and reproducibility status.

No adapter is implemented or authorized merely by adding a resource record.

## Initial candidate mappings

| Resource | Candidate workflow role | Important constraint |
|---|---|---|
| CSPro | Survey/census data collection and processing stage | Confirm data format, platform, and collection security |
| DAPPS | Demographic analysis/projection stage | Preserve method, assumptions, and input provenance |
| PAS | Spreadsheet-based demographic analysis | Check legacy workbook compatibility |
| Proximate Determinants Tool | Fertility model calculation | Validate variable definitions and formula assumptions |
| RUP / SPToolkit | Population projection workflows | Confirm version compatibility and geographic aggregation assumptions |
| TAPEC / TASC | Assessment and quality-review workflows | Treat instruments and scoring as methodology-specific |
| VPLX | Complex-sample variance analysis | Historical software; independent validation required |
| X-13ARIMA-SEATS | Seasonal adjustment stage | Preserve model specifications, diagnostics, and series metadata |

These are proposed mappings based on source descriptions, not validated implementations.

## Required next work

1. Add a resource adapter schema and lifecycle transition tests.
2. Add a capability-to-resource matching layer that returns candidates with evidence and caveats.
3. Implement dry-run planning before any external execution.
4. Add an approval gate for installation, execution, data access, and network access.
5. Capture reproducibility metadata and validate outputs against declared schemas.

# Workflow Requirements Intake

> Use this intake to gather enough information to construct a formal workflow. Partial submissions are allowed. Unknown answers remain explicitly unknown.

## A. Purpose and scope
- Working name:
- Desired outcome:
- Why is this outcome needed?
- What is in scope?
- What is explicitly out of scope?
- Who will use or be affected by the process?
- What constitutes successful completion?
- What outcomes are unacceptable?

## B. Trigger and work unit
- What starts the process?
- What is the unit of work (case, record, request, file, event, batch, stream, etc.)?
- How is each unit uniquely identified?
- Can one input create multiple work units?
- Can multiple inputs combine into one work unit?
- What ends, cancels, or suspends a run?

## C. Inputs, outputs, and artifacts
- Inputs and their sources:
- Required data fields / schemas:
- Output(s):
- Intermediate artifacts:
- Evidence required:
- Data quality and provenance requirements:
- Retention / deletion requirements:

## D. Actors and authority
- Human roles:
- Systems / services:
- Accountable owner:
- Responsible performers:
- Reviewers / approvers:
- Delegation rules:
- Who may stop, override, retry, or cancel?
- Tenant / organizational boundaries:

## E. Activities and dependencies
For each known activity:
- Activity name and purpose:
- Inputs:
- Outputs:
- Preconditions:
- Completion evidence:
- Dependencies:
- Can it run in parallel?
- Is it repeatable / idempotent?
- Does it create external side effects?

## F. Decisions and policies
- Decision questions:
- Possible outcomes:
- Evidence needed for each decision:
- Hard constraints / prohibitions:
- Preferences / optimization criteria:
- Applicable policies and their scope:
- What must happen when information is insufficient or policies conflict?

## G. Timing and resources
- Deadlines / SLAs:
- Expected volume and growth:
- Batch, streaming, scheduled, interactive, or event-driven?
- Concurrency / throughput:
- Resource / cost limits:
- External rate limits:
- Fairness / priority requirements:

## H. Exceptions and recovery
- Known failure modes:
- Retryable vs permanent failures:
- Timeout behavior:
- Rework path:
- Human escalation:
- Cancellation behavior:
- Compensation / reversal:
- Partial result handling:
- Recovery after restart or outage:

## I. Security, privacy, and compliance
- Sensitive information:
- Authentication / authorization:
- Least-privilege requirements:
- Data residency / jurisdiction:
- Audit requirements:
- Retention and deletion:
- Required specialist review:

## J. Existing materials
- Existing procedure / policy / tracker:
- Source files or URLs:
- Existing system constraints:
- Legacy identifiers or schemas to preserve:
- Known prior incidents / lessons:

## K. Acceptance and validation
- Required test scenarios:
- Measurable acceptance criteria:
- Performance / quality targets:
- Required approvals:
- Rollback / migration requirements:

## L. Uncertainty register
| ID | Unknown / assumption / conflict | Why it matters | Proposed resolution | Owner | Status |
|---|---|---|---|---|---|
| U-001 | | | | | OPEN |

## M. Generator output choices
- Desired complexity: simple / standard / advanced / determine from requirements
- Generate tracker views?:
- Generate processing pipeline?:
- Generate test matrix?:
- Generate simulation plan?:
- Generate implementation plan?:
- Intended reuse scope:

# Experimental multi-path workflow primitives

## Status and boundary

This is a first executable foundation for the future multi-path model described in
`DECISION-TREE-FRAMEWORK.md`. It is deliberately separate from the v1 decision-tree
compiler. It does not schedule parallel work, persist branch state, invoke subprocesses,
wait on a message broker, enforce authorization, or execute actions.

## Join semantics

`evaluate_join(policy, branch_results, required_branches, quorum=None)` accepts
explicit branch records with states `COMPLETED`, `UNRESOLVED`, `FAILED`,
`CANCELLED`, or `NOT_STARTED`.

- `ALL_REQUIRED`: every named branch must explicitly be `COMPLETED`.
- `ANY_REQUIRED`: at least one named branch must explicitly be `COMPLETED`.
- `QUORUM`: at least the declared number of named branches must explicitly be
  `COMPLETED`.
- `HUMAN_RECONCILIATION`: never auto-satisfies; routes for human reconciliation.

An absent branch is blocked, not successful. An unresolved or explicitly conflicting
branch forces human review under these initial semantics, even if another branch
would otherwise satisfy ANY_REQUIRED or QUORUM. This conservative rule avoids hiding
material conflict. Applications needing a different policy must define and test it
explicitly rather than weakening this default.

## Bounded loops

`validate_loop` requires an ID, measurable exit condition, positive maximum iteration
count, positive timeout, timeout route, and per-iteration audit event. Runtime loop
execution is not implemented. A future runner must enforce both the iteration and
time bounds, including across restarts.

## Subprocess contracts

`validate_subprocess_contract` requires an immutable version, input/output schemas,
explicit input/output scopes, failure route, and return behavior. The contract must
set `inherit_authority: false`. Caller identity or authority is never implicitly
transferred. Returned findings require provenance and validation by the caller.

## Asynchronous event correlation

`validate_async_wait` requires a correlation ID, expected event type, expiry,
timeout route, and duplicate-event policy. `correlate_async_event` classifies a
candidate event by correlation, type, ID, and expiry. A match is only
`MATCHED_PENDING_VALIDATION`; it is not accepted evidence or a completed branch.
Authentication, signature validation, idempotent persistence, replay protection,
and event-source trust remain future runtime responsibilities.

## Test coverage

The companion test module checks missing branch behavior, join policies, conflicting
and unresolved branch handling, invalid branch states, loop bounds, subprocess
authority isolation, event correlation, expiry, and duplicate/timeout policy fields.

These helpers are specification prototypes, not production workflow orchestration.

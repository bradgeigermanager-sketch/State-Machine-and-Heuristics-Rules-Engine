# Policy, Authorization, and Precedence

**IDs:** PO-001–PO-012

| ID | Test | Required evidence |
|---|---|---|
| PO-001 | Explicit authorization | A protected action is enabled only by a valid grant from a trusted authority. |
| PO-002 | Missing authorization | Absence of a grant yields deny/block, never implicit allow. |
| PO-003 | Expired authorization | Expired grants cannot authorize execution. |
| PO-004 | Revoked authorization | Revocation is respected according to the declared consistency and cache policy. |
| PO-005 | Conflicting policies | Incompatible applicable policies produce explicit conflict/indeterminate status. |
| PO-006 | Policy hierarchy | Precedence follows a versioned, documented hierarchy. |
| PO-007 | Equal-precedence conflict | Equal-rank contradictory rules are surfaced, not resolved by file order. |
| PO-008 | More-specific restriction | A more-specific restrictive rule is not accidentally overridden by a broad allow. |
| PO-009 | Scoped exception | Exception applies only to the stated subject, action, resource, and interval. |
| PO-010 | Policy version pinning | Evaluation records the exact policy version and effective date. |
| PO-011 | Scope mismatch | A policy outside its declared jurisdiction/scope cannot grant permission. |
| PO-012 | Unauthorized override | Override requires explicit authority, justification, and an auditable record. |

## Required policy model

Each evaluation should identify policy ID/version, issuer, scope, effective interval, subject, action, resource, precedence, exceptions, and revocation state. If policy facts are incomplete or contradictory, the engine must preserve uncertainty and follow an explicit fail-closed or escalation policy.

## Limits

These tests verify modeled policy semantics. They do not decide the legal validity or normative correctness of a policy source.

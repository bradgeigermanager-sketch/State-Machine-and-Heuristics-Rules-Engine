# Runtime reference implementation

This directory contains a standard-library-only Python reference implementation.

## Run tests

From the repository root:

```bash
python -m unittest discover -s modules/progressive-authority/python -v
```

## Runtime responsibilities

- Explicit transition allowlist; unlisted transitions are rejected.
- Warm-up interval and evidence are separate guards.
- Evidence must be attributable to the subject, verified, current, and undisputed.
- Qualification requires an independent assessor when policy says so.
- Authorization requires an explicit, scoped, purpose-limited, time-bounded grant from an authorized approver.
- Self-approval is rejected by default.
- Each protected operation rechecks state, grant validity, permission, resource, and purpose.
- Optimistic revision checks prevent stale concurrent writers from silently overwriting a newer state.
- Audit events are emitted for accepted transitions.

## Integration boundary

The module is a reference component, not a complete identity provider, policy administration system, durable audit store, or distributed authorization enforcement service. Production integration must provide authenticated actor identities, persistent append-only audit storage, transaction/locking semantics, clock discipline, revocation propagation, and enforcement at every protected resource. The caller must also map denials to safe user-facing explanations without leaking sensitive policy data.

The current API intentionally does not auto-transition on timers. A scheduler may request a transition, but the engine evaluates all guards at transition time.

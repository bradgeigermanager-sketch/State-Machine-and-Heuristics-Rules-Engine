# Review assignment, workload, and accountability framework

## Scope
A domain-neutral adapter over the universal append-only workflow event registry. It models review obligations, not staff scheduling or execution. Actor references and role labels are caller-supplied and are not authenticated by this module.

## Lifecycle
- Opening records subject, primary and backup reviewers, required review count, due time, designated independent verifier, role-separation pairs, and source references.
- Acknowledgment is separate from review completion.
- Unavailability is a separate event and is never treated as acknowledgment or completion.
- Reassignment can move a reviewer slot only to a predeclared backup; the reason reference is retained.
- Deadline extensions require a later deadline, reason reference, and distinct approver reference. This records an approval assertion; the host must verify authority.
- Each reviewer records one outcome with evidence/artifact references after acknowledgment.
- Declared role separation checks caller-supplied role labels; they are not authenticated.
- Disputes are explicit events. An affected reviewer cannot resolve their own dispute. Open disputes block independent verification.
- Independent verification requires the designated verifier, configured review count, no unresolved disputes, and verification evidence.

## Derived status
IN_REVIEW, OVERDUE, DISPUTED, AWAITING_INDEPENDENT_VERIFICATION, INDEPENDENTLY_VERIFIED, NOT_VERIFIED, or INCONCLUSIVE. Status is a projection at a caller-supplied time and does not change the underlying workflow state.

## Boundaries
- No notifications, scheduling, leave detection, automatic backup activation, or automatic extensions.
- No identity authentication, access control, or organizational role verification.
- Reviewer count is a declared threshold, not a confidence measure.
- Review outcome is not independent verification.
- Disputes are not silently settled by majority vote.
- Hash chaining is not tamper-proof storage.
- Domain-specific rules must define reviewer qualifications, evidence standards, conflicts of interest, deadlines, and appeal routes.

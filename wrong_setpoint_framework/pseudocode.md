# Pseudocode and Reference Algorithm

## Input contract
A review snapshot should contain goal and authority records; objectives and parent links; setpoints and baseline versions; procedures and assumptions; observations with source, timestamp, uncertainty, provenance; outcomes and evaluation horizon; hard constraints; system state, reserve indicators, and recent changes.

## Reference flow
~~~text
function review_alignment(snapshot):
    result = ReviewResult(status="UNVERIFIED")

    if not has_authorized_goal(snapshot):
        return escalate(result, "GOAL_UNSPECIFIED")

    if not all_objectives_trace_to_goals(snapshot):
        result.add("WSP-002", "FAIL")
        return escalate(result, "OBJECTIVE_ORPHANED")

    if not targets_independently_validated_and_current(snapshot):
        result.add("WSP-001", "FAIL")
        return safe_fallback_or_escalate(result, "TARGET_UNVERIFIED")

    if not observations_meet_quality_requirements(snapshot):
        result.add("WSP-005", "INDETERMINATE")
        return safe_fallback_or_escalate(result, "OBSERVATION_UNRELIABLE")

    if any_hard_constraint_violated(snapshot):
        result.add("WSP-009", "FAIL")
        return invoke_domain_safe_mode(result, "CONSTRAINT_BREACH")

    outcome = independently_evaluate_outcome(snapshot)
    if outcome == "DIVERGENT":
        result.add("WSP-003", "FAIL")
        return escalate(result, "OUTCOME_DIVERGENCE")
    if outcome == "UNKNOWN":
        result.add("WSP-003", "INDETERMINATE")

    if hidden_compensation_or_reserve_depletion(snapshot):
        result.add("WSP-014", "FAIL")

    if procedure_assumptions_invalid(snapshot):
        result.add("WSP-010", "FAIL")

    if target_or_baseline_changed_without_audit(snapshot):
        result.add("WSP-004", "FAIL")
        result.add("WSP-015", "FAIL")

    if recovery_claimed_but_not_demonstrated(snapshot):
        result.add("WSP-008", "INDETERMINATE")
        result.status = "RECOVERY_PENDING"

    if result.has_critical_constraint_breach:
        return invoke_domain_safe_mode(result, "CONSTRAINT_BREACH")
    if result.has_unresolved_high_severity_issue:
        return escalate(result, "ESCALATION_REQUIRED")

    if result.all_required_tests_pass and outcome == "SUPPORTS_GOAL":
        result.status = "ALIGNED"
    return result
~~~

## Implementation notes
- This is reference control flow, not production code.
- Safe fallback behavior must be domain-defined; do not invent emergency actions.
- Independent outcome evaluation must not simply reuse the metric/source defining the setpoint.
- Preserve input snapshots and results for auditability.
- Define time horizons; immediate improvement can coexist with delayed harm.
- Missing is not zero, false, or safe.

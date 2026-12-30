# Formal Test Registry

Draft specification. Domain-specific thresholds require validation.

| ID | Test | Pass condition | Fail/indeterminate condition |
|---|---|---|---|
| WSP-001 | Setpoint validity | Current independent validation and provenance | Invalid, stale, unauthorized, unknown |
| WSP-002 | Goal-objective traceability | Every objective maps to authorized goal | Orphaned objective or broken trace |
| WSP-003 | Outcome verification | Actual outcome supports goal | Divergent or unverified outcome |
| WSP-004 | Baseline integrity | Baseline versioned, sourced, audited | Unexplained change or missing provenance |
| WSP-005 | Observation independence | Adequate independent corroboration | Common-mode dependency or single-point failure |
| WSP-006 | Feedback direction | Action expected to reduce goal-relevant harm | Reinforces harm or direction unknown |
| WSP-007 | Pathological attractor | Stable state within validated acceptable set | Stable harmful state or acceptability unknown |
| WSP-008 | Recovery verification | Criteria met over required observation window | Temporary stabilization or incomplete evidence |
| WSP-009 | Constraint integrity | All hard constraints satisfied | Any hard-constraint breach |
| WSP-010 | Procedure-purpose correspondence | Procedure assumptions and purpose remain valid | Procedure no longer supports objective |
| WSP-011 | Historical comparison | Relevant history retained and comparable | Shifting baseline distorts assessment |
| WSP-012 | Independent reassessment | Review independent of target-maintaining process | No independent review |
| WSP-013 | Proxy validity | Proxy predictive and bounded against actual goal | Proxy drift or proxy treated as goal |
| WSP-014 | Hidden compensation | Reserves/internal state remain acceptable | Nominal output masks deterioration |
| WSP-015 | Authority/change control | Changes authorized and rationale recorded | Unauthorized/untraceable change |
| WSP-016 | Uncertainty disclosure | Unknowns and assumptions explicit | Unsupported certainty |
| WSP-017 | Cross-system effects | Material coupling/externalities assessed | Relevant effects omitted |
| WSP-018 | Degraded-mode exit | Entry, monitoring, and exit criteria defined | Fallback becomes indefinite by default |

## Result vocabulary
Each test returns PASS, FAIL, INDETERMINATE, or NOT_APPLICABLE with reason. INDETERMINATE must never be collapsed into PASS. Failure does not by itself prove malicious intent.

## Severity
- **CRITICAL:** hard safety/legal breach or imminent severe harm.
- **HIGH:** credible material misalignment, unsafe target, or unverified recovery in consequential system.
- **MODERATE:** significant weakness without established severe consequence.
- **LOW:** traceability/documentation/monitoring deficiency with limited immediate impact.

Assign severity using domain-approved criteria, not test count alone.

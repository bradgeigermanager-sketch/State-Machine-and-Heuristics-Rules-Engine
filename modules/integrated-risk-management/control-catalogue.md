# Control Catalogue

Controls must be selected for a specific scenario, assigned to an owner, tested, and periodically reviewed.

| Control family | Proactive / preventive | Detective | Response / recovery |
|---|---|---|---|
| Governance | clear authority, policy, risk appetite, separation of duties | audit, exception review, control testing | escalation, independent investigation, governance reset |
| Safety | safe design, interlocks, training, exposure limits | sensors, inspections, near-miss reporting | shutdown, first aid, containment, recovery |
| Cybersecurity | least privilege, secure defaults, patching, segmentation | logging, anomaly detection, integrity checks | isolate, revoke credentials, restore clean backups |
| Privacy | minimization, purpose limitation, access controls | access audits, retention checks | contain disclosure, notify, delete/rectify where appropriate |
| Information integrity | source validation, provenance, versioning, peer review | cross-checks, tamper detection, discrepancy monitoring | correction, retraction, dependency updates |
| Operations | redundancy, capacity planning, change control | health checks, drift monitoring, exercises | failover, rollback, continuity procedures |
| Reputation | ethical conduct, accurate records, stakeholder listening, transparent commitments | independent evidence review, claim-lineage tracking, lawful rumor/impersonation monitoring | truthful correction, remediation, proportionate response, appeal |
| Human factors | accessible procedures, manageable workload, training | feedback, fatigue/error signals, usability tests | workload relief, accommodations, learning review |
| Supply chain | due diligence, alternatives, contractual controls | supplier monitoring, provenance checks | substitute supplier, contingency sourcing, remediation |
| Resilience | backups, recovery objectives, scenario exercises | restore tests, dependency monitoring | restore, reconcile, communicate service status |

## Selection rules
- Prefer controls removing hazards or reducing exposure at source over controls relying solely on vigilance.
- Use independent controls for high-consequence failure modes; avoid a shared dependency defeating every layer.
- Verify controls do not create disproportionate burdens, surveillance, exclusion, or risk displacement.
- For reputation-related controls, prioritize truthful conduct, evidence preservation, transparent correction, and remediation over image management.
- Ensure controls remain effective after updates, organizational changes, vendor changes, and context changes.
- Record owner, implementation evidence, test method/result, limitations, and next test date.

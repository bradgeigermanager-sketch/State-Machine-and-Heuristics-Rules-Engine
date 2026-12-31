# Integrated Risk Management Framework

## Purpose and scope
A general lifecycle for identifying, analyzing, treating, monitoring, communicating, and learning from risks. Reputation management is an explicit subdomain, not a substitute for operational, safety, security, privacy, financial, legal, environmental, continuity, or human risks.

Apply to people in defined roles, groups, organizations, projects, processes, devices, software, infrastructure, information assets, services, and external dependencies. Tailor controls to entity, domain, jurisdiction, scale, and consequences.

## Foundational model
A risk is a possibility of an effect on objectives under uncertainty. Record:
- objective and affected stakeholders;
- hazard, threat, opportunity, or uncertainty source;
- event or causal scenario;
- exposure, vulnerability, and existing controls;
- likelihood range and evidence basis;
- impact dimensions and time horizon;
- dependencies, propagation paths, and correlated failures;
- risk owner, decision authority, and review date;
- treatment, residual risk, acceptance authority, and trigger conditions.

Do not confuse a hazard with a risk estimate, an incident with a risk, or no observed incidents with proof of safety.

## Risk domains
Tag overlapping domains: safety and physical security; cybersecurity; privacy; information integrity; operational resilience and continuity; legal, regulatory, contractual and procedural; financial and resource; environmental and community; human factors and accessibility; strategic, governance and ethical; reputation, trust, legitimacy and stakeholder relationships.

A scenario may create several impacts. Preserve them separately rather than forcing a single score.

## Risk lifecycle
1. Establish context, objectives, stakeholders, boundaries, and decision rights.
2. Identify hazards, threats, vulnerabilities, opportunities, and uncertain assumptions.
3. Construct plausible causal scenarios, including dependencies and cascading effects.
4. Analyze exposure, likelihood, impact, uncertainty, control effectiveness, and time sensitivity.
5. Evaluate against explicit risk criteria and legal/ethical obligations.
6. Select treatment and assign accountable owners, resources, and deadlines.
7. Implement preventive, detective, responsive, and recovery controls.
8. Monitor indicators, control performance, residual risk, and changing assumptions.
9. Communicate material risks and decisions to appropriate stakeholders.
10. Learn from near misses, incidents, audits, exercises, appeals, and changed evidence.

## Treatment hierarchy
- Avoid: stop, defer, redesign, or decline the activity/exposure creating the risk.
- Reduce: lower likelihood, impact, exposure, vulnerability, or propagation.
- Share/transfer: allocate defined consequences through insurance, contracts, or partnerships; accountability does not disappear.
- Accept: consciously retain residual risk within authority, tolerance, and legal limits.
- Prepare/recover: maintain detection, response, continuity, remediation, and restoration capabilities.

Avoidance is not automatically best: it can transfer risk to others, create inequity, remove beneficial opportunities, or increase hidden risk. Record who bears residual and displaced risk.

## Reputation management as a subdomain
Reputation risk concerns how stakeholders form, update, communicate, and act on beliefs about an entity. It includes conduct and performance; claims, allegations, evidence, rumors and corrections; network propagation and independent verification; context loss, misattribution, identity confusion and stale assessments; trust, legitimacy, relationships and stakeholder response; and risks created by reputation-management actions themselves.

Manage underlying conduct and evidence first. Communication cannot substitute for remediation. Reputation protection must never mean suppressing truthful criticism, evidence, lawful reporting, or legitimate public-interest discussion.

Use the companion ../reputation-propagation-verifiability/README.md for claim lineage, network metrics, scoped assessments, and correction propagation.

## Proactive and avoidant controls

### Before exposure
- Define objectives, non-negotiable constraints, risk appetite, and stop conditions.
- Perform proportionate threat, privacy, safety, and impact assessments.
- Minimize data collection, permissions, attack surface, public exposure, and unnecessary dependencies.
- Validate identity, authority, source integrity, configuration, calibration, and competence before consequential reliance.
- Use staged rollout, sandboxing, peer review, independent checks, and reversible experiments.
- Establish ownership, escalation paths, incident contacts, backups, and recovery objectives.
- Avoid claims that exceed evidence or promise outcomes outside control.

### During operation
- Monitor leading indicators and control drift, not only lagging incidents.
- Separate observation from inference and confirmed fact.
- Use least privilege, separation of duties, rate limits, change control, and tamper-evident logs.
- Detect anomalous propagation, unusual access, source dependency, unsafe conditions, and control bypass.
- Pause or restrict activity when stop conditions are met; preserve evidence and protect affected parties.
- Keep stakeholder communication accurate, timely, accessible, and appropriately scoped.

### After an event
- Contain harm and prevent recurrence before optimizing appearances.
- Preserve relevant evidence with provenance and access controls.
- Notify affected parties and authorities where required.
- Correct inaccurate claims and downstream copies; disclose material uncertainty.
- Restore service, relationships, and affected rights where feasible.
- Conduct a blameless-but-accountable review; distinguish honest error, systemic weakness, reckless behavior, and intentional misconduct.
- Verify remediation and monitor recurrence or retaliation.

## Risk acceptance and escalation
Acceptance requires a named authority, explicit rationale, defined scope and duration, residual-risk description, affected-stakeholder analysis, compensating controls, and review/expiry date. Risks outside authority, statutory obligations, or mandatory safety limits cannot be accepted by convenience.

Escalate when credible severe harm is plausible despite uncertain likelihood; risk crosses tolerance or legal requirements; controls fail; evidence is materially incomplete; multiple domains/entities are affected; dependencies create cascading exposure; conflicts compromise assessment; or new information invalidates assumptions.

## Anti-patterns
- Optimizing a composite score while concealing severe individual impacts.
- Treating low incident counts as proof of low risk.
- Confusing acceptance with disappearance.
- Transferring risk to less powerful stakeholders without disclosure.
- Using reputation tactics to silence criticism or conceal misconduct.
- Treating popularity, repetition, or centrality as evidence.
- Over-monitoring people or collecting data without legitimate, proportionate purpose.
- Leaving controls ownerless, untested, or without review.
- Treating a checklist as proof that controls work.

See risk-register.schema.json, control-catalogue.md, decision-model.md, and test-vectors.json. Draft specifications require domain-specific validation before operational adoption.

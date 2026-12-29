# Temporal properties and reassessment

Freshness is policy-dependent. There is no universal expiry period for familiarity, competence, or expertise.

## Required temporal data

Record at least:
- when evidence was collected;
- when it was verified;
- the policy version and freshness rule applied;
- whether the evidence has been superseded, withdrawn, or challenged;
- the event that triggers reassessment, if any.

## Policy semantics

For a configured maximum age `W`, evidence is current only when:

`0 <= now - verified_at <= W`

The reference implementation accepts `age_days` and `max_age_days` so tests can be deterministic. Production systems should calculate age from trusted timestamps and a policy-defined calendar/time-zone convention.

## Reassessment triggers

A policy may require reassessment after:
- a material change in the domain, tools, law, standards, or operating environment;
- a sufficiently long period without practice;
- a failed or anomalous performance;
- a safety, security, or quality incident;
- a change in the required level or task scope;
- discovery that prior evidence was invalid, misattributed, or incomplete.

## Temporal logic requirements

1. Evidence valid at time (t_1) is not automatically valid at (t_2).
2. A new standard does not retroactively make old evidence satisfy it unless an explicit equivalence mapping exists.
3. A prior discussion or training event is not a current assessment.
4. Expired evidence yields UNKNOWN for a current claim unless the applicable policy explicitly permits historical evidence.
5. Reassessment must not erase the historical record; append a new assessment and preserve provenance.

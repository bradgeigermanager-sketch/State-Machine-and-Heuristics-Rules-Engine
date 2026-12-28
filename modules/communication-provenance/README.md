# Communication Provenance and Trust Logic

**Status:** Draft module, version 1.0.0  
**Branch:** `draft/communication-provenance-trust-v1`

## Purpose

Assess communications without collapsing sender identity, authentication, origin, authority, integrity, content accuracy, and purpose-specific reliance into one trust label. The module preserves uncertainty and provenance, supports anonymous/confidential sources, and prevents both automatic distrust of unknown sources and automatic trust of familiar or authenticated sources.

## Non-equivalence invariants

- Claimed identity is not verified identity.
- Identity verification is not authentication of a particular message.
- Authentication is not authorization.
- Authorization is not competence or factual accuracy.
- Unknown or anonymous origin does not prove content false or malicious.
- Known identity, reputation, institutional appearance, or prior reliability does not prove a particular claim true.
- Receipt, acknowledgment, forwarding, or publication does not imply endorsement.
- A forwarder is not automatically the author, originator, verifier, or guarantor.
- Absence of corroboration is not proof of falsity; it limits justified reliance.
- Trust is scoped to a claim, purpose, action, resource, time, and evidence set.

## Dimensions recorded independently

1. Claimed sender identity and disclosure class: known, claimed, pseudonymous, confidential, anonymous, or unknown.
2. Identity verification and message authentication.
3. Origin and transmission channel.
4. Authority for the specific instruction, resource, and purpose.
5. Content integrity and transformation history.
6. Claim-level evidence, corroboration, independence, and contradiction.
7. Context: impact, urgency, reversibility, sensitivity, and verification resistance.
8. Intended reliance: informational, protective, operational, financial, credential-related, or attributional.

## Decision semantics

- `ALLOW_LIMITED`: use only within the stated low-risk or evidence-supported purpose and conditions.
- `HOLD_VERIFY`: do not perform the consequential action until the named verification requirements are met.
- `REJECT_ACTION`: the requested action is outside verified authority, integrity, or policy constraints. This does not label every factual claim in the message false.
- `ESCALATE`: conflicting evidence, suspected compromise, or exceptional context requires independent review.

The reference engine deliberately avoids a single numeric trust score. It returns reason codes and conditions so that uncertainty is visible and decisions remain auditable.

## Run tests

```bash
python -m unittest discover -s modules/communication-provenance/python -v
```

## Files

- `python/communication_trust.py`: standard-library reference assessment and lineage engine.
- `python/test_communication_trust.py`: executable positive and negative guardrail tests.
- `ontology.ttl`: OWL vocabulary for sources, communications, evidence, transformations, authority, and assessments.
- `shapes.ttl`: SHACL structural constraints.
- `policy.example.yaml`: illustrative, non-universal risk policy.

## Boundaries

This is a decision-support reference, not a cryptographic identity provider, legal determination, content-truth oracle, or substitute for emergency procedures. Production integrations must bind authentication results to verifiable message/channel evidence, preserve immutable originals and hashes, enforce authorization at the target resource, and define jurisdiction- and domain-specific policy.

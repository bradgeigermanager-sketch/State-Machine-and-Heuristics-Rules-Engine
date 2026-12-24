# Decision-Processing Profile

**Profile ID:** `decision-processing`  
**Profile version:** 1.0.0-draft.1  
**Base:** USMS 1.0.0-draft.1

## Purpose

This profile specializes the domain-neutral runtime for evidence-based analysis, review, and governed decisions. It complements rather than replaces the repository's existing six-layer Fact-Checked Decision Engine architecture.

## Additional domain objects

A conforming decision implementation SHOULD model these as versioned, provenance-bearing records rather than unstructured context strings:

- **Claim:** proposition under evaluation, with scope and qualifiers.
- **Evidence item:** source observation or document, including source identity, retrieval/observation time, integrity digest, and extraction method.
- **Evidence assessment:** relevance, authenticity, independence, limitations, and support/contradiction relationship to a claim.
- **Finding:** a derived conclusion with explicit evidence links, assumptions, uncertainty, and reviewer status.
- **Policy rule:** versioned requirement, applicability conditions, precedence, and authority.
- **Decision proposal:** proposed outcome, rationale, alternatives, risks, and unresolved questions.
- **Approval record:** authorized actor, scope, decision, timestamp, and any conditions.
- **Challenge record:** objection, counterevidence, requested reconsideration, and resolution.

## Profile invariants

1. A claim MUST NOT be treated as verified merely because it appears in context or is repeated by another source.
2. Evidence provenance and source identity MUST be retained when a finding is derived.
3. Contradictory evidence MUST remain discoverable; it MUST NOT be silently discarded because it is inconvenient or not yet stored in a preferred system.
4. A finding MUST distinguish direct observation, source assertion, inference, and speculation.
5. Confidence or ranking MUST NOT substitute for an explicit decision rule.
6. A required human approval MUST be represented as a distinct event and authorization check.
7. A request, acceptance, execution, completion, and verification are separate facts.
8. A decision MUST be reproducible from the pinned policy, evidence snapshot, evaluator versions, and execution history to the extent the source data remains available.

## Recommended state progression

A typical profile may include intake, scope clarification, evidence acquisition, evidence assessment, analysis, challenge/review, decision proposal, authorization, completion, and monitoring. These are example states, not a mandatory fixed pipeline. A machine MUST permit profile-specific branches such as insufficient evidence, conflicting evidence, out-of-scope, rejected, deferred, or returned for further review.

## Guard semantics

Decision guards SHOULD use three-valued results. For example, `evidence_sufficient` may be unknown when source access failed or the evidence set is incomplete. Unknown MUST NOT be treated as a positive verification result.

## Required audit details

Record claim and evidence identifiers, source versions, provenance references, policy version, evaluator version, guard results, alternatives considered, challenge outcomes, approving actor, and the final decision basis.

## Relationship to the host repository

The existing Fact-Checked Decision Engine layers remain the domain architecture. USMS supplies the generic execution semantics beneath that architecture. Integration SHOULD map the existing layers and data contracts to machine states, events, guards, actions, invariants, and provenance references without flattening the layers into one generic workflow.

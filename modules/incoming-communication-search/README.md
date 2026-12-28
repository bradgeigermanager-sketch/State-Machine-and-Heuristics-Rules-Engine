# Incoming Communication Research Pipeline

**Status:** Draft module, version 1.0.0  
**Branch:** `draft/incoming-communication-search-pipeline-v1`

## Purpose

Turn an incoming communication into a controlled, auditable research plan. Searches can be triggered by (a) sender/source identity and claimed affiliation, (b) topics, subjects, named organizations, products, events, claims, and cited references, or (c) combinations of these. Results are evidence for review, not automatic proof of trustworthiness.

This module complements Communication Provenance and Trust Logic. It does not silently investigate private individuals, infer sensitive traits, expose private information, or treat search-result volume as credibility.

## Pipeline

1. **Intake** — preserve the original message, metadata supplied by the receiving system, receipt time, and content hash. Do not rewrite the source record.
2. **Classification** — distinguish verified sender, claimed sender, anonymous/confidential/unknown sender; extract topics and atomic claims separately.
3. **Policy gate** — decide whether sender search is appropriate. Sender-based searches are limited to verified public identities, public organizational identities, or explicitly authorized public professional identifiers. Unknown/private individuals do not trigger identity-expansion searches.
4. **Query planning** — create separate query families: sender/organization, topic/subject, claim verification, event/time, and source/citation follow-up. Keep query provenance and rationale.
5. **Search execution** — use approved public search connectors and domain/date constraints. Apply rate limits, query budgets, and connector-specific policies.
6. **Normalization** — retain URL, title, publisher/domain, publication and retrieval dates, snippet, query ID, connector, and source identity where available.
7. **Deduplication and independence** — canonicalize URLs and group syndicated/reposted copies by likely common origin. Repetition is not independent corroboration.
8. **Evidence mapping** — map each result to the specific claim it supports, contradicts, contextualizes, or does not address. Keep sender reputation separate from claim evidence.
9. **Assessment** — feed evidence into the communication trust module; preserve contradictions, uncertainty, and source limitations.
10. **Output and audit** — provide a research brief with queries, coverage, gaps, exclusions, citations, and a reproducible run record. Never auto-authorize actions or publish allegations.

## Trigger modes

- `sender_only`: public, policy-permitted sender/origin verification.
- `topic_only`: research the subject without investigating the sender.
- `sender_and_topic`: parallel independent tracks, later joined with explicit relevance links.
- `claim_check`: search exact factual propositions and counter-evidence.
- `manual_review`: hold query execution until an operator approves the plan.

## Guardrails

- A sender search can establish public provenance or context; it cannot establish that the incoming message is authentic.
- A known sender's public reputation does not prove a particular claim.
- Anonymous or unidentified sources do not block topic/claim research.
- Do not search for home addresses, personal contact details, family, precise location, private accounts, sensitive traits, or unrelated personal history.
- Do not use search results to deanonymize a protected/confidential source.
- Do not infer guilt, intent, credibility, or wrongdoing from search-result absence, allegations, associations, or popularity.
- Search snippets are leads; inspect primary sources and preserve publication dates and context.
- Search both supporting and disconfirming evidence. Avoid query plans that only confirm the message's framing.
- Respect access controls, robots/terms, rate limits, privacy requirements, and applicable law.
- High-impact decisions require human review and independently established verification channels.

## Integration contract

A host application supplies:
- an intake adapter producing a normalized `IncomingCommunication`;
- a topic/claim extractor (human-reviewed or separately evaluated);
- an approved search connector implementing `search(query, domains, since)`;
- a persistence adapter for immutable run records and evidence;
- policy configuration for permitted domains, query budgets, retention, and review thresholds.

The reference implementation in `python/search_pipeline.py` is connector-agnostic. It plans and executes only when a caller supplies a search adapter. It does not pretend that a live search occurred by itself.

## Run tests

```bash
python -m unittest discover -s modules/incoming-communication-search/python -v
```

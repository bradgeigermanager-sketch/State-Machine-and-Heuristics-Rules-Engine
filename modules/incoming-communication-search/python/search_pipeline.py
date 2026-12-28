"""Connector-agnostic research pipeline for incoming communications."""
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Callable, Iterable, List, Optional, Protocol, Sequence, Tuple
from urllib.parse import urlsplit, urlunsplit


class SenderClass(str, Enum):
    VERIFIED_PUBLIC = "verified_public"
    PUBLIC_ORGANIZATION = "public_organization"
    CLAIMED_UNVERIFIED = "claimed_unverified"
    ANONYMOUS = "anonymous"
    CONFIDENTIAL = "confidential"
    UNKNOWN = "unknown"


class TriggerMode(str, Enum):
    SENDER_ONLY = "sender_only"
    TOPIC_ONLY = "topic_only"
    SENDER_AND_TOPIC = "sender_and_topic"
    CLAIM_CHECK = "claim_check"
    MANUAL_REVIEW = "manual_review"


@dataclass(frozen=True)
class IncomingCommunication:
    communication_id: str
    received_at: str
    content_hash: str
    sender_label: Optional[str] = None
    sender_class: SenderClass = SenderClass.UNKNOWN
    sender_public_identifier: Optional[str] = None
    sender_public_domains: Tuple[str, ...] = ()
    topics: Tuple[str, ...] = ()
    claims: Tuple[str, ...] = ()
    cited_urls: Tuple[str, ...] = ()
    impact: str = "moderate"


@dataclass(frozen=True)
class SearchQuery:
    query_id: str
    family: str
    query: str
    rationale: str
    domains: Tuple[str, ...] = ()
    since: Optional[str] = None
    claim_id: Optional[str] = None


@dataclass(frozen=True)
class SearchResult:
    query_id: str
    url: str
    title: str
    publisher: Optional[str]
    published_at: Optional[str]
    retrieved_at: str
    snippet: str
    source_group: Optional[str] = None
    primary_source: bool = False
    supports_claim_ids: Tuple[str, ...] = ()
    contradicts_claim_ids: Tuple[str, ...] = ()


@dataclass(frozen=True)
class PipelinePolicy:
    max_queries: int = 12
    default_recency_days: int = 365
    allow_verified_public_sender: bool = True
    allow_public_organization_sender: bool = True
    allow_claimed_unverified_sender: bool = False
    require_counter_queries: bool = True
    require_manual_review_for_high_impact: bool = True


class SearchAdapter(Protocol):
    def search(self, query: str, domains: Sequence[str], since: Optional[str]) -> Iterable[SearchResult]:
        ...


def _clean_topic(value: str) -> str:
    return " ".join(value.split()).strip()


def _canonical_url(url: str) -> str:
    parts = urlsplit(url.strip())
    host = (parts.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    path = parts.path.rstrip("/") or "/"
    # Drop query and fragment to avoid tracking-parameter duplicates.
    return urlunsplit((parts.scheme.lower() or "https", host, path, "", ""))


def plan_queries(
    communication: IncomingCommunication,
    mode: TriggerMode = TriggerMode.SENDER_AND_TOPIC,
    policy: PipelinePolicy = PipelinePolicy(),
) -> Tuple[SearchQuery, ...]:
    queries: List[SearchQuery] = []
    since = None
    if communication.received_at:
        try:
            received = datetime.fromisoformat(communication.received_at.replace("Z", "+00:00"))
            since = (received - timedelta(days=policy.default_recency_days)).date().isoformat()
        except ValueError:
            since = None

    sender_allowed = (
        (communication.sender_class == SenderClass.VERIFIED_PUBLIC and policy.allow_verified_public_sender)
        or (communication.sender_class == SenderClass.PUBLIC_ORGANIZATION and policy.allow_public_organization_sender)
        or (communication.sender_class == SenderClass.CLAIMED_UNVERIFIED and policy.allow_claimed_unverified_sender)
    )

    if mode in {TriggerMode.SENDER_ONLY, TriggerMode.SENDER_AND_TOPIC} and sender_allowed:
        identifier = _clean_topic(communication.sender_public_identifier or communication.sender_label or "")
        if identifier:
            queries.append(SearchQuery(
                query_id=f"{communication.communication_id}-sender-01",
                family="sender_public_provenance",
                query=f'"{identifier}" official profile OR official statements OR publications',
                rationale="Verify public identity, claimed public role, or relevant official publications; not a personal dossier.",
                domains=communication.sender_public_domains,
                since=since,
            ))

    if mode in {TriggerMode.TOPIC_ONLY, TriggerMode.SENDER_AND_TOPIC, TriggerMode.CLAIM_CHECK}:
        for index, topic in enumerate(communication.topics, 1):
            topic = _clean_topic(topic)
            if topic:
                queries.append(SearchQuery(
                    query_id=f"{communication.communication_id}-topic-{index:02d}",
                    family="topic_context",
                    query=f'"{topic}" background developments authoritative sources',
                    rationale="Establish relevant subject context independently of sender identity.",
                    since=since,
                ))

    if mode == TriggerMode.CLAIM_CHECK or mode in {TriggerMode.SENDER_AND_TOPIC, TriggerMode.TOPIC_ONLY}:
        for index, claim in enumerate(communication.claims, 1):
            claim = _clean_topic(claim)
            if claim:
                queries.append(SearchQuery(
                    query_id=f"{communication.communication_id}-claim-{index:02d}",
                    family="claim_verification",
                    query=f'"{claim}" evidence source',
                    rationale="Find evidence relevant to this specific proposition.",
                    since=since,
                    claim_id=f"claim-{index:02d}",
                ))
                if policy.require_counter_queries:
                    queries.append(SearchQuery(
                        query_id=f"{communication.communication_id}-counter-{index:02d}",
                        family="counter_evidence",
                        query=f'"{claim}" criticism correction disputed evidence',
                        rationale="Actively seek corrections, limitations, and disconfirming evidence.",
                        since=since,
                        claim_id=f"claim-{index:02d}",
                    ))

    # Existing citations are searched as references, not treated as verified evidence.
    if mode in {TriggerMode.TOPIC_ONLY, TriggerMode.SENDER_AND_TOPIC, TriggerMode.CLAIM_CHECK}:
        for index, url in enumerate(communication.cited_urls, 1):
            queries.append(SearchQuery(
                query_id=f"{communication.communication_id}-citation-{index:02d}",
                family="cited_reference",
                query=url,
                rationale="Retrieve and assess a cited reference; citation alone does not establish support.",
                since=since,
            ))

    return tuple(queries[:policy.max_queries])


def execute_pipeline(
    communication: IncomingCommunication,
    adapter: SearchAdapter,
    mode: TriggerMode = TriggerMode.SENDER_AND_TOPIC,
    policy: PipelinePolicy = PipelinePolicy(),
    now: Optional[datetime] = None,
) -> dict:
    """Execute a bounded query plan and return an auditable, normalized run record."""
    if policy.require_manual_review_for_high_impact and communication.impact.lower() in {"high", "critical"}:
        return {
            "communication_id": communication.communication_id,
            "status": "held_for_human_review",
            "reason": "High-impact communication requires approval of the search plan.",
            "queries": [],
            "results": [],
        }

    queries = plan_queries(communication, mode, policy)
    retrieved_at = (now or datetime.now(timezone.utc)).isoformat()
    results: List[SearchResult] = []
    seen = set()
    for query in queries:
        for item in adapter.search(query.query, query.domains, query.since):
            canonical = _canonical_url(item.url)
            key = canonical
            if key in seen:
                continue
            seen.add(key)
            results.append(SearchResult(
                query_id=query.query_id,
                url=item.url,
                title=item.title,
                publisher=item.publisher,
                published_at=item.published_at,
                retrieved_at=item.retrieved_at or retrieved_at,
                snippet=item.snippet,
                source_group=item.source_group,
                primary_source=item.primary_source,
                supports_claim_ids=item.supports_claim_ids,
                contradicts_claim_ids=item.contradicts_claim_ids,
            ))

    return {
        "communication_id": communication.communication_id,
        "content_hash": communication.content_hash,
        "received_at": communication.received_at,
        "status": "completed",
        "mode": mode.value,
        "queries": [q.__dict__ for q in queries],
        "results": [r.__dict__ for r in results],
        "limitations": [
            "Search results are leads, not automatic proof.",
            "Result counts and search absence do not determine truth or sender honesty.",
            "Syndication/source-group metadata may be incomplete; human review is required.",
        ],
        "human_review_required": communication.impact.lower() in {"high", "critical"},
    }

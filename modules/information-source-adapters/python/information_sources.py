"""Purpose-bound information-source adapter contracts (Python 3.10+, stdlib).

Planning is deliberately separate from execution. Hosts must explicitly invoke an
approved adapter. All network transports are injectable for deterministic tests.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Callable, Iterable, Mapping


class Outcome(str, Enum):
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    NO_RESULTS = "NO_RESULTS"
    RATE_LIMITED = "RATE_LIMITED"
    AUTH_REQUIRED = "AUTH_REQUIRED"
    FORBIDDEN = "FORBIDDEN"
    NOT_FOUND = "NOT_FOUND"
    UNAVAILABLE = "UNAVAILABLE"
    TIMEOUT = "TIMEOUT"
    INVALID_REQUEST = "INVALID_REQUEST"
    INVALID_RESPONSE = "INVALID_RESPONSE"
    TRUNCATED = "TRUNCATED"
    BLOCKED_BY_POLICY = "BLOCKED_BY_POLICY"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class SearchRequest:
    purpose: str
    query: str
    limit: int = 10
    request_id: str = ""
    domains: tuple[str, ...] = ()
    since: str | None = None
    until: str | None = None
    cursor: str | None = None
    filters: Mapping[str, str] = field(default_factory=dict)

    def validate(self, maximum_limit: int = 100) -> None:
        if not self.purpose.strip() or not self.query.strip():
            raise ValueError("purpose and query are required")
        if not 1 <= self.limit <= maximum_limit:
            raise ValueError(f"limit must be between 1 and {maximum_limit}")
        if self.since and self.until and self.since > self.until:
            raise ValueError("since must not be later than until")


@dataclass(frozen=True)
class AdapterRegistration:
    source_id: str
    adapter_id: str
    capabilities: frozenset[str]
    allowed_purposes: frozenset[str]
    active: bool = False
    requires_approval: bool = True
    data_classifications: frozenset[str] = frozenset({"public"})
    max_results: int = 50
    terms_reviewed: bool = False
    security_reviewed: bool = False


class AdapterRegistry:
    def __init__(self, registrations: Iterable[AdapterRegistration] = ()) -> None:
        self._sources: dict[str, AdapterRegistration] = {}
        for item in registrations:
            self.register(item)

    def register(self, item: AdapterRegistration) -> None:
        if not item.source_id.strip() or not item.adapter_id.strip():
            raise ValueError("source_id and adapter_id are required")
        if item.source_id in self._sources:
            raise ValueError(f"duplicate source_id: {item.source_id}")
        if item.max_results < 1:
            raise ValueError("max_results must be positive")
        self._sources[item.source_id] = item

    def get(self, source_id: str) -> AdapterRegistration | None:
        return self._sources.get(source_id)


@dataclass(frozen=True)
class SourceDecision:
    source_id: str
    decision: str
    reasons: tuple[str, ...] = ()


@dataclass(frozen=True)
class SearchPlan:
    request_id: str
    purpose: str
    decisions: tuple[SourceDecision, ...]

    @property
    def eligible_source_ids(self) -> tuple[str, ...]:
        return tuple(d.source_id for d in self.decisions if d.decision == "ELIGIBLE")


def plan_search(registry: AdapterRegistry, request: SearchRequest,
                requested_source_ids: Iterable[str],
                approvals: frozenset[str] = frozenset(),
                data_classification: str = "public") -> SearchPlan:
    """Dry-run only: never performs I/O or treats registration as authorization."""
    request.validate()
    decisions = []
    for source_id in requested_source_ids:
        item = registry.get(source_id)
        if item is None:
            decisions.append(SourceDecision(source_id, "INSUFFICIENT_METADATA",
                                             ("source is not registered",)))
            continue
        reasons = []
        if not item.active:
            reasons.append("source is not active")
        if "search" not in item.capabilities:
            reasons.append("search capability is not declared")
        if request.purpose not in item.allowed_purposes:
            reasons.append("purpose is not allowed")
        if data_classification not in item.data_classifications:
            reasons.append("data classification is not allowed")
        if not item.terms_reviewed:
            reasons.append("terms/license review is incomplete")
        if not item.security_reviewed:
            reasons.append("security review is incomplete")
        if request.limit > item.max_results:
            reasons.append("requested result limit exceeds source budget")
        if item.requires_approval and source_id not in approvals:
            reasons.append("required human approval is missing")
        decision = "ELIGIBLE" if not reasons else (
            "NEEDS_APPROVAL" if reasons == ["required human approval is missing"]
            else "BLOCKED_BY_POLICY"
        )
        decisions.append(SourceDecision(source_id, decision, tuple(reasons)))
    return SearchPlan(request.request_id, request.purpose, tuple(decisions))


@dataclass(frozen=True)
class SearchItem:
    source_id: str
    title: str = ""
    url: str = ""
    snippet: str = ""
    published_at: str | None = None
    provider_record_id: str | None = None
    rank: int | None = None


@dataclass(frozen=True)
class SearchOutcome:
    status: Outcome
    source_id: str
    adapter_id: str
    request_id: str
    retrieved_at: str
    items: tuple[SearchItem, ...] = ()
    next_cursor: str | None = None
    http_status: int | None = None
    warnings: tuple[str, ...] = ()
    error_code: str | None = None


@dataclass(frozen=True)
class JSONSearchConfig:
    source_id: str
    adapter_id: str
    endpoint: str
    allowed_hosts: frozenset[str]
    query_parameter: str = "q"
    limit_parameter: str = "count"
    cursor_parameter: str | None = None
    domain_parameter: str | None = None
    results_path: str = "results"
    title_path: str = "title"
    url_path: str = "url"
    snippet_path: str = "description"
    published_path: str | None = None
    record_id_path: str | None = None
    next_cursor_path: str | None = None
    auth_env_var: str | None = None
    auth_header: str = "Authorization"
    auth_prefix: str = "Bearer "
    static_headers: tuple[tuple[str, str], ...] = ()
    max_results: int = 50
    timeout_seconds: float = 15.0
    max_response_bytes: int = 2_000_000


Transport = Callable[[str, Mapping[str, str], float, int],
                     tuple[int, bytes, Mapping[str, str], str]]


def _http_get(url: str, headers: Mapping[str, str], timeout: float,
              max_bytes: int) -> tuple[int, bytes, Mapping[str, str], str]:
    req = urllib.request.Request(url, headers=dict(headers), method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as response:
        body = response.read(max_bytes + 1)
        return response.status, body, dict(response.headers.items()), response.geturl()


def _path(obj: object, path: str | None) -> object:
    if not path:
        return None
    current = obj
    for part in path.split("."):
        if isinstance(current, dict):
            current = current.get(part)
        elif isinstance(current, list) and part.isdigit():
            index = int(part)
            current = current[index] if index < len(current) else None
        else:
            return None
    return current


def _str(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _http_outcome(status: int) -> Outcome:
    return {401: Outcome.AUTH_REQUIRED, 403: Outcome.FORBIDDEN,
            404: Outcome.NOT_FOUND, 429: Outcome.RATE_LIMITED}.get(
                status, Outcome.UNAVAILABLE if status >= 500 else Outcome.INVALID_RESPONSE)


class JSONSearchAdapter:
    """Config-driven GET/JSON adapter for provider-supported API endpoints."""
    def __init__(self, config: JSONSearchConfig, transport: Transport = _http_get) -> None:
        parsed = urllib.parse.urlparse(config.endpoint)
        hosts = {h.lower() for h in config.allowed_hosts}
        if parsed.scheme != "https" or not parsed.hostname or parsed.hostname.lower() not in hosts:
            raise ValueError("endpoint must be HTTPS and its host must be allowlisted")
        if config.max_results < 1 or config.timeout_seconds <= 0 or config.max_response_bytes < 1:
            raise ValueError("invalid adapter limits")
        self.config, self.transport = config, transport

    def search(self, request: SearchRequest) -> SearchOutcome:
        c = self.config
        try:
            request.validate(c.max_results)
        except ValueError as exc:
            return SearchOutcome(Outcome.INVALID_REQUEST, c.source_id, c.adapter_id,
                                 request.request_id, _now(), error_code=str(exc))
        params = {c.query_parameter: request.query, c.limit_parameter: str(request.limit)}
        if c.cursor_parameter and request.cursor:
            params[c.cursor_parameter] = request.cursor
        if c.domain_parameter and request.domains:
            params[c.domain_parameter] = " OR ".join(request.domains)
        params.update(request.filters)
        url = c.endpoint + ("&" if "?" in c.endpoint else "?") + urllib.parse.urlencode(params)
        headers = {"Accept": "application/json", "User-Agent": "state-machine-source-adapter/1.0"}
        headers.update(dict(c.static_headers))
        if c.auth_env_var:
            secret = os.environ.get(c.auth_env_var)
            if not secret:
                return SearchOutcome(Outcome.AUTH_REQUIRED, c.source_id, c.adapter_id,
                                     request.request_id, _now(), error_code="missing_secret")
            headers[c.auth_header] = c.auth_prefix + secret
        try:
            status, body, response_headers, final_url = self.transport(
                url, headers, c.timeout_seconds, c.max_response_bytes)
        except TimeoutError:
            return SearchOutcome(Outcome.TIMEOUT, c.source_id, c.adapter_id,
                                 request.request_id, _now(), error_code="timeout")
        except urllib.error.HTTPError as exc:
            return SearchOutcome(_http_outcome(exc.code), c.source_id, c.adapter_id,
                                 request.request_id, _now(), http_status=exc.code,
                                 error_code=f"http_{exc.code}")
        except Exception as exc:
            return SearchOutcome(Outcome.UNAVAILABLE, c.source_id, c.adapter_id,
                                 request.request_id, _now(), error_code=type(exc).__name__)
        if not 200 <= status < 300:
            return SearchOutcome(_http_outcome(status), c.source_id, c.adapter_id,
                                 request.request_id, _now(), http_status=status,
                                 error_code=f"http_{status}")
        final = urllib.parse.urlparse(final_url)
        if final.scheme != "https" or not final.hostname or final.hostname.lower() not in {
            h.lower() for h in c.allowed_hosts
        }:
            return SearchOutcome(Outcome.BLOCKED_BY_POLICY, c.source_id, c.adapter_id,
                                 request.request_id, _now(), http_status=status,
                                 error_code="redirect_host_not_allowlisted")
        if len(body) > c.max_response_bytes:
            return SearchOutcome(Outcome.TRUNCATED, c.source_id, c.adapter_id,
                                 request.request_id, _now(), http_status=status)
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return SearchOutcome(Outcome.INVALID_RESPONSE, c.source_id, c.adapter_id,
                                 request.request_id, _now(), error_code="invalid_json")
        raw = _path(payload, c.results_path)
        if not isinstance(raw, list):
            return SearchOutcome(Outcome.INVALID_RESPONSE, c.source_id, c.adapter_id,
                                 request.request_id, _now(), error_code="results_path_not_list")
        items = []
        for rank, record in enumerate(raw[:request.limit], 1):
            if isinstance(record, dict):
                items.append(SearchItem(
                    c.source_id, _str(_path(record, c.title_path)),
                    _str(_path(record, c.url_path)), _str(_path(record, c.snippet_path)),
                    _str(_path(record, c.published_path)) or None,
                    _str(_path(record, c.record_id_path)) or None, rank))
        cursor = _str(_path(payload, c.next_cursor_path)) or None
        warnings = ("provider returned more records than requested",) if len(raw) > request.limit else ()
        retry_after = response_headers.get("Retry-After") or response_headers.get("retry-after")
        if retry_after:
            warnings += (f"provider Retry-After: {retry_after}",)
        return SearchOutcome(Outcome.SUCCESS if items else Outcome.NO_RESULTS,
                             c.source_id, c.adapter_id, request.request_id, _now(),
                             tuple(items), cursor, status, warnings)


class FeedAdapter:
    """Read-only RSS/Atom adapter; item IDs and timestamps remain provider data."""
    def __init__(self, source_id: str, allowed_hosts: frozenset[str],
                 adapter_id: str = "rss-atom-v1", timeout_seconds: float = 15.0,
                 max_response_bytes: int = 2_000_000,
                 transport: Transport = _http_get) -> None:
        self.source_id, self.adapter_id = source_id, adapter_id
        self.allowed_hosts = {h.lower() for h in allowed_hosts}
        self.timeout_seconds, self.max_response_bytes = timeout_seconds, max_response_bytes
        self.transport = transport

    def poll(self, feed_url: str, request_id: str = "", limit: int = 50) -> SearchOutcome:
        p = urllib.parse.urlparse(feed_url)
        if p.scheme != "https" or not p.hostname or p.hostname.lower() not in self.allowed_hosts:
            return SearchOutcome(Outcome.BLOCKED_BY_POLICY, self.source_id, self.adapter_id,
                                 request_id, _now(), error_code="feed_host_not_allowed")
        try:
            status, body, headers, final_url = self.transport(
                feed_url, {"Accept": "application/atom+xml, application/rss+xml, application/xml"},
                self.timeout_seconds, self.max_response_bytes)
        except TimeoutError:
            return SearchOutcome(Outcome.TIMEOUT, self.source_id, self.adapter_id,
                                 request_id, _now(), error_code="timeout")
        except Exception as exc:
            return SearchOutcome(Outcome.UNAVAILABLE, self.source_id, self.adapter_id,
                                 request_id, _now(), error_code=type(exc).__name__)
        if not 200 <= status < 300:
            return SearchOutcome(_http_outcome(status), self.source_id, self.adapter_id,
                                 request_id, _now(), http_status=status)
        final = urllib.parse.urlparse(final_url)
        if final.scheme != "https" or not final.hostname or final.hostname.lower() not in self.allowed_hosts:
            return SearchOutcome(Outcome.BLOCKED_BY_POLICY, self.source_id, self.adapter_id,
                                 request_id, _now(), http_status=status,
                                 error_code="redirect_host_not_allowlisted")
        if len(body) > self.max_response_bytes:
            return SearchOutcome(Outcome.TRUNCATED, self.source_id, self.adapter_id,
                                 request_id, _now(), http_status=status)
        try:
            root = ET.fromstring(body)
        except ET.ParseError:
            return SearchOutcome(Outcome.INVALID_RESPONSE, self.source_id, self.adapter_id,
                                 request_id, _now(), error_code="invalid_xml")
        items = []
        for node in root.iter():
            if node.tag.rsplit("}", 1)[-1] not in {"item", "entry"}:
                continue
            fields = {child.tag.rsplit("}", 1)[-1]: child for child in list(node)}
            title = _str(fields.get("title").text if fields.get("title") is not None else "")
            summary_node = next((fields[k] for k in ("description", "summary", "content")
                                 if fields.get(k) is not None), None)
            summary = "".join(summary_node.itertext()).strip() if summary_node is not None else ""
            link_node = fields.get("link")
            link = (link_node.attrib.get("href", "") or _str(link_node.text)) if link_node is not None else ""
            id_node = next((fields[k] for k in ("id", "guid") if fields.get(k) is not None), None)
            record_id = _str(id_node.text) if id_node is not None else ""
            date_node = next((fields[k] for k in ("published", "pubDate", "updated")
                              if fields.get(k) is not None), None)
            published = _str(date_node.text) if date_node is not None else ""
            items.append(SearchItem(self.source_id, title, link, summary, published or None,
                                    record_id or None, len(items) + 1))
            if len(items) >= limit:
                break
        return SearchOutcome(Outcome.SUCCESS if items else Outcome.NO_RESULTS,
                             self.source_id, self.adapter_id, request_id, _now(),
                             tuple(items), http_status=status)


def same_underlying_source(left_lineage: str, right_lineage: str) -> bool:
    """Conservative exact-lineage check; missing lineage is never assumed independent."""
    return not left_lineage or not right_lineage or left_lineage == right_lineage

"""Purpose-limited, public/authorized individual-context research planner."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from typing import Iterable, List, Optional, Protocol, Sequence, Tuple


class IdentityStatus(str, Enum):
    VERIFIED = "verified"
    PROBABLE = "probable"
    AMBIGUOUS = "ambiguous"
    SELF_ASSERTED = "self_asserted"
    UNRESOLVED = "unresolved"


class Dimension(str, Enum):
    PROFESSIONAL = "relevant_public_professional_qualifications"
    PUBLIC_ROLE = "official_public_roles"
    PUBLIC_AFFILIATION = "relevant_public_organizational_affiliations"
    PUBLIC_COMMUNICATION = "public_statements_and_publications"
    PUBLIC_CIRCUMSTANCE = "relevant_public_events_and_circumstances"
    AUTHORIZED_RECORD = "explicitly_authorized_records"


@dataclass(frozen=True)
class ResearchPurpose:
    purpose_id: str
    question: str
    authority_basis: str
    scope_note: str
    approved_dimensions: Tuple[Dimension, ...]
    high_impact: bool = False


@dataclass(frozen=True)
class IndividualSubject:
    subject_id: str
    display_name: str
    identity_status: IdentityStatus
    public_professional_identifiers: Tuple[str, ...] = ()
    public_organization_identifiers: Tuple[str, ...] = ()
    relevant_topics: Tuple[str, ...] = ()


@dataclass(frozen=True)
class ResearchQuery:
    query_id: str
    family: str
    query: str
    rationale: str
    since: Optional[str] = None


@dataclass(frozen=True)
class ResearchResult:
    query_id: str
    url: str
    title: str
    publisher: Optional[str]
    published_at: Optional[str]
    retrieved_at: str
    snippet: str
    relationship_predicate: Optional[str] = None
    supports_claim: Optional[str] = None
    contradicts_claim: Optional[str] = None


class SearchAdapter(Protocol):
    def search(self, query: str, since: Optional[str]) -> Iterable[ResearchResult]:
        ...


@dataclass(frozen=True)
class ResearchPolicy:
    max_queries: int = 16
    default_recency_days: int = 730
    require_review_for_ambiguous_identity: bool = True
    require_review_for_high_impact: bool = True


def plan_individual_queries(
    subject: IndividualSubject,
    purpose: ResearchPurpose,
    policy: ResearchPolicy = ResearchPolicy(),
    now: Optional[datetime] = None,
) -> Tuple[ResearchQuery, ...]:
    if not purpose.question.strip() or not purpose.authority_basis.strip() or not purpose.scope_note.strip():
        raise ValueError("A specific question, authority/legitimate basis, and scope are required.")
    if not purpose.approved_dimensions:
        raise ValueError("At least one relevant, approved research dimension is required.")
    if policy.require_review_for_ambiguous_identity and subject.identity_status in {IdentityStatus.AMBIGUOUS, IdentityStatus.UNRESOLVED}:
        return ()

    reference = now or datetime.utcnow()
    since = (reference - timedelta(days=policy.default_recency_days)).date().isoformat()
    queries: List[ResearchQuery] = []
    name = " ".join(subject.display_name.split()).strip()

    def add(family: str, query: str, rationale: str) -> None:
        if query.strip() and len(queries) < policy.max_queries:
            queries.append(ResearchQuery(
                query_id=f"{subject.subject_id}-{len(queries)+1:02d}",
                family=family,
                query=query,
                rationale=rationale,
                since=since,
            ))

    # Identity context is deliberately limited to public professional identifiers.
    if subject.identity_status == IdentityStatus.VERIFIED:
        for identifier in subject.public_professional_identifiers:
            if Dimension.PROFESSIONAL in purpose.approved_dimensions:
                add("identity_public_professional_context", f'"{name}" "{identifier}"', "Cross-check public professional identity in the stated scope.")

    if Dimension.PROFESSIONAL in purpose.approved_dimensions:
        add("professional_qualifications", f'"{name}" qualifications expertise publications', "Find relevant public professional qualifications and work.")
    if Dimension.PUBLIC_ROLE in purpose.approved_dimensions:
        add("public_roles", f'"{name}" official role appointment public duties', "Verify relevant public roles and their dates.")
    if Dimension.PUBLIC_AFFILIATION in purpose.approved_dimensions:
        for organization in subject.public_organization_identifiers:
            add("public_affiliation", f'"{name}" "{organization}" official affiliation role', "Verify a specific, relevant public organizational relationship; no guilt-by-association inference.")
    if Dimension.PUBLIC_COMMUNICATION in purpose.approved_dimensions:
        add("public_communications", f'"{name}" public statement interview publication', "Find communications intentionally made public and preserve attribution distinctions.")
    if Dimension.PUBLIC_CIRCUMSTANCE in purpose.approved_dimensions:
        for topic in subject.relevant_topics:
            add("public_circumstance", f'"{name}" "{topic}" documented public event circumstances', "Research only the documented circumstance relevant to the registered purpose.")

    return tuple(queries)


def execute_individual_research(
    subject: IndividualSubject,
    purpose: ResearchPurpose,
    adapter: SearchAdapter,
    policy: ResearchPolicy = ResearchPolicy(),
    now: Optional[datetime] = None,
) -> dict:
    if policy.require_review_for_high_impact and purpose.high_impact:
        return {"status": "held_for_human_review", "subject_id": subject.subject_id, "purpose_id": purpose.purpose_id, "queries": [], "results": []}
    if policy.require_review_for_ambiguous_identity and subject.identity_status in {IdentityStatus.AMBIGUOUS, IdentityStatus.UNRESOLVED}:
        return {"status": "held_identity_ambiguous", "subject_id": subject.subject_id, "purpose_id": purpose.purpose_id, "queries": [], "results": []}

    queries = plan_individual_queries(subject, purpose, policy, now)
    results: List[ResearchResult] = []
    seen_urls = set()
    for query in queries:
        for result in adapter.search(query.query, query.since):
            canonical = result.url.split("#", 1)[0].split("?", 1)[0].rstrip("/").lower()
            if canonical in seen_urls:
                continue
            seen_urls.add(canonical)
            results.append(result)

    return {
        "status": "completed",
        "subject_id": subject.subject_id,
        "purpose_id": purpose.purpose_id,
        "identity_status": subject.identity_status.value,
        "scope": purpose.scope_note,
        "queries": [q.__dict__ for q in queries],
        "results": [r.__dict__ for r in results],
        "human_review_required": True,
        "limitations": [
            "Public search results do not establish identity unless independently verified.",
            "Association does not imply endorsement, agreement, responsibility, or wrongdoing.",
            "Public communications are not private communications and quotation is not endorsement.",
            "No sensitive personal attributes or private-life dossier is produced.",
            "Absence of results is not evidence that a characteristic, relationship, or event does not exist.",
        ],
    }

import unittest
from datetime import datetime

from individual_research import (
    Dimension, IdentityStatus, IndividualSubject, ResearchPolicy,
    ResearchPurpose, ResearchResult, execute_individual_research,
    plan_individual_queries,
)


class FakeSearch:
    def __init__(self):
        self.calls = []

    def search(self, query, since):
        self.calls.append((query, since))
        return [ResearchResult("q", "https://example.org/source", "Public source", "Example", "2026-01-01", "2026-12-27", "Public snippet")]


def purpose(dimensions, high_impact=False):
    return ResearchPurpose("p1", "Verify relevant public professional background", "documented review purpose", "Only public professional and role-related facts", tuple(dimensions), high_impact)


class IndividualResearchTests(unittest.TestCase):
    def test_ambiguous_identity_holds_all_searches(self):
        subject = IndividualSubject("s1", "Alex Smith", IdentityStatus.AMBIGUOUS)
        self.assertEqual(plan_individual_queries(subject, purpose([Dimension.PROFESSIONAL])), ())
        adapter = FakeSearch()
        result = execute_individual_research(subject, purpose([Dimension.PROFESSIONAL]), adapter)
        self.assertEqual(result["status"], "held_identity_ambiguous")
        self.assertEqual(adapter.calls, [])

    def test_verified_identity_allows_only_approved_dimensions(self):
        subject = IndividualSubject("s2", "Alex Example", IdentityStatus.VERIFIED, public_professional_identifiers=("Example University",), public_organization_identifiers=("Example Board",), relevant_topics=("public appointment",))
        queries = plan_individual_queries(subject, purpose([Dimension.PUBLIC_ROLE]))
        self.assertTrue(queries)
        self.assertTrue(all(q.family == "public_roles" for q in queries))

    def test_association_search_requires_explicit_dimension(self):
        subject = IndividualSubject("s3", "Jordan Example", IdentityStatus.VERIFIED, public_organization_identifiers=("Public Council",))
        self.assertEqual(plan_individual_queries(subject, purpose([Dimension.PUBLIC_ROLE])), ())

    def test_high_impact_requires_human_review_before_search(self):
        subject = IndividualSubject("s4", "Casey Example", IdentityStatus.VERIFIED)
        adapter = FakeSearch()
        result = execute_individual_research(subject, purpose([Dimension.PROFESSIONAL], True), adapter)
        self.assertEqual(result["status"], "held_for_human_review")
        self.assertEqual(adapter.calls, [])

    def test_query_budget_is_enforced(self):
        subject = IndividualSubject("s5", "Taylor Example", IdentityStatus.VERIFIED, public_professional_identifiers=("Org",))
        policy = ResearchPolicy(max_queries=1)
        queries = plan_individual_queries(subject, purpose([Dimension.PROFESSIONAL]), policy)
        self.assertEqual(len(queries), 1)

    def test_missing_purpose_is_rejected(self):
        subject = IndividualSubject("s6", "Morgan Example", IdentityStatus.VERIFIED)
        invalid = ResearchPurpose("p", "", "basis", "scope", (Dimension.PROFESSIONAL,))
        with self.assertRaises(ValueError):
            plan_individual_queries(subject, invalid)

    def test_results_are_deduplicated_and_scope_is_reported(self):
        subject = IndividualSubject("s7", "Robin Example", IdentityStatus.VERIFIED)
        adapter = FakeSearch()
        result = execute_individual_research(subject, purpose([Dimension.PUBLIC_COMMUNICATION]), adapter)
        self.assertEqual(len(result["results"]), 1)
        self.assertIn("scope", result)


if __name__ == "__main__":
    unittest.main()

import unittest
from datetime import datetime, timezone

from search_pipeline import (
    IncomingCommunication, PipelinePolicy, SearchResult, SenderClass,
    TriggerMode, execute_pipeline, plan_queries,
)


class FakeSearch:
    def __init__(self, results=()):
        self.results = list(results)
        self.calls = []

    def search(self, query, domains, since):
        self.calls.append((query, tuple(domains), since))
        return self.results


class SearchPipelineTests(unittest.TestCase):
    def test_unknown_sender_does_not_trigger_identity_expansion(self):
        msg = IncomingCommunication("c1", "2026-12-27T12:00:00Z", "hash", sender_label="Unknown", topics=("water policy",))
        queries = plan_queries(msg)
        self.assertFalse(any(q.family == "sender_public_provenance" for q in queries))
        self.assertTrue(any(q.family == "topic_context" for q in queries))

    def test_verified_public_sender_can_trigger_sender_search(self):
        msg = IncomingCommunication("c2", "2026-12-27T12:00:00Z", "hash", sender_class=SenderClass.VERIFIED_PUBLIC, sender_public_identifier="Example Agency", sender_public_domains=("example.gov",))
        queries = plan_queries(msg, TriggerMode.SENDER_ONLY)
        self.assertEqual(len(queries), 1)
        self.assertEqual(queries[0].family, "sender_public_provenance")
        self.assertEqual(queries[0].domains, ("example.gov",))

    def test_claimed_unverified_sender_is_not_searched_by_default(self):
        msg = IncomingCommunication("c3", "2026-12-27T12:00:00Z", "hash", sender_class=SenderClass.CLAIMED_UNVERIFIED, sender_public_identifier="Claimed Official")
        queries = plan_queries(msg, TriggerMode.SENDER_ONLY)
        self.assertEqual(queries, ())

    def test_claims_generate_supporting_and_counter_queries(self):
        msg = IncomingCommunication("c4", "2026-12-27T12:00:00Z", "hash", claims=("The bridge is closed",))
        queries = plan_queries(msg, TriggerMode.CLAIM_CHECK)
        self.assertEqual([q.family for q in queries], ["claim_verification", "counter_evidence"])

    def test_high_impact_is_held_before_search(self):
        msg = IncomingCommunication("c5", "2026-12-27T12:00:00Z", "hash", impact="critical", topics=("public health",))
        adapter = FakeSearch()
        result = execute_pipeline(msg, adapter, now=datetime(2026, 12, 27, tzinfo=timezone.utc))
        self.assertEqual(result["status"], "held_for_human_review")
        self.assertEqual(adapter.calls, [])

    def test_search_run_records_queries_and_results(self):
        msg = IncomingCommunication("c6", "2026-12-27T12:00:00Z", "hash", topics=("river level",))
        item = SearchResult("q", "https://example.org/report?utm_source=x", "Report", "Example", "2026-12-26", "2026-12-27", "Snippet")
        adapter = FakeSearch([item])
        result = execute_pipeline(msg, adapter)
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["queries"])
        self.assertEqual(len(result["results"]), 1)
        self.assertEqual(result["results"][0]["title"], "Report")

    def test_duplicate_tracking_url_is_deduplicated(self):
        msg = IncomingCommunication("c7", "2026-12-27T12:00:00Z", "hash", topics=("energy",))
        a = SearchResult("q1", "https://www.example.org/report?utm=x", "Report", "Example", None, "now", "A")
        b = SearchResult("q2", "https://example.org/report#section", "Report", "Example", None, "now", "B")
        adapter = FakeSearch([a, b])
        result = execute_pipeline(msg, adapter)
        self.assertEqual(len(result["results"]), 1)

    def test_recency_window_is_based_on_policy_days_before_receipt(self):
        msg = IncomingCommunication("c9", "2026-12-27T12:00:00Z", "hash", topics=("topic",))
        queries = plan_queries(msg, policy=PipelinePolicy(default_recency_days=30))
        self.assertEqual(queries[0].since, "2026-11-27")

    def test_url_deduplication_does_not_depend_on_source_group_label(self):
        msg = IncomingCommunication("c10", "2026-12-27T12:00:00Z", "hash", topics=("topic",))
        a = SearchResult("q1", "https://example.org/report", "Report", "Example", None, "now", "A", source_group="group-a")
        b = SearchResult("q2", "https://example.org/report?ref=copy", "Report", "Example", None, "now", "B", source_group="group-b")
        result = execute_pipeline(msg, FakeSearch([a, b]))
        self.assertEqual(len(result["results"]), 1)

    def test_query_budget_is_enforced(self):
        msg = IncomingCommunication("c8", "2026-12-27T12:00:00Z", "hash", topics=("a", "b", "c"), claims=("x", "y"))
        queries = plan_queries(msg, policy=PipelinePolicy(max_queries=3))
        self.assertEqual(len(queries), 3)


if __name__ == "__main__":
    unittest.main()

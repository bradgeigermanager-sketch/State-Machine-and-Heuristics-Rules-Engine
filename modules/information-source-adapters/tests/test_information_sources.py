import json
import pathlib
import unittest

from schema_interop import (\n    ConversionClass, ConversionProfile, SchemaDescriptor, SchemaField,\n    SchemaRegistry, assess_conversion, compare_schemas, require_conversion_approval,\n)\n\nfrom information_sources import (
    AdapterRegistration, AdapterRegistry, FeedAdapter, JSONSearchAdapter,
    JSONSearchConfig, Outcome, SearchRequest, plan_search, same_underlying_source,
)


def fake_transport(payload, status=200, final_url="https://api.example.test/search"):
    def transport(url, headers, timeout, max_bytes):
        return status, payload, {}, final_url
    return transport


class FormatRegistryTests(unittest.TestCase):
    def test_format_registry_is_valid_and_backend_unknown_is_explicit(self):
        path = pathlib.Path(__file__).parents[1] / "data-format-registry.example.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], "1.0.0")
        self.assertGreater(len(data["format_families"]), 0)
        self.assertGreater(len(data["database_families"]), 0)
        for source in data["provider_profiles"]:
            self.assertIn("exchange_formats", source)
            self.assertIn("storage_profile", source)
            self.assertIn("technology", source["storage_profile"])
            self.assertIn("confidence", source["storage_profile"])


class RegistryTests(unittest.TestCase):
    def test_duplicate_source_rejected(self):
        item = AdapterRegistration("s", "a", frozenset({"search"}), frozenset({"research"}))
        registry = AdapterRegistry([item])
        with self.assertRaises(ValueError):
            registry.register(item)

    def test_terms_and_security_reviews_gate_search(self):
        registry = AdapterRegistry([AdapterRegistration(
            "s", "a", frozenset({"search"}), frozenset({"research"}),
            active=True, requires_approval=False, terms_reviewed=False, security_reviewed=True)])
        plan = plan_search(registry, SearchRequest("research", "topic"), ["s"])
        self.assertEqual(plan.eligible_source_ids, ())
        self.assertEqual(plan.decisions[0].decision, "BLOCKED_BY_POLICY")

    def test_approval_does_not_bypass_inactive_state(self):
        registry = AdapterRegistry([AdapterRegistration(
            "s", "a", frozenset({"search"}), frozenset({"research"}),
            active=False, requires_approval=True, terms_reviewed=True, security_reviewed=True)])
        plan = plan_search(registry, SearchRequest("research", "topic"), ["s"],
                           approvals=frozenset({"s"}))
        self.assertEqual(plan.decisions[0].decision, "BLOCKED_BY_POLICY")


class JSONAdapterTests(unittest.TestCase):
    def config(self, **changes):
        values = dict(source_id="test.search", adapter_id="json-v1",
                      endpoint="https://api.example.test/search",
                      allowed_hosts=frozenset({"api.example.test"}),
                      results_path="results", title_path="name", url_path="link",
                      snippet_path="summary", next_cursor_path="next")
        values.update(changes)
        return JSONSearchConfig(**values)

    def test_normalizes_results_and_cursor(self):
        payload = json.dumps({"results":[{"name":"A","link":"https://example.test/a",
                                          "summary":"snippet"}],"next":"cursor-2"}).encode()
        result = JSONSearchAdapter(self.config(), fake_transport(payload)).search(
            SearchRequest("research", "query", request_id="r1"))
        self.assertEqual(result.status, Outcome.SUCCESS)
        self.assertEqual(result.items[0].title, "A")
        self.assertEqual(result.next_cursor, "cursor-2")
        self.assertEqual(result.items[0].rank, 1)

    def test_empty_results_are_not_false(self):
        result = JSONSearchAdapter(self.config(), fake_transport(b'{"results":[]}')).search(
            SearchRequest("research", "query"))
        self.assertEqual(result.status, Outcome.NO_RESULTS)
        self.assertEqual(result.items, ())

    def test_invalid_response_shape(self):
        result = JSONSearchAdapter(self.config(), fake_transport(b'{"results":{}}')).search(
            SearchRequest("research", "query"))
        self.assertEqual(result.status, Outcome.INVALID_RESPONSE)

    def test_rate_limit(self):
        result = JSONSearchAdapter(self.config(), fake_transport(b'{}', 429)).search(
            SearchRequest("research", "query"))
        self.assertEqual(result.status, Outcome.RATE_LIMITED)

    def test_missing_secret_stops_before_transport(self):
        called = []
        adapter = JSONSearchAdapter(self.config(auth_env_var="MISSING_TEST_SECRET"),
                                    lambda *args: called.append(args))
        result = adapter.search(SearchRequest("research", "query"))
        self.assertEqual(result.status, Outcome.AUTH_REQUIRED)
        self.assertEqual(called, [])

    def test_endpoint_must_be_allowlisted_https(self):
        with self.assertRaises(ValueError):
            JSONSearchAdapter(self.config(endpoint="http://api.example.test/search"))
        with self.assertRaises(ValueError):
            JSONSearchAdapter(self.config(endpoint="https://untrusted.example/search"))


class FeedTests(unittest.TestCase):
    def test_atom_entry(self):
        xml = b'''<feed xmlns="http://www.w3.org/2005/Atom">
        <entry><id>tag:example,1</id><title>Release</title>
        <link href="https://example.test/release"/><summary>New release</summary>
        <updated>2026-12-01T00:00:00Z</updated></entry></feed>'''
        adapter = FeedAdapter("feed", frozenset({"feeds.example.test"}),
                              transport=fake_transport(xml, final_url="https://feeds.example.test/releases.xml"))
        result = adapter.poll("https://feeds.example.test/releases.xml")
        self.assertEqual(result.status, Outcome.SUCCESS)
        self.assertEqual(result.items[0].provider_record_id, "tag:example,1")

    def test_unlisted_feed_host_blocked(self):
        adapter = FeedAdapter("feed", frozenset({"feeds.example.test"}))
        self.assertEqual(adapter.poll("https://elsewhere.example/feed").status,
                         Outcome.BLOCKED_BY_POLICY)


class LineageTests(unittest.TestCase):
    def test_copies_are_not_independent(self):
        self.assertTrue(same_underlying_source("article:1", "article:1"))
        self.assertFalse(same_underlying_source("paper:2", "article:1"))

    def test_missing_lineage_is_not_independent(self):
        self.assertTrue(same_underlying_source("", "article:1"))


if __name__ == "__main__":
    unittest.main()

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from nexus_v6_6_research_engine import (
    NexusV66DuckDuckGoProvider,
    NexusV66ResearchIntegration,
)


class FakeResponse:
    def __init__(self, body):
        self.body = body

    def read(self, size=-1):
        return self.body[:size]

    def close(self):
        pass


class FakeOpener:
    def __init__(self, body):
        self.body = body
        self.last_request = None
        self.last_timeout = None

    def open(self, request, timeout):
        self.last_request = request
        self.last_timeout = timeout
        return FakeResponse(self.body)


class FakeRegistry:
    def __init__(self):
        self.providers = {}

    def register(self, name, provider):
        self.providers[name] = provider
        return {"status": "REGISTERED", "provider": name}

    def search(self, provider_name, query, allow_live=False):
        if allow_live is not True:
            return {"status": "LIVE_RESEARCH_DISABLED"}

        provider = self.providers.get(provider_name)
        if provider is None:
            return {"status": "PROVIDER_NOT_REGISTERED"}

        return provider.search(query)


class FakeHub:
    def __init__(self):
        self.advanced = type(
            "Advanced",
            (),
            {"research": FakeRegistry()},
        )()

    def research_search(self, provider_name, query, allow_live=False):
        return self.advanced.research.search(
            provider_name,
            query,
            allow_live,
        )


class ResearchEngineTests(unittest.TestCase):

    def setUp(self):
        self.html = b"""
        <html><body>
          <a class="result__a"
             href="https://example.com/research">Example Research</a>
          <a class="result__snippet">
             A safe test research snippet.
          </a>
          <a class="result__a"
             href="http://127.0.0.1/private">Local Address</a>
          <a class="result__a"
             href="https://example.org/second">Second Source</a>
          <a class="result__snippet">Second source snippet.</a>
        </body></html>
        """
        self.opener = FakeOpener(self.html)
        self.provider = NexusV66DuckDuckGoProvider(
            opener=self.opener
        )

    def test_health_interface(self):
        self.assertEqual(
            self.provider.health()["status"],
            "READY",
        )

    def test_query_validation(self):
        self.assertEqual(
            self.provider.search("")["status"],
            "INVALID_QUERY",
        )
        self.assertEqual(
            self.provider.search("x" * 2001)["status"],
            "QUERY_TOO_LARGE",
        )

    def test_extracts_safe_results(self):
        result = self.provider.search("test query")
        self.assertEqual(result["status"], "RESULTS_RECEIVED")
        self.assertEqual(result["count"], 2)
        self.assertIn(
            "safe test research snippet",
            result["results"][0]["snippet"],
        )
        self.assertEqual(
            result["results"][0]["url"],
            "https://example.com/research",
        )
        self.assertFalse(
            result["results"][0]["content_fetched"]
        )

    def test_request_uses_fixed_https_endpoint(self):
        self.provider.search("test query")
        self.assertTrue(
            self.opener.last_request.full_url.startswith(
                "https://html.duckduckgo.com/html/"
            )
        )
        self.assertEqual(self.opener.last_timeout, 12)

    def test_live_research_requires_opt_in(self):
        result = self.provider.search("test query")
        self.assertEqual(result["status"], "RESULTS_RECEIVED")

        hub = FakeHub()
        integration = NexusV66ResearchIntegration(
            hub,
            provider=self.provider,
        )
        blocked = integration.search("test query")
        self.assertEqual(
            blocked["status"],
            "LIVE_RESEARCH_DISABLED",
        )

    def test_hub_integration(self):
        hub = FakeHub()
        integration = NexusV66ResearchIntegration(
            hub,
            provider=self.provider,
        )
        result = integration.search(
            "test query",
            allow_live=True,
        )
        self.assertEqual(result["status"], "RESULTS_RECEIVED")
        self.assertEqual(result["count"], 2)
        self.assertEqual(
            integration.health()["status"],
            "CONNECTED",
        )

    def test_private_and_non_https_urls_rejected(self):
        unsafe = [
            "http://example.com",
            "https://127.0.0.1/private",
            "https://localhost/private",
            "https://192.168.1.1/",
            "https://10.0.0.1/",
        ]
        for url in unsafe:
            self.assertIsNone(
                self.provider._safe_result_url(url),
                msg=url,
            )

    def test_automatic_memory_and_execution_remain_disabled(self):
        result = self.provider.search("test query")
        self.assertFalse(result["automatic_memory_write"])
        self.assertFalse(result["execution_allowed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

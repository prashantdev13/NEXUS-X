import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from nexus_v6_6_research_engine import NexusV66DuckDuckGoProvider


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

    def open(self, request, timeout=None):
        return FakeResponse(self.body)


class ProviderResponseValidationTests(unittest.TestCase):

    def make_provider(self, html):
        provider = NexusV66DuckDuckGoProvider(timeout=2, max_results=5)
        provider.opener = FakeOpener(html.encode("utf-8"))
        return provider

    def test_bot_challenge_is_reported_as_blocked(self):
        html = """
        <div class="anomaly-modal__modal">
        Unfortunately, bots use DuckDuckGo too.
        </div>
        <form id="challenge-form"></form>
        """
        result = self.make_provider(html).search("test query")

        self.assertEqual(result["status"], "PROVIDER_BLOCKED")
        self.assertEqual(result["count"], 0)
        self.assertFalse(result["research_performed"])
        self.assertFalse(result["automatic_memory_write"])
        self.assertFalse(result["execution_allowed"])

    def test_empty_response_is_not_success(self):
        result = self.make_provider(
            "<html><body>Empty response</body></html>"
        ).search("test query")

        self.assertEqual(result["status"], "NO_RESULTS")
        self.assertEqual(result["count"], 0)
        self.assertFalse(result["research_performed"])

    def test_safety_flags_remain_disabled(self):
        result = self.make_provider(
            "<html><body>Empty response</body></html>"
        ).search("test query")

        self.assertFalse(result["source_pages_fetched"])
        self.assertFalse(result["automatic_memory_write"])
        self.assertFalse(result["execution_allowed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

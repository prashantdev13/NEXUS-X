import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V6_DIR = Path(__file__).resolve().parent

for item in (ROOT / "22_AGENT_PLATFORM_V5", ROOT / "22_AGENT_PLATFORM_V4", ROOT / "14_MODEL_CENTER", V6_DIR):
    value = str(item)
    if value not in sys.path:
        sys.path.insert(0, value)

from nexus_x_v6_5_unified_hub import NexusXUnifiedPlatformV65Hub


class FakeFacade:
    def health(self):
        return {"status": "READY"}


class FakeMemory:
    def __init__(self):
        self.items = []

    def health(self):
        return {"status": "ONLINE"}

    def remember(self, content, category="development", tags=None, source="test"):
        self.items.append({
            "content": content,
            "category": category,
            "tags": tags or [],
            "source": source,
        })
        return {"status": "SAVED", "count": len(self.items)}

    def recall(self, query="", category=None, tags=None, limit=10):
        found = [
            item for item in self.items
            if not query or query.lower() in item["content"].lower()
        ]
        return {"status": "OK", "results": found[:limit]}


class FakeResearch:
    def health(self):
        return {
            "status": "NOT_CONNECTED",
            "live_research": False,
            "network_access": False,
        }

    def prepare(self, query):
        return {
            "status": "REQUEST_PREPARED",
            "query": query,
            "research_performed": False,
            "provider_connected": False,
        }


class FakeConnector:
    def __init__(self):
        self.status_calls = 0
        self.request_calls = 0

    def check_status(self):
        self.status_calls += 1
        return {"status": "OFFLINE"}

    def _request(self, endpoint, method="GET", payload=None):
        self.request_calls += 1
        return {"response": "fake response"}


class UnifiedHubTests(unittest.TestCase):
    def setUp(self):
        self.memory = FakeMemory()
        self.connector = FakeConnector()
        self.hub = NexusXUnifiedPlatformV65Hub(
            project_root=ROOT,
            secure_facade=FakeFacade(),
            memory_adapter=self.memory,
            research_agent=FakeResearch(),
            connector=self.connector,
        )

    def test_unified_hub_initializes(self):
        self.assertEqual(self.hub.VERSION, "6.5.1")
        self.assertIsNotNone(self.hub.runtime)
        self.assertIsNotNone(self.hub.advanced)

    def test_health_does_not_check_live_ai_by_default(self):
        result = self.hub.health()
        self.assertEqual(result["ai"]["status"], "NOT_CHECKED")
        self.assertEqual(self.connector.status_calls, 0)
        self.assertEqual(self.connector.request_calls, 0)

    def test_combined_self_test(self):
        result = self.hub.self_test()
        self.assertEqual(result["status"], "PASS", result)
        self.assertEqual(result["tests_passed"], result["tests_total"])

    def test_research_is_preparation_only(self):
        result = self.hub.prepare_research("NEXUS test query")
        self.assertEqual(result["status"], "PREPARATION_ONLY")
        self.assertIs(result["research_performed"], False)
        self.assertIs(result["provider_connected"], False)

    def test_ai_live_call_disabled_by_default(self):
        result = self.hub.generate_text("test-model", "hello")
        self.assertEqual(result["status"], "LIVE_CALL_DISABLED")
        self.assertEqual(self.connector.status_calls, 0)
        self.assertEqual(self.connector.request_calls, 0)

    def test_memory_requires_explicit_approval(self):
        result = self.hub.remember_exchange("prompt", "response")
        self.assertEqual(result["status"], "APPROVAL_REQUIRED")
        self.assertEqual(len(self.memory.items), 0)

    def test_approved_memory_exchange(self):
        result = self.hub.remember_exchange(
            "approved prompt", "approved response", approved=True
        )
        self.assertEqual(result["status"], "SAVED")
        self.assertEqual(len(self.memory.items), 1)

    def test_context_recall(self):
        self.memory.remember("NEXUS context sample")
        result = self.hub.build_context(query="NEXUS")
        self.assertIn("context", result)
        self.assertGreaterEqual(len(result["context"]), 1)

    def test_research_live_call_disabled(self):
        result = self.hub.research_search("missing-provider", "query")
        self.assertEqual(result["status"], "LIVE_RESEARCH_DISABLED")

    def test_execution_and_file_application_remain_disabled(self):
        self.assertIs(self.hub.EXECUTION_ALLOWED, False)
        self.assertIs(self.hub.FILE_APPLICATION_ALLOWED, False)


if __name__ == "__main__":
    unittest.main(verbosity=2)

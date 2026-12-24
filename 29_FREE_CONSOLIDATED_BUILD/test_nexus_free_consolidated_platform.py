import unittest
from pathlib import Path

from nexus_free_consolidated_platform import NexusFreeConsolidatedPlatform


class FakeConnector:
    def __init__(self):
        self.calls = 0

    def check_status(self):
        return {"status": "ONLINE", "models": [{"name": "fake"}]}

    def generate_text(self, model, prompt):
        self.calls += 1
        return {"status": "RESPONSE_RECEIVED",
                "response": "NEXUS TEST RESPONSE"}


class FakeDeveloper:
    def submit_task(self, **kwargs):
        return {"status": "AWAITING_HUMAN_APPROVAL"}


class PlatformTests(unittest.TestCase):
    def setUp(self):
        self.ai = FakeConnector()
        self.index_count = [0]

        def build_index(root):
            self.index_count[0] += 1
            return {"records": [{"name": "sample.py", "content": "NEXUS"}]}

        def search_index(index, query, limit=10):
            return {"status": "OK", "results": index["records"][:limit]}

        self.core = NexusFreeConsolidatedPlatform(
            Path(__file__).resolve().parents[1],
            connector=self.ai,
            developer=FakeDeveloper(),
            index_builder=build_index,
            index_searcher=search_index
        )

    def test_safety_defaults(self):
        safety = self.core.safety_status()
        self.assertFalse(safety["code_execution"])
        self.assertFalse(safety["file_application"])
        self.assertFalse(safety["automatic_memory_write"])

    def test_live_ai_requires_opt_in(self):
        result = self.core.ask_ai("fake", "hello")
        self.assertEqual(result["status"], "LIVE_AI_OPT_IN_REQUIRED")
        self.assertEqual(self.ai.calls, 0)

    def test_ai_connector(self):
        result = self.core.ask_ai("fake", "hello", allow_live=True)
        self.assertEqual(result["status"], "RESPONSE_RECEIVED")
        self.assertEqual(self.ai.calls, 1)

    def test_development_requires_opt_in(self):
        result = self.core.develop_task("task", "fake", "draft.py")
        self.assertEqual(result["status"], "LIVE_AI_OPT_IN_REQUIRED")

    def test_development_never_executes(self):
        result = self.core.develop_task(
            "task", "fake", "draft.py", allow_live=True
        )
        self.assertEqual(result["status"], "AWAITING_HUMAN_APPROVAL")
        self.assertFalse(result["execution_allowed"])
        self.assertFalse(result["file_application_allowed"])

    def test_knowledge_search(self):
        result = self.core.search_knowledge("NEXUS")
        self.assertEqual(result["status"], "OK")
        self.assertEqual(self.index_count[0], 1)

    def test_knowledge_cache(self):
        self.core.search_knowledge("NEXUS")
        self.core.search_knowledge("NEXUS")
        self.assertEqual(self.index_count[0], 1)

    def test_invalid_limit(self):
        result = self.core.search_knowledge("NEXUS", True)
        self.assertEqual(result["status"], "INVALID_LIMIT")

    def test_health(self):
        result = self.core.health()
        self.assertEqual(result["status"], "ONLINE")
        self.assertEqual(result["research"], "NOT_CONNECTED")


if __name__ == "__main__":
    unittest.main(verbosity=2)

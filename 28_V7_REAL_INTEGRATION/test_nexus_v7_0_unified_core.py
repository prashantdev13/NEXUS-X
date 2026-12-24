import unittest
from pathlib import Path

from nexus_v7_0_unified_core import NexusV70UnifiedCore


class FakeAI:
    def __init__(self):
        self.calls = 0

    def check_status(self):
        return {"status": "ONLINE", "models": [{"name": "fake-model"}]}

    def generate_text(self, model, prompt):
        self.calls += 1
        return {
            "status": "RESPONSE_RECEIVED",
            "model": model,
            "response": "FAKE RESPONSE",
            "execution_allowed": False,
        }


class FakeDeveloper:
    def __init__(self):
        self.calls = 0

    def health(self):
        return {"status": "ONLINE"}

    def submit_task(self, **kwargs):
        self.calls += 1
        return {
            "status": "AWAITING_HUMAN_APPROVAL",
            "execution_allowed": False,
            "file_application_allowed": False,
        }


class UnifiedCoreTests(unittest.TestCase):
    def setUp(self):
        self.ai = FakeAI()
        self.dev = FakeDeveloper()
        self.index_builds = 0

        def build_index(root):
            self.index_builds += 1
            return {"records": [{"name": "demo.py", "content": "NEXUS knowledge"}]}

        def search_index(index, query, limit=10):
            return {
                "status": "OK",
                "results": index["records"][:limit],
            }

        self.core = NexusV70UnifiedCore(
            project_root=Path(__file__).resolve().parents[1],
            ai_connector=self.ai,
            self_development=self.dev,
            index_builder=build_index,
            index_searcher=search_index,
        )

    def test_health_reports_safety_defaults(self):
        result = self.core.health()
        self.assertEqual(result["status"], "ONLINE")
        self.assertFalse(result["execution_allowed"])
        self.assertFalse(result["file_application_allowed"])
        self.assertFalse(result["automatic_memory_write"])

    def test_ai_requires_explicit_opt_in(self):
        result = self.core.ask_ai("fake-model", "hello")
        self.assertEqual(result["status"], "LIVE_AI_OPT_IN_REQUIRED")
        self.assertEqual(self.ai.calls, 0)

    def test_ai_call_uses_connector_after_opt_in(self):
        result = self.core.ask_ai("fake-model", "hello", allow_live=True)
        self.assertEqual(result["status"], "RESPONSE_RECEIVED")
        self.assertEqual(self.ai.calls, 1)
        self.assertFalse(result["execution_allowed"])

    def test_development_requires_explicit_opt_in(self):
        result = self.core.develop_task(
            "Create a safe draft",
            "fake-model",
            "candidate.py",
        )
        self.assertEqual(result["status"], "LIVE_AI_OPT_IN_REQUIRED")
        self.assertEqual(self.dev.calls, 0)

    def test_development_returns_approval_state(self):
        result = self.core.develop_task(
            "Create a safe draft",
            "fake-model",
            "candidate.py",
            allow_live=True,
        )
        self.assertEqual(result["status"], "AWAITING_HUMAN_APPROVAL")
        self.assertFalse(result["execution_allowed"])
        self.assertFalse(result["file_application_allowed"])
        self.assertEqual(self.dev.calls, 1)

    def test_knowledge_index_is_cached_in_memory(self):
        first = self.core.search_knowledge("NEXUS")
        second = self.core.search_knowledge("knowledge")
        self.assertEqual(first["status"], "OK")
        self.assertEqual(second["status"], "OK")
        self.assertEqual(self.index_builds, 1)

    def test_invalid_knowledge_limit_rejected(self):
        result = self.core.search_knowledge("NEXUS", limit=True)
        self.assertEqual(result["status"], "INVALID_LIMIT")

    def test_research_does_not_fake_success(self):
        result = self.core.research_search("test", allow_live=True)
        self.assertEqual(result["status"], "PROVIDER_NOT_CONNECTED")
        self.assertFalse(result["research_performed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "22_AGENT_PLATFORM_V5"))

from nexus_x_v6_5_advanced_integration import (
    NexusV65RequestValidator,
    NexusV65AIConnector,
    NexusV65MemoryBridge,
    NexusV65ResearchRegistry,
    NexusXUnifiedPlatformV65,
)

from nexus_v5_project_memory_v1 import NexusV5ProjectMemoryV1
from nexus_x_v6_unified_platform import NexusV6MemoryAdapter


class FakeConnector:
    def check_status(self):
        return {
            "status": "ONLINE",
            "models": [{"name": "test-model"}],
        }

    def _request(self, endpoint, method="GET", payload=None):
        return {
            "response": "Test response",
            "done": True,
        }


class FakeResearchProvider:
    def health(self):
        return {"status": "ONLINE"}

    def search(self, query):
        return {
            "results": [{
                "title": "Test result",
                "url": "https://example.com",
                "snippet": "Provider contract test",
            }]
        }


class V65IntegrationTests(unittest.TestCase):

    def test_request_validation_accepts_valid_request(self):
        valid, reason = NexusV65RequestValidator.validate_ai_request({
            "model": "test-model",
            "prompt": "Hello",
        })
        self.assertTrue(valid)
        self.assertEqual(reason, "VALID")

    def test_request_validation_rejects_invalid_request(self):
        valid, reason = NexusV65RequestValidator.validate_ai_request({
            "model": "bad model!",
            "prompt": "Hello",
        })
        self.assertFalse(valid)
        self.assertEqual(reason, "INVALID_MODEL_CHARACTERS")

    def test_response_validation_rejects_bad_response(self):
        valid, reason = NexusV65RequestValidator.validate_ai_response({
            "response": 123,
        })
        self.assertFalse(valid)
        self.assertEqual(reason, "MISSING_RESPONSE_TEXT")

    def test_ai_connector_blocks_live_call_by_default(self):
        ai = NexusV65AIConnector(FakeConnector())
        result = ai.generate_text("test-model", "Hello")
        self.assertEqual(result["status"], "LIVE_CALL_DISABLED")

    def test_ai_connector_contract_with_test_transport(self):
        ai = NexusV65AIConnector(FakeConnector())
        result = ai.generate_text(
            "test-model",
            "Hello",
            allow_live=True,
        )
        self.assertEqual(result["status"], "RESPONSE_RECEIVED")
        self.assertEqual(result["response"], "Test response")

    def test_real_memory_store_and_v6_adapter(self):
        scratch_parent = ROOT / "23_UNIFIED_PLATFORM_V6"

        with tempfile.TemporaryDirectory(
            prefix="nexus_v65_memory_test_",
            dir=str(scratch_parent),
        ) as temporary_root:
            store = NexusV5ProjectMemoryV1(
                Path(temporary_root) / "memory_root"
            )
            adapter = NexusV6MemoryAdapter(store)
            bridge = NexusV65MemoryBridge(adapter)

            saved = adapter.remember(
                "V6.5 memory integration test",
                category="testing",
                tags=["v65", "integration"],
                source="test_suite",
            )

            self.assertEqual(saved["status"], "SAVED")

            recalled = bridge.build_context(
                query="V6.5 memory integration test",
                category="testing",
                tags=["integration"],
                limit=5,
            )

            self.assertEqual(recalled["status"], "OK")
            self.assertEqual(recalled["count"], 1)

    def test_memory_bridge_requires_explicit_approval(self):
        scratch_parent = ROOT / "23_UNIFIED_PLATFORM_V6"

        with tempfile.TemporaryDirectory(
            prefix="nexus_v65_approval_test_",
            dir=str(scratch_parent),
        ) as temporary_root:
            store = NexusV5ProjectMemoryV1(
                Path(temporary_root) / "memory_root"
            )
            adapter = NexusV6MemoryAdapter(store)
            bridge = NexusV65MemoryBridge(adapter)

            result = bridge.remember_exchange(
                "prompt",
                "response",
                approved=False,
            )

            self.assertEqual(result["status"], "APPROVAL_REQUIRED")
            self.assertFalse(
                Path(temporary_root, "memory_root", "data",
                     "project_memory.jsonl").exists()
            )

    def test_research_registry_requires_live_opt_in(self):
        registry = NexusV65ResearchRegistry()
        registry.register("test", FakeResearchProvider())

        result = registry.search("test", "sample query")
        self.assertEqual(result["status"], "LIVE_RESEARCH_DISABLED")

    def test_research_provider_contract(self):
        registry = NexusV65ResearchRegistry()
        registry.register("test", FakeResearchProvider())

        result = registry.search(
            "test",
            "sample query",
            allow_live=True,
        )

        self.assertEqual(result["status"], "RESULTS_RECEIVED")
        self.assertEqual(len(result["results"]), 1)

    def test_hub_initializes_without_live_ai_or_research(self):
        hub = NexusXUnifiedPlatformV65(connector=FakeConnector())
        result = hub.health()

        self.assertEqual(result["version"], "6.5.0")
        self.assertFalse(result["execution_allowed"])
        self.assertEqual(result["ai"]["status"], "NOT_CHECKED")
        self.assertEqual(result["research"]["status"], "NOT_CONNECTED")

    def test_hub_self_test(self):
        hub = NexusXUnifiedPlatformV65(connector=FakeConnector())
        result = hub.self_test()

        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["passed"], result["total"])


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        V65IntegrationTests
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    print("\nLIVE AI TEST: SKIPPED (no local runtime request)")
    print("LIVE RESEARCH TEST: SKIPPED (no external provider request)")
    print("MEMORY TEST: REAL V5 STORE + V6 ADAPTER")

    sys.exit(0 if result.wasSuccessful() else 1)

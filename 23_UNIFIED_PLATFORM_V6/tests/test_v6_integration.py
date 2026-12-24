import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nexus_x_v6_unified_platform import (
    NexusXUnifiedPlatformV6,
    NexusV6MemoryAdapter,
)


class FakeMemory:
    def __init__(self):
        self.records = []

    def remember(self, category, content):
        record = {
            "id": str(len(self.records) + 1),
            "category": category,
            "content": content,
            "timestamp": "test"
        }
        self.records.append(record)
        return {"status": "SAVED", "memory_id": record["id"]}

    def recall(self, category=None, limit=50):
        records = self.records
        if category is not None:
            records = [
                item for item in records
                if item["category"] == category
            ]
        return records[-limit:]

    def health(self):
        return {"status": "ONLINE"}


class V6IntegrationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.platform = NexusXUnifiedPlatformV6()

    def test_01_platform_version(self):
        self.assertEqual(self.platform.VERSION, "6.0.0")

    def test_02_execution_disabled(self):
        self.assertIs(self.platform.EXECUTION_ALLOWED, False)

    def test_03_project_root(self):
        self.assertEqual(self.platform.project_root, ROOT.resolve())

    def test_04_legacy_runtime_initialized(self):
        self.assertIsInstance(
            self.platform.legacy_runtime_result, dict
        )
        self.assertIn(
            self.platform.legacy_runtime_result.get("status"),
            ("INITIALIZED", "ALREADY_INITIALIZED")
        )

    def test_05_development_engine_connected(self):
        self.assertIsNotNone(self.platform.engine)

    def test_06_memory_adapter_compatible(self):
        self.assertIsNotNone(self.platform.memory)
        for method in ("remember", "recall", "get_stats"):
            self.assertTrue(
                callable(getattr(self.platform.memory, method, None))
            )

    def test_07_memory_adapter_store_and_recall(self):
        adapter = NexusV6MemoryAdapter(FakeMemory())

        saved = adapter.remember(
            "V6 integration test record",
            category="testing",
            tags=["v6", "integration"]
        )

        self.assertEqual(saved.get("status"), "SAVED")

        recalled = adapter.recall(
            query="integration",
            category="testing",
            tags=["v6"],
            limit=10
        )

        self.assertEqual(recalled.get("count"), 1)
        self.assertIn(
            "V6 integration test record",
            recalled["results"][0]["content"]
        )

    def test_08_memory_statistics(self):
        adapter = NexusV6MemoryAdapter(FakeMemory())
        adapter.remember("Test statistics", category="testing")

        stats = adapter.get_stats()

        self.assertEqual(stats.get("status"), "OK")
        self.assertEqual(stats.get("total_memories"), 1)

    def test_09_research_interface_is_honest(self):
        result = self.platform.prepare_research(
            "NEXUS X integration test"
        )

        self.assertEqual(result.get("status"), "REQUEST_PREPARED")
        self.assertFalse(result.get("research_performed"))
        self.assertFalse(result.get("provider_connected"))

    def test_10_engine_rejects_parent_path(self):
        with self.assertRaises(ValueError):
            self.platform.engine._safe_path("../outside_test.py")

    def test_11_health_reports_execution_disabled(self):
        result = self.platform.health()
        self.assertIs(result.get("execution_allowed"), False)

    def test_12_self_test(self):
        result = self.platform.self_test()
        self.assertEqual(result.get("status"), "PASS", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)

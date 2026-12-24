import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import unittest

from nexus_x_v6_3_integration_hub import (
    NexusXUnifiedPlatformV63,
)


class FakeFacade:
    def health(self):
        return {
            "status": "READY",
            "legacy_platform_connected": True,
            "dual_approval_required": True,
            "file_application_allowed": False,
            "code_execution_allowed": False,
        }

    def create_code_draft(self, task, model, relative_path):
        return {"status": "AWAITING_DUAL_HUMAN_APPROVAL"}

    def approve_draft(self, approval_id, approved):
        return {"status": "DUAL_APPROVED" if approved else "DUAL_APPROVAL_REJECTED"}


class FakeMemory:
    def health(self):
        return {"status": "ONLINE"}

    def remember(self, content, category, tags, source):
        return {"status": "SAVED", "content": content}

    def recall(self, query, category, tags, limit):
        return {"status": "OK", "count": 1, "results": []}


class FakeResearch:
    def health(self):
        return {
            "status": "NOT_CONNECTED",
            "live_research": False,
        }

    def prepare(self, query):
        return {
            "status": "REQUEST_PREPARED",
            "query": query,
            "research_performed": False,
        }


class FakeConnector:
    def check_status(self):
        return {"status": "OFFLINE"}


class V63IntegrationTests(unittest.TestCase):

    def setUp(self):
        self.platform = NexusXUnifiedPlatformV63(
            secure_facade=FakeFacade(),
            memory=FakeMemory(),
            research_agent=FakeResearch(),
            connector=FakeConnector(),
        )

    def test_version(self):
        self.assertEqual(self.platform.VERSION, "6.3.0")

    def test_health_does_not_check_ai_by_default(self):
        report = self.platform.health()
        self.assertEqual(report["ai"]["status"], "NOT_CHECKED")

    def test_execution_and_file_application_disabled(self):
        report = self.platform.health()
        self.assertFalse(report["code_execution_allowed"])
        self.assertFalse(report["file_application_allowed"])

    def test_file_application_is_blocked(self):
        result = self.platform.apply_approved_draft("approval-1")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["file_modified"])

    def test_draft_delegates_to_secure_facade(self):
        result = self.platform.create_code_draft(
            "Create a safe test draft",
            "test-model",
            "sample.py",
        )
        self.assertEqual(
            result["status"],
            "AWAITING_DUAL_HUMAN_APPROVAL",
        )

    def test_approval_delegates_to_secure_facade(self):
        result = self.platform.approve_draft("approval-1", True)
        self.assertEqual(result["status"], "DUAL_APPROVED")

    def test_invalid_approval_rejected(self):
        result = self.platform.approve_draft("approval-1", "yes")
        self.assertEqual(result["status"], "REJECTED")

    def test_memory_adapter_delegation(self):
        saved = self.platform.remember_context("test memory")
        recalled = self.platform.recall_context("test")
        self.assertEqual(saved["status"], "SAVED")
        self.assertEqual(recalled["status"], "OK")

    def test_research_reports_preparation_only(self):
        result = self.platform.prepare_research("test query")
        self.assertEqual(result["status"], "REQUEST_PREPARED")
        self.assertFalse(result["research_performed"])

    def test_self_test(self):
        report = self.platform.self_test()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["tests_passed"], 7)


if __name__ == "__main__":
    unittest.main(verbosity=2)


import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "23_UNIFIED_PLATFORM_V6"))

from nexus_v6_security_coordinator import NexusV6SecurityCoordinator


class FakeSecurityAdapter:
    def __init__(self):
        self.request = None
        self.resolution = None

    def request_sensitive_action(self, task_id, action, resource=None):
        self.request = {
            "task_id": task_id,
            "action": action,
            "resource": resource,
        }
        return {"status": "PENDING", "approval_id": "FAKE-001"}

    def resolve_approval(self, approval_id, approved):
        self.resolution = {
            "approval_id": approval_id,
            "approved": approved,
        }
        return {"status": "APPROVED_RECORDED" if approved else "REJECTED"}


class SecurityCoordinatorTests(unittest.TestCase):

    def setUp(self):
        self.adapter = FakeSecurityAdapter()
        self.coordinator = NexusV6SecurityCoordinator(
            project_root=ROOT,
            security_adapter=self.adapter,
        )

    def test_health_keeps_execution_disabled(self):
        result = self.coordinator.health()
        self.assertEqual(result["status"], "READY")
        self.assertFalse(result["execution_allowed"])

    def test_valid_file_change_requests_security_approval(self):
        result = self.coordinator.request_file_change(
            "TEST-TASK-001",
            "23_UNIFIED_PLATFORM_V6/sample.py",
        )
        self.assertEqual(result["status"], "SECURITY_REQUEST_SUBMITTED")
        self.assertEqual(
            self.adapter.request["action"],
            "modify_project_file",
        )
        self.assertFalse(result["file_modified"])

    def test_parent_traversal_is_rejected(self):
        with self.assertRaises(ValueError):
            self.coordinator.request_file_change(
                "TEST-TASK-002",
                "../outside.py",
            )

    def test_absolute_path_is_rejected(self):
        with self.assertRaises(ValueError):
            self.coordinator.request_file_change(
                "TEST-TASK-003",
                str(ROOT / "outside.py"),
            )

    def test_approval_decision_is_forwarded(self):
        result = self.coordinator.resolve_file_change(
            "FAKE-001",
            True,
        )
        self.assertEqual(result["status"], "SECURITY_DECISION_SUBMITTED")
        self.assertTrue(self.adapter.resolution["approved"])
        self.assertFalse(result["execution_allowed"])
        self.assertFalse(result["file_modified"])

    def test_rejection_is_forwarded(self):
        result = self.coordinator.resolve_file_change(
            "FAKE-002",
            False,
        )
        self.assertFalse(self.adapter.resolution["approved"])
        self.assertFalse(result["execution_allowed"])

    def test_invalid_approval_value_is_rejected(self):
        with self.assertRaises(ValueError):
            self.coordinator.resolve_file_change("FAKE-003", "yes")

    def test_invalid_task_id_is_rejected(self):
        with self.assertRaises(ValueError):
            self.coordinator.request_file_change(
                "",
                "23_UNIFIED_PLATFORM_V6/sample.py",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)

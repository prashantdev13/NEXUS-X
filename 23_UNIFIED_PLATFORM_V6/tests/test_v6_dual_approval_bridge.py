import unittest
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "23_UNIFIED_PLATFORM_V6"))

from nexus_v6_dual_approval_bridge import NexusV6DualApprovalBridge


class FakeEngine:
    def __init__(self, root):
        self.root = Path(root)
        self.approvals = {
            "ENGINE-001": {"draft_id": "DRAFT-001", "status": "PENDING"},
            "ENGINE-002": {"draft_id": "DRAFT-002", "status": "PENDING"},
            "ENGINE-003": {"draft_id": "DRAFT-003", "status": "PENDING"},
        }
        self.drafts = {
            "DRAFT-001": {
                "task_id": "TASK-001",
                "path": str(self.root / "safe.py"),
            },
            "DRAFT-002": {
                "task_id": "TASK-002",
                "path": str(self.root / "safe2.py"),
            },
            "DRAFT-003": {
                "task_id": "TASK-003",
                "path": str(self.root / "safe3.py"),
            },
        }

    def approve(self, approval_id):
        item = self.approvals[approval_id]
        if item["status"] != "PENDING":
            raise ValueError("Not pending")
        item["status"] = "APPROVED"
        return {"status": "APPROVED"}


class FakeSecurityCoordinator:
    def __init__(self, status="APPROVAL_PENDING", decision="APPROVED_RECORDED"):
        self.status = status
        self.decision = decision
        self.requested = []
        self.resolved = []

    def request_file_change(self, task_id, target_path):
        self.requested.append((task_id, target_path))
        return {
            "security_result": {
                "status": self.status,
                "approval_id": "SECURITY-001",
            }
        }

    def resolve_file_change(self, approval_id, approved):
        self.resolved.append((approval_id, approved))
        return {"security_result": {"status": self.decision}}


class DualApprovalTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.engine = FakeEngine(self.root)
        self.security = FakeSecurityCoordinator()
        self.bridge = NexusV6DualApprovalBridge(
            self.engine,
            self.security,
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_health_execution_disabled(self):
        result = self.bridge.health()
        self.assertEqual(result["status"], "READY")
        self.assertFalse(result["execution_allowed"])

    def test_request_creates_security_mapping(self):
        result = self.bridge.request_dual_approval("ENGINE-001")
        self.assertEqual(result["status"], "DUAL_APPROVAL_PENDING")
        self.assertEqual(
            self.bridge.approval_map["ENGINE-001"]["security_approval_id"],
            "SECURITY-001",
        )
        self.assertEqual(self.security.requested[0][0], "TASK-001")

    def test_security_request_failure_blocks_mapping(self):
        self.security.status = "BLOCKED"
        result = self.bridge.request_dual_approval("ENGINE-001")
        self.assertEqual(result["status"], "REJECTED")
        self.assertNotIn("ENGINE-001", self.bridge.approval_map)

    def test_engine_not_pending_is_rejected(self):
        self.engine.approvals["ENGINE-001"]["status"] = "APPROVED"
        result = self.bridge.request_dual_approval("ENGINE-001")
        self.assertEqual(result["reason"], "ENGINE_APPROVAL_NOT_PENDING")

    def test_security_approval_required_before_engine_approval(self):
        self.bridge.request_dual_approval("ENGINE-001")
        result = self.bridge.approve_dual("ENGINE-001", True)
        self.assertEqual(result["status"], "DUAL_APPROVED")
        self.assertEqual(self.engine.approvals["ENGINE-001"]["status"], "APPROVED")
        self.assertFalse(result["execution_allowed"])
        self.assertFalse(result["file_modified"])

    def test_security_failure_keeps_engine_pending(self):
        self.security.decision = "REJECTED"
        self.bridge.request_dual_approval("ENGINE-001")
        result = self.bridge.approve_dual("ENGINE-001", True)
        self.assertEqual(result["status"], "REJECTED")
        self.assertEqual(self.engine.approvals["ENGINE-001"]["status"], "PENDING")

    def test_human_rejection_does_not_approve_engine(self):
        self.bridge.request_dual_approval("ENGINE-001")
        result = self.bridge.approve_dual("ENGINE-001", False)
        self.assertEqual(result["status"], "DUAL_APPROVAL_REJECTED")
        self.assertEqual(self.engine.approvals["ENGINE-001"]["status"], "PENDING")

    def test_duplicate_request_is_rejected(self):
        self.bridge.request_dual_approval("ENGINE-001")
        result = self.bridge.request_dual_approval("ENGINE-001")
        self.assertEqual(result["reason"], "DUPLICATE_REQUEST")

    def test_unknown_engine_approval_is_rejected(self):
        result = self.bridge.request_dual_approval("UNKNOWN")
        self.assertEqual(result["status"], "REJECTED")

    def test_invalid_decision_is_rejected(self):
        self.bridge.request_dual_approval("ENGINE-001")
        result = self.bridge.approve_dual("ENGINE-001", "yes")
        self.assertEqual(result["reason"], "INVALID_DECISION")


if __name__ == "__main__":
    unittest.main(verbosity=2)

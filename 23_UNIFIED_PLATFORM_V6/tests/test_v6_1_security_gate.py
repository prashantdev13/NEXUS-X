import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

for folder in (ROOT, ROOT.parent):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from nexus_x_v6_1_unified_platform import NexusXUnifiedPlatformV61


class FakeEngine:

    def __init__(self, root):
        self.root = Path(root)
        self.approvals = {
            "engine-1": {
                "draft_id": "draft-1",
                "status": "PENDING",
            }
        }
        self.drafts = {
            "draft-1": {
                "task_id": "task-1",
                "path": str(self.root / "new_file.py"),
            }
        }
        self.apply_calls = 0

    def approve(self, approval_id):
        self.approvals[approval_id]["status"] = "APPROVED"
        return {"status": "APPROVED"}

    def apply_approved_draft(self, approval_id):
        self.apply_calls += 1
        return {"status": "CREATED", "execution_performed": False}


class FakeSecurityCoordinator:

    def __init__(self, root):
        self.project_root = Path(root)
        self.decision = "APPROVED_RECORDED"

    def request_file_change(self, task_id, target_path):
        return {
            "security_result": {
                "status": "APPROVAL_PENDING",
                "approval_id": "security-1",
            }
        }

    def resolve_file_change(self, approval_id, approved):
        return {
            "security_result": {
                "status": (
                    self.decision if approved else "REJECTED"
                )
            }
        }


class V61SecurityGateTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.engine = FakeEngine(self.root)
        self.security = FakeSecurityCoordinator(self.root)

        class FakePlatform:
            project_root = self.root

            def __init__(inner_self):
                inner_self.engine = self.engine

            def create_code_draft(inner_self, **kwargs):
                return {"status": "NOT_USED"}

        self.platform = FakePlatform()

        self.app = NexusXUnifiedPlatformV61(
            platform=self.platform,
            security_coordinator=self.security,
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_security_bridge_initializes(self):
        self.assertIsNotNone(self.app.bridge)

    def test_security_approval_precedes_engine_approval(self):
        request = self.app.bridge.request_dual_approval("engine-1")
        self.assertEqual(request["status"], "DUAL_APPROVAL_PENDING")
        self.assertEqual(self.engine.approvals["engine-1"]["status"], "PENDING")

        result = self.app.approve_draft("engine-1", True)

        self.assertEqual(result["status"], "DUAL_APPROVED")
        self.assertEqual(self.engine.approvals["engine-1"]["status"], "APPROVED")

    def test_rejection_does_not_approve_engine(self):
        self.app.bridge.request_dual_approval("engine-1")

        result = self.app.approve_draft("engine-1", False)

        self.assertEqual(result["status"], "DUAL_APPROVAL_REJECTED")
        self.assertEqual(self.engine.approvals["engine-1"]["status"], "PENDING")

    def test_file_creation_disabled_by_default(self):
        self.app.bridge.request_dual_approval("engine-1")
        self.app.approve_draft("engine-1", True)

        result = self.app.apply_approved_draft("engine-1")

        self.assertEqual(result["status"], "FILE_CREATION_DISABLED")
        self.assertEqual(self.engine.apply_calls, 0)

    def test_execution_always_disabled(self):
        self.assertFalse(self.app.EXECUTION_ALLOWED)
        self.assertFalse(self.app.health()["execution_allowed"])

    def test_unapproved_draft_cannot_be_applied(self):
        result = self.app.apply_approved_draft("engine-1")
        self.assertEqual(result["status"], "FILE_CREATION_DISABLED")
        self.assertEqual(self.engine.apply_calls, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

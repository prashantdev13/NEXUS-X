import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parents[1]
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from nexus_x_v6_2_secure_facade import NexusXUnifiedPlatformV62


class FakeLegacyPlatform:
    def __init__(self):
        self.apply_called = False
        self.create_called = False
        self.approve_called = False

    def health(self):
        return {"status": "READY"}

    def create_code_draft(self, task, model, relative_path):
        self.create_called = True
        return {"status": "AWAITING_DUAL_HUMAN_APPROVAL"}

    def approve_draft(self, approval_id, approved):
        self.approve_called = True
        return {"status": "DUAL_APPROVED" if approved else "DUAL_APPROVAL_REJECTED"}

    def apply_approved_draft(self, approval_id):
        self.apply_called = True
        return {"status": "APPLIED"}


class V62SecureFacadeTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeLegacyPlatform()
        self.platform = NexusXUnifiedPlatformV62(
            legacy_platform=self.fake
        )

    def test_health_disables_file_creation_and_execution(self):
        result = self.platform.health()
        self.assertEqual(result["status"], "READY")
        self.assertFalse(result["file_creation_allowed"])
        self.assertFalse(result["code_execution_allowed"])

    def test_draft_request_delegates(self):
        result = self.platform.create_code_draft(
            "test task", "test model", "drafts/test.py"
        )
        self.assertEqual(
            result["status"], "AWAITING_DUAL_HUMAN_APPROVAL"
        )
        self.assertTrue(self.fake.create_called)

    def test_dual_approval_delegates(self):
        result = self.platform.approve_draft("approval-1", True)
        self.assertEqual(result["status"], "DUAL_APPROVED")
        self.assertTrue(self.fake.approve_called)

    def test_file_application_is_always_blocked(self):
        result = self.platform.apply_approved_draft("approval-1")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(self.fake.apply_called)

    def test_invalid_approval_decision_rejected(self):
        result = self.platform.approve_draft("approval-1", "yes")
        self.assertEqual(result["status"], "REJECTED")
        self.assertFalse(self.fake.approve_called)

    def test_self_test(self):
        result = self.platform.self_test()
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["tests_passed"], 6)


if __name__ == "__main__":
    unittest.main(verbosity=2)

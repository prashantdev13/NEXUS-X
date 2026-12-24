import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT / "22_AGENT_PLATFORM_V5"))
sys.path.insert(0, str(ROOT / "23_UNIFIED_PLATFORM_V6"))

from nexus_v5_engine import NexusV5Engine
from nexus_v6_security_coordinator import NexusV6SecurityCoordinator
from nexus_v6_dual_approval_bridge_v2 import NexusV6DualApprovalBridgeV2


class RealSecurityIntegrationTests(unittest.TestCase):

    def setUp(self):
        self.engine = NexusV5Engine(project_root=ROOT)
        self.security = NexusV6SecurityCoordinator(
            project_root=ROOT
        )
        self.bridge = NexusV6DualApprovalBridgeV2(
            self.engine,
            self.security,
        )

        self.probe_relative_path = (
            "23_UNIFIED_PLATFORM_V6/_nexus_v6_integration_probe.py"
        )
        self.probe_path = ROOT / self.probe_relative_path

        self.assertFalse(
            self.probe_path.exists(),
            "Safety check: integration probe target already exists",
        )

    def create_pending_engine_approval(self):
        task = self.engine.prepare_task(
            "Integration test: approval only, no file creation"
        )

        draft = self.engine.prepare_code_draft(
            task_id=task["task_id"],
            relative_path=self.probe_relative_path,
            code="# In-memory integration test draft only\n",
        )

        self.assertEqual(draft["status"], "DRAFT_READY")

        approval = self.engine.request_approval(
            draft["draft_id"]
        )

        self.assertEqual(approval["status"], "PENDING")
        return approval["approval_id"]

    def test_real_security_adapter_initializes(self):
        self.assertEqual(
            type(self.security.security_adapter).__name__,
            "SecurityRuntimeAdapterV5",
        )
        self.assertFalse(
            self.security.security_adapter.execution_allowed
        )

    def test_real_security_request_creates_pending_approval(self):
        engine_approval_id = self.create_pending_engine_approval()

        result = self.bridge.request_dual_approval(
            engine_approval_id
        )

        self.assertEqual(
            result["status"],
            "DUAL_APPROVAL_PENDING",
        )
        self.assertEqual(
            result["security_target"],
            self.probe_relative_path,
        )
        self.assertEqual(
            self.engine.approvals[engine_approval_id]["status"],
            "PENDING",
        )
        self.assertFalse(self.probe_path.exists())

    def test_real_security_approval_then_engine_approval(self):
        engine_approval_id = self.create_pending_engine_approval()

        request = self.bridge.request_dual_approval(
            engine_approval_id
        )
        self.assertEqual(request["status"], "DUAL_APPROVAL_PENDING")

        result = self.bridge.approve_dual(
            engine_approval_id,
            True,
        )

        self.assertEqual(result["status"], "DUAL_APPROVED")
        self.assertEqual(
            result["security_result"]["status"],
            "APPROVED_RECORDED",
        )
        self.assertEqual(
            self.engine.approvals[engine_approval_id]["status"],
            "APPROVED",
        )
        self.assertFalse(result["execution_allowed"])
        self.assertFalse(result["file_modified"])
        self.assertFalse(self.probe_path.exists())

    def test_real_security_rejection_keeps_engine_pending(self):
        engine_approval_id = self.create_pending_engine_approval()

        request = self.bridge.request_dual_approval(
            engine_approval_id
        )
        self.assertEqual(request["status"], "DUAL_APPROVAL_PENDING")

        result = self.bridge.approve_dual(
            engine_approval_id,
            False,
        )

        self.assertEqual(
            result["status"],
            "DUAL_APPROVAL_REJECTED",
        )
        self.assertEqual(
            self.engine.approvals[engine_approval_id]["status"],
            "PENDING",
        )
        self.assertFalse(self.probe_path.exists())

    def test_outside_project_draft_is_rejected(self):
        task = self.engine.prepare_task("Outside project path test")

        # V5 Engine must reject traversal before any Security request.
        with self.assertRaisesRegex(ValueError, "Parent traversal is blocked"):
            self.engine.prepare_code_draft(
                task_id=task["task_id"],
                relative_path="22_AGENT_PLATFORM_V5/../outside_probe.py",
                code="# Never applied\n",
            )

        self.assertEqual(len(self.engine.approvals), 0)
        self.assertFalse(self.probe_path.exists())
    def test_execution_remains_disabled(self):
        self.assertFalse(
            NexusV6DualApprovalBridgeV2.EXECUTION_ALLOWED
        )
        self.assertFalse(
            self.engine.EXECUTION_ALLOWED
        )
        self.assertFalse(
            self.security.security_adapter.execution_allowed
        )
        self.assertFalse(self.probe_path.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)


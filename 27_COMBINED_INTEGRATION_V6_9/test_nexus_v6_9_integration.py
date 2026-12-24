import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "26_CENTRAL_ORCHESTRATION_V6_8"))

from nexus_v6_8_central_orchestrator import NexusV68CentralOrchestrator
from nexus_v6_9_integration_controller import NexusV69IntegrationController
from nexus_v6_9_compatibility_audit import NexusV69CompatibilityAudit
from nexus_v6_9_dashboard import NexusV69Dashboard


class TestNexusV69(unittest.TestCase):
    def setUp(self):
        self.core = NexusV68CentralOrchestrator()
        self.controller = NexusV69IntegrationController(self.core)

    def test_adapter_registration(self):
        result = self.controller.register_adapter(
            "CodingAdapter", ["coding"], "test/coding.py"
        )
        self.assertEqual(result["status"], "REGISTERED")

    def test_duplicate_adapter_rejected(self):
        self.controller.register_adapter("A", ["coding"], "a.py")
        result = self.controller.register_adapter("A", ["coding"], "a.py")
        self.assertEqual(result["reason"], "DUPLICATE_ADAPTER")

    def test_invalid_adapter_rejected(self):
        result = self.controller.register_adapter("", ["coding"], "a.py")
        self.assertEqual(result["status"], "REJECTED")

    def test_task_routing_candidates(self):
        self.controller.register_adapter("CodingAdapter", ["coding"], "a.py")
        result = self.controller.plan_task("Prepare draft", "coding")
        self.assertEqual(result["adapter_candidates"], ["CodingAdapter"])

    def test_missing_adapter_reported(self):
        result = self.controller.plan_task("Find information", "research")
        self.assertEqual(result["integration_status"], "NO_ADAPTER_AVAILABLE")

    def test_invalid_task_priority_rejected(self):
        result = self.controller.plan_task("Task", "coding", 99)
        self.assertEqual(result["reason"], "INVALID_PRIORITY")

    def test_approval_request(self):
        task = self.controller.plan_task("Prepare draft", "coding")
        approval = self.controller.request_approval(
            task["task_id"], "Human review"
        )
        self.assertEqual(approval["status"], "PENDING")

    def test_approval_acceptance(self):
        task = self.controller.plan_task("Prepare draft", "coding")
        approval = self.controller.request_approval(
            task["task_id"], "Review"
        )
        result = self.controller.resolve_approval(
            approval["approval_id"], True
        )
        self.assertEqual(result["status"], "APPROVED")

    def test_approval_denial(self):
        task = self.controller.plan_task("Prepare draft", "coding")
        approval = self.controller.request_approval(
            task["task_id"], "Review"
        )
        result = self.controller.resolve_approval(
            approval["approval_id"], False
        )
        self.assertEqual(result["status"], "DENIED")

    def test_approval_cannot_be_resolved_twice(self):
        task = self.controller.plan_task("Prepare draft", "coding")
        approval = self.controller.request_approval(
            task["task_id"], "Review"
        )
        self.controller.resolve_approval(approval["approval_id"], True)
        result = self.controller.resolve_approval(
            approval["approval_id"], False
        )
        self.assertEqual(result["reason"], "ALREADY_RESOLVED")

    def test_unknown_task_rejected(self):
        result = self.controller.request_approval("unknown", "Review")
        self.assertEqual(result["reason"], "TASK_NOT_FOUND")

    def test_safe_defaults(self):
        health = self.controller.health()
        self.assertFalse(health["live_adapter_execution"])
        self.assertFalse(health["code_execution_allowed"])
        self.assertFalse(health["file_application_allowed"])
        self.assertFalse(health["automatic_memory_write"])

    def test_compatibility_audit_read_only(self):
        result = NexusV69CompatibilityAudit(ROOT).run()
        self.assertTrue(result["read_only"])
        self.assertEqual(result["total"], 8)
        self.assertTrue(all(
            not item["executed"]
            for item in result["components"].values()
        ))

    def test_dashboard(self):
        audit = NexusV69CompatibilityAudit(ROOT)
        dashboard = NexusV69Dashboard(self.controller, audit)
        result = dashboard.snapshot()
        self.assertEqual(result["version"], "6.9.0")
        self.assertFalse(result["code_execution"])

    def test_dashboard_text(self):
        dashboard = NexusV69Dashboard(
            self.controller, NexusV69CompatibilityAudit(ROOT)
        )
        self.assertIn("NEXUS X V6.9 DASHBOARD", dashboard.render_text())


if __name__ == "__main__":
    unittest.main(verbosity=2)

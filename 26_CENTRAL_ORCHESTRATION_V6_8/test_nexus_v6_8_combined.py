import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from nexus_v6_8_central_orchestrator import NexusV68CentralOrchestrator
from nexus_v6_8_integration_layer import NexusV68IntegrationLayer
from nexus_v6_8_dashboard import NexusV68Dashboard


class TestNexusV68Combined(unittest.TestCase):
    def setUp(self):
        self.core = NexusV68CentralOrchestrator()

    def test_agent_registration(self):
        result = self.core.registry.register("CodingAgent", ["coding"])
        self.assertEqual(result["status"], "REGISTERED")

    def test_duplicate_agent_rejected(self):
        self.core.registry.register("CodingAgent", ["coding"])
        result = self.core.registry.register("CodingAgent", ["coding"])
        self.assertEqual(result["reason"], "DUPLICATE_AGENT")

    def test_capability_matching(self):
        self.core.registry.register("ResearchAgent", ["research"])
        self.assertEqual(
            self.core.registry.find_agents("research"), ["ResearchAgent"]
        )

    def test_task_creation(self):
        self.core.registry.register("CodingAgent", ["coding"])
        task = self.core.submit_task("Prepare a code draft", "coding")
        self.assertEqual(task["status"], "READY")
        self.assertFalse(task["execution_performed"])

    def test_missing_agent_waits(self):
        task = self.core.submit_task("Research a topic", "research")
        self.assertEqual(task["status"], "WAITING_FOR_AGENT")

    def test_empty_task_rejected(self):
        self.assertEqual(
            self.core.submit_task("", "coding")["reason"], "EMPTY_TASK"
        )

    def test_invalid_priority_rejected(self):
        self.assertEqual(
            self.core.submit_task("Task", "coding", 9)["reason"],
            "INVALID_PRIORITY",
        )

    def test_task_tracking(self):
        task = self.core.submit_task("Test task", "testing")
        self.assertIsNotNone(self.core.get_task(task["task_id"]))

    def test_dispatch_is_not_implemented(self):
        self.assertFalse(self.core.health()["dispatch_enabled"])

    def test_safe_defaults(self):
        health = self.core.health()
        self.assertFalse(health["code_execution_allowed"])
        self.assertFalse(health["file_application_allowed"])
        self.assertFalse(health["automatic_memory_write"])

    def test_integration_discovery_is_read_only(self):
        layer = NexusV68IntegrationLayer(ROOT)
        result = layer.health()
        self.assertFalse(result["live_integration"])
        self.assertEqual(result["total_components"], 8)

    def test_dashboard_snapshot(self):
        layer = NexusV68IntegrationLayer(ROOT)
        dashboard = NexusV68Dashboard(self.core, layer)
        result = dashboard.snapshot()
        self.assertEqual(result["version"], "6.8.0")
        self.assertFalse(result["execution_allowed"])

    def test_dashboard_text(self):
        layer = NexusV68IntegrationLayer(ROOT)
        dashboard = NexusV68Dashboard(self.core, layer)
        self.assertIn("NEXUS X DASHBOARD", dashboard.render_text())

    def test_self_test(self):
        self.assertEqual(self.core.self_test()["status"], "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)

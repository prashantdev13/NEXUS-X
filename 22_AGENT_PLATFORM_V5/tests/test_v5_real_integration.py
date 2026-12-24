import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nexus_v5_engine import NexusV5Engine
from nexus_v5_developer_v2 import NexusV5DeveloperV2


class SimulatedConnector:

    def __init__(self, code, status="DRAFT_GENERATED"):
        self.code = code
        self.status = status

    def generate_code(self, model, task):
        return {
            "status": self.status,
            "model": model,
            "code": self.code,
            "execution_performed": False
        }


class RealIntegrationTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.engine = NexusV5Engine(project_root=self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_real_engine_approval_flow(self):
        connector = SimulatedConnector(
            "print('Hello from NEXUS')"
        )

        developer = NexusV5DeveloperV2(
            self.engine, connector
        )

        result = developer.develop(
            "REAL-TASK-001",
            "simulated-model",
            "Create a hello program",
            "drafts/hello.py"
        )

        self.assertEqual(
            result["status"],
            "AWAITING_HUMAN_APPROVAL"
        )

        self.assertEqual(
            result["review"]["status"], "PASS"
        )

        self.assertEqual(
            result["approval"]["status"], "PENDING"
        )

        self.assertEqual(
            self.engine.health()["pending_approvals"], 1
        )

        self.assertFalse(result["execution_allowed"])

        self.assertFalse(
            (self.root / "drafts" / "hello.py").exists()
        )

    def test_real_engine_rejects_invalid_python(self):
        connector = SimulatedConnector(
            "def broken(:"
        )

        developer = NexusV5DeveloperV2(
            self.engine, connector
        )

        result = developer.develop(
            "REAL-TASK-002",
            "simulated-model",
            "Create a program",
            "drafts/broken.py"
        )

        self.assertEqual(result["status"], "REVIEW_FAILED")

        self.assertEqual(
            self.engine.health()["pending_approvals"], 0
        )

    def test_execution_disabled(self):
        self.assertFalse(NexusV5Engine.EXECUTION_ALLOWED)
        self.assertFalse(NexusV5DeveloperV2.EXECUTION_ALLOWED)


if __name__ == "__main__":
    unittest.main()

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nexus_v5_engine import NexusV5Engine
from nexus_v5_developer_v2 import NexusV5DeveloperV2
from nexus_v5_workflow_coordinator_v1 import (
    NexusV5WorkflowCoordinatorV1
)


class FakeConnector:

    def __init__(self, status="DRAFT_GENERATED", code="print('NEXUS')"):
        self.status = status
        self.code = code

    def generate_code(self, model, task):
        return {
            "status": self.status,
            "code": self.code,
            "model": model,
            "execution_performed": False
        }


class WorkflowCoordinatorTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

        self.engine = NexusV5Engine(project_root=self.root)

    def tearDown(self):
        self.temp.cleanup()

    def make_coordinator(self, connector):
        developer = NexusV5DeveloperV2(
            self.engine, connector
        )
        return NexusV5WorkflowCoordinatorV1(
            self.engine, developer
        )

    def test_complete_approval_workflow(self):
        coordinator = self.make_coordinator(FakeConnector())

        result = coordinator.run(
            "Create a hello program",
            "test-model",
            "drafts/hello.py"
        )

        self.assertEqual(
            result["status"], "AWAITING_HUMAN_APPROVAL"
        )
        self.assertEqual(
            result["development"]["review"]["status"], "PASS"
        )
        self.assertEqual(
            result["development"]["approval"]["status"], "PENDING"
        )
        self.assertFalse(result["execution_allowed"])
        self.assertEqual(
            self.engine.health()["pending_approvals"], 1
        )
        self.assertFalse(
            (self.root / "drafts" / "hello.py").exists()
        )

    def test_ai_offline_is_reported(self):
        coordinator = self.make_coordinator(
            FakeConnector(status="OFFLINE", code=None)
        )

        result = coordinator.run(
            "Create a program",
            "test-model",
            "drafts/offline.py"
        )

        self.assertEqual(result["status"], "AI_UNAVAILABLE")
        self.assertFalse(result["execution_allowed"])

    def test_invalid_code_blocks_approval(self):
        coordinator = self.make_coordinator(
            FakeConnector(code="def broken(:")
        )

        result = coordinator.run(
            "Create a program",
            "test-model",
            "drafts/broken.py"
        )

        self.assertEqual(result["status"], "REVIEW_FAILED")
        self.assertEqual(
            self.engine.health()["pending_approvals"], 0
        )

    def test_health(self):
        coordinator = self.make_coordinator(FakeConnector())

        result = coordinator.health()

        self.assertEqual(result["status"], "ONLINE")
        self.assertFalse(result["execution_allowed"])


if __name__ == "__main__":
    unittest.main()

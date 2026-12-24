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
from nexus_v5_project_memory_v1 import (
    NexusV5ProjectMemoryV1
)
from nexus_v5_workflow_coordinator_v2 import (
    NexusV5WorkflowCoordinatorV2
)


class FakeConnector:

    def generate_code(self, model, task):
        return {
            "status": "DRAFT_GENERATED",
            "model": model,
            "code": "print('NEXUS')",
            "execution_performed": False
        }


class WorkflowMemoryTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

        self.engine = NexusV5Engine(project_root=self.root)
        self.developer = NexusV5DeveloperV2(
            self.engine, FakeConnector()
        )
        self.coordinator = NexusV5WorkflowCoordinatorV1(
            self.engine, self.developer
        )
        self.memory = NexusV5ProjectMemoryV1(self.root)

        self.integrated = NexusV5WorkflowCoordinatorV2(
            self.coordinator, self.memory
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_workflow_saved_to_memory(self):
        result = self.integrated.run(
            "Create hello program",
            "test-model",
            "drafts/hello.py"
        )

        self.assertEqual(
            result["status"], "AWAITING_HUMAN_APPROVAL"
        )
        self.assertEqual(result["memory"]["status"], "SAVED")
        self.assertEqual(len(self.integrated.history()), 1)

    def test_history_survives_restart(self):
        self.integrated.run(
            "Create program",
            "test-model",
            "drafts/program.py"
        )

        restarted_memory = NexusV5ProjectMemoryV1(self.root)

        records = restarted_memory.recall("workflow")

        self.assertEqual(len(records), 1)

    def test_multiple_workflows_are_saved(self):
        for number in range(3):
            self.integrated.run(
                f"Task {number}",
                "test-model",
                f"drafts/task_{number}.py"
            )

        self.assertEqual(len(self.integrated.history()), 3)

    def test_execution_remains_disabled(self):
        result = self.integrated.run(
            "Create safe program",
            "test-model",
            "drafts/safe.py"
        )

        self.assertFalse(result["execution_allowed"])
        self.assertFalse(
            self.integrated.health()["execution_allowed"]
        )


if __name__ == "__main__":
    unittest.main()

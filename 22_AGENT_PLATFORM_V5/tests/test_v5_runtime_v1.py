import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nexus_v5_runtime_v1 import NexusV5RuntimeV1


class FakeConnector:

    def check_status(self):
        return {
            "status": "ONLINE",
            "models": ["test-model"],
            "model_count": 1
        }

    def generate_code(self, model, task):
        return {
            "status": "DRAFT_GENERATED",
            "model": model,
            "code": "print('NEXUS')",
            "execution_performed": False
        }


class RuntimeTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

        self.runtime = NexusV5RuntimeV1(
            project_root=self.root,
            connector=FakeConnector()
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_runtime_initializes(self):
        result = self.runtime.health()

        self.assertEqual(result["status"], "ONLINE")
        self.assertEqual(result["version"], "5.5.0")
        self.assertFalse(result["execution_allowed"])

    def test_runtime_runs_approved_workflow_request(self):
        result = self.runtime.run_task(
            "Create hello program",
            "test-model",
            "drafts/hello.py"
        )

        self.assertEqual(
            result["status"],
            "AWAITING_HUMAN_APPROVAL"
        )
        self.assertFalse(result["execution_allowed"])

    def test_runtime_persists_workflow_history(self):
        self.runtime.run_task(
            "Create program",
            "test-model",
            "drafts/program.py"
        )

        self.assertEqual(len(self.runtime.history()), 1)

    def test_ai_status_can_be_checked(self):
        result = self.runtime.health(check_ai=True)

        self.assertEqual(result["ai"]["status"], "ONLINE")


if __name__ == "__main__":
    unittest.main()

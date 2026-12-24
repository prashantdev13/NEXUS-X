import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nexus_x_v6_unified_platform import NexusXUnifiedPlatformV6


class SimulatedAIConnector:

    def generate_code(self, model, task):
        return {
            "status": "DRAFT_GENERATED",
            "model": model,
            "code": (
                "def nexus_test_function():\n"
                "    return 'NEXUS V6 APPROVAL TEST'\n"
            ),
            "execution_performed": False
        }

    def check_status(self):
        return {
            "status": "ONLINE",
            "model_count": 1,
            "models": ["simulated-test-model"]
        }


class V6ApprovalWorkflowTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.platform = NexusXUnifiedPlatformV6(
            project_root=ROOT,
            connector=SimulatedAIConnector()
        )

    def test_01_draft_generation(self):
        result = self.platform.create_code_draft(
            task="Create a harmless Python test function",
            model="simulated-test-model",
            relative_path=(
                "23_UNIFIED_PLATFORM_V6/tests/"
                "approval_test_artifact.py"
            )
        )

        self.assertEqual(
            result.get("status"),
            "AWAITING_HUMAN_APPROVAL",
            result
        )

        self.__class__.draft_result = result

    def test_02_approval_is_pending(self):
        result = getattr(self, "draft_result", None)

        if result is None:
            result = self.platform.create_code_draft(
                task="Create a harmless Python test function",
                model="simulated-test-model",
                relative_path=(
                    "23_UNIFIED_PLATFORM_V6/tests/"
                    "approval_test_artifact.py"
                )
            )

        approval = result["development"]["approval"]

        self.assertEqual(approval.get("status"), "PENDING")
        self.__class__.approval_id = approval["approval_id"]

    def test_03_apply_without_approval_is_blocked(self):
        approval_id = getattr(self, "approval_id", None)
        self.assertIsNotNone(approval_id)

        result = self.platform.apply_approved_draft(approval_id)

        self.assertEqual(result.get("status"), "REJECTED")

    def test_04_human_approval_recorded(self):
        approval_id = self.approval_id

        result = self.platform.approve_draft(approval_id)

        self.assertEqual(result.get("status"), "APPROVED")
        self.assertFalse(result.get("execution_allowed"))

    def test_05_code_execution_remains_disabled(self):
        self.assertIs(self.platform.EXECUTION_ALLOWED, False)
        self.assertIs(self.platform.engine.EXECUTION_ALLOWED, False)

    def test_06_no_test_artifact_was_created(self):
        target = (
            ROOT
            / "23_UNIFIED_PLATFORM_V6"
            / "tests"
            / "approval_test_artifact.py"
        )

        self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

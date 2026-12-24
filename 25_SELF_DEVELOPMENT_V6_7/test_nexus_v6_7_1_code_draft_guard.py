import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "22_AGENT_PLATFORM_V5"))

from nexus_v6_7_1_code_draft_guard import (
    NexusV671CodeDraftGuard,
    NexusV671SelfDevelopmentEngine,
)


class FakeConnector:
    def __init__(self, response):
        self.response = response
        self.calls = 0

    def generate_code(self, model, task):
        self.calls += 1
        return dict(self.response)


class FakeEngine:
    def __init__(self, root):
        self.root = Path(root).resolve()

    def _safe_path(self, relative_path):
        requested = Path(relative_path)
        if requested.is_absolute() or ".." in requested.parts:
            raise ValueError("Unsafe path")
        target = (self.root / requested).resolve()
        target.relative_to(self.root)
        return target


class FakeCoordinator:
    def __init__(self, status="AWAITING_HUMAN_APPROVAL"):
        self.status = status
        self.calls = 0

    def run(self, description, model, relative_path):
        self.calls += 1
        if self.status == "AWAITING_HUMAN_APPROVAL":
            return {
                "status": self.status,
                "development": {
                    "status": self.status,
                    "draft_id": "test-draft",
                    "review": {"status": "PASS"},
                    "approval": {"status": "PENDING"},
                },
            }
        return {
            "status": self.status,
            "development": {"status": self.status},
        }


class FakeRuntime:
    def __init__(self, root, status="AWAITING_HUMAN_APPROVAL"):
        self.engine = FakeEngine(root)
        self.coordinator = FakeCoordinator(status)


class GuardTests(unittest.TestCase):
    def test_plain_python_passes(self):
        result = NexusV671CodeDraftGuard.normalize_python(
            "def hello():\n    return 'NEXUS'"
        )
        self.assertEqual(result["status"], "DRAFT_GENERATED")

    def test_python_fence_is_removed(self):
        result = NexusV671CodeDraftGuard.normalize_python(
            "```python\ndef hello():\n    return 'NEXUS'\n```"
        )
        self.assertEqual(result["status"], "DRAFT_GENERATED")
        self.assertTrue(result["code"].startswith("def hello"))

    def test_unlabelled_fence_is_removed(self):
        result = NexusV671CodeDraftGuard.normalize_python(
            "```\ndef hello():\n    return 1\n```"
        )
        self.assertEqual(result["status"], "DRAFT_GENERATED")

    def test_json_dictionary_rejected_as_python(self):
        result = NexusV671CodeDraftGuard.normalize_python(
            '```python\n{"product": "NEXUS X"}\n```'
        )
        self.assertEqual(result["status"], "INVALID_CODE_DRAFT")
        self.assertEqual(result["reason"], "NON_EXECUTABLE_DICTIONARY_OUTPUT")

    def test_invalid_syntax_rejected(self):
        result = NexusV671CodeDraftGuard.normalize_python(
            "def broken(:\n    pass"
        )
        self.assertEqual(result["status"], "INVALID_CODE_DRAFT")

    def test_empty_response_rejected(self):
        result = NexusV671CodeDraftGuard.normalize_python("  ")
        self.assertEqual(result["reason"], "EMPTY_CODE")

    def test_multiple_code_blocks_rejected(self):
        result = NexusV671CodeDraftGuard.normalize_python(
            "```python\nx = 1\n```\n```python\ny = 2\n```"
        )
        self.assertEqual(result["reason"], "MULTIPLE_CODE_BLOCKS")

    def test_connector_response_is_normalized(self):
        connector = FakeConnector({
            "status": "DRAFT_GENERATED",
            "model": "test-model",
            "code": "```python\nx = 1\n```",
            "execution_performed": False,
        })
        guard = NexusV671CodeDraftGuard(connector)
        result = guard.generate_code("test-model", "Create x")
        self.assertEqual(result["status"], "DRAFT_GENERATED")
        self.assertEqual(result["code"], "x = 1")
        self.assertEqual(connector.calls, 1)

    def test_connector_json_response_rejected(self):
        connector = FakeConnector({
            "status": "DRAFT_GENERATED",
            "code": '```python\n{"product": "NEXUS X"}\n```',
        })
        result = NexusV671CodeDraftGuard(
            connector
        ).generate_code("test", "task")
        self.assertEqual(result["status"], "INVALID_CODE_DRAFT")

    def test_execution_flag_remains_false(self):
        connector = FakeConnector({
            "status": "DRAFT_GENERATED",
            "code": "x = 1",
        })
        result = NexusV671CodeDraftGuard(
            connector
        ).generate_code("test", "task")
        self.assertFalse(result["execution_performed"])

    def test_review_failure_status_is_propagated(self):
        with tempfile.TemporaryDirectory() as temp:
            runtime = FakeRuntime(temp, "REVIEW_FAILED")
            subject = NexusV671SelfDevelopmentEngine(runtime, temp)
            result = subject.submit_task(
                "task", "model", "drafts/test.py", allow_live=True
            )
            self.assertEqual(result["status"], "REVIEW_FAILED")

    def test_success_waits_for_human_approval(self):
        with tempfile.TemporaryDirectory() as temp:
            runtime = FakeRuntime(temp)
            subject = NexusV671SelfDevelopmentEngine(runtime, temp)
            result = subject.submit_task(
                "task", "model", "drafts/test.py", allow_live=True
            )
            self.assertEqual(
                result["status"], "AWAITING_HUMAN_APPROVAL"
            )
            self.assertFalse(result["execution_allowed"])
            self.assertFalse(result["file_application_allowed"])
            self.assertFalse(result["automatic_memory_write"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

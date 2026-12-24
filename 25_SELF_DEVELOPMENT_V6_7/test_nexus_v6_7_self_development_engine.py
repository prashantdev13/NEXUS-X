import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "22_AGENT_PLATFORM_V5"))

from nexus_v6_7_self_development_engine import NexusV67SelfDevelopmentEngine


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
    def __init__(self):
        self.calls = 0

    def run(self, description, model, relative_path):
        self.calls += 1
        return {
            "status": "AWAITING_HUMAN_APPROVAL",
            "plan": {"task_id": "test-task"},
            "development": {
                "status": "AWAITING_HUMAN_APPROVAL",
                "draft_id": "test-draft",
                "approval": {"status": "PENDING"},
            },
        }


class FakeRuntime:
    def __init__(self, root):
        self.engine = FakeEngine(root)
        self.coordinator = FakeCoordinator()


class SelfDevelopmentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.runtime = FakeRuntime(self.root)
        self.subject = NexusV67SelfDevelopmentEngine(
            self.runtime, self.root
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_health_reports_safe_defaults(self):
        health = self.subject.health()
        self.assertEqual(health["status"], "ONLINE")
        self.assertFalse(health["execution_allowed"])
        self.assertFalse(health["file_application_allowed"])
        self.assertFalse(health["automatic_memory_write"])
        self.assertFalse(health["live_ai_default"])

    def test_live_ai_requires_explicit_opt_in(self):
        result = self.subject.submit_task(
            "Create a test function",
            "qwen2.5:0.5b",
            "drafts/test.py"
        )
        self.assertEqual(result["status"], "LIVE_AI_OPT_IN_REQUIRED")
        self.assertEqual(self.runtime.coordinator.calls, 0)

    def test_explicit_opt_in_calls_v5_coordinator(self):
        result = self.subject.submit_task(
            "Create a test function",
            "qwen2.5:0.5b",
            "drafts/test.py",
            allow_live=True
        )
        self.assertEqual(result["status"], "DRAFT_WORKFLOW_COMPLETED")
        self.assertEqual(self.runtime.coordinator.calls, 1)
        self.assertFalse(result["execution_allowed"])
        self.assertFalse(result["file_application_allowed"])
        self.assertFalse(result["automatic_memory_write"])

    def test_empty_task_rejected(self):
        result = self.subject.submit_task(
            "", "qwen2.5:0.5b", "drafts/test.py", allow_live=True
        )
        self.assertEqual(result["status"], "INVALID_TASK")
        self.assertEqual(self.runtime.coordinator.calls, 0)

    def test_empty_model_rejected(self):
        result = self.subject.submit_task(
            "Test task", "", "drafts/test.py", allow_live=True
        )
        self.assertEqual(result["status"], "INVALID_MODEL")
        self.assertEqual(self.runtime.coordinator.calls, 0)

    def test_parent_traversal_rejected(self):
        result = self.subject.submit_task(
            "Test task", "qwen2.5:0.5b", "../outside.py", allow_live=True
        )
        self.assertEqual(result["status"], "INVALID_TARGET")
        self.assertEqual(self.runtime.coordinator.calls, 0)

    def test_absolute_path_rejected(self):
        result = self.subject.submit_task(
            "Test task",
            "qwen2.5:0.5b",
            str(self.root / "outside.py"),
            allow_live=True
        )
        self.assertEqual(result["status"], "INVALID_TARGET")
        self.assertEqual(self.runtime.coordinator.calls, 0)

    def test_history_contains_only_process_sessions(self):
        self.subject.submit_task(
            "Test task", "qwen2.5:0.5b",
            "drafts/test.py", allow_live=True
        )
        history = self.subject.history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["draft_id"], "test-draft")

    def test_invalid_history_limit_rejected(self):
        with self.assertRaises(ValueError):
            self.subject.history(0)

    def test_runtime_root_mismatch_rejected(self):
        other = Path(self.temp.name) / "other"
        other.mkdir()
        with self.assertRaises(ValueError):
            NexusV67SelfDevelopmentEngine(self.runtime, other)

    def test_self_test_passes(self):
        result = self.subject.self_test()
        self.assertEqual(result["status"], "PASS", result["checks"])
        self.assertEqual(result["failed"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

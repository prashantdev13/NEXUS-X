import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nexus_v5_project_memory_v1 import NexusV5ProjectMemoryV1


class ProjectMemoryTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.memory = NexusV5ProjectMemoryV1(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_save_and_recall(self):
        result = self.memory.remember(
            "task", "Build NEXUS module"
        )

        self.assertEqual(result["status"], "SAVED")
        records = self.memory.recall("task")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["content"], "Build NEXUS module")

    def test_persistence_after_restart(self):
        self.memory.remember("project", "V5 workflow")

        restarted = NexusV5ProjectMemoryV1(self.root)

        records = restarted.recall("project")

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["content"], "V5 workflow")

    def test_append_only_history(self):
        self.memory.remember("task", "First")
        self.memory.remember("task", "Second")

        records = self.memory.recall("task")

        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["content"], "First")
        self.assertEqual(records[1]["content"], "Second")

    def test_invalid_memory_rejected(self):
        with self.assertRaises(ValueError):
            self.memory.remember("", "content")

        with self.assertRaises(ValueError):
            self.memory.remember("task", "")

    def test_health(self):
        result = self.memory.health()

        self.assertEqual(result["status"], "ONLINE")
        self.assertTrue(result["append_only"])

    def test_history_limit(self):
        for number in range(3):
            self.memory.remember("task", f"Task {number}")

        records = self.memory.history(limit=2)

        self.assertEqual(len(records), 2)
        self.assertEqual(records[-1]["content"], "Task 2")


if __name__ == "__main__":
    unittest.main()

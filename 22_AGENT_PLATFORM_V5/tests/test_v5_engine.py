import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nexus_v5_engine import NexusV5Engine


class NexusV5Tests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.engine = NexusV5Engine(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_health(self):
        self.assertEqual(
            self.engine.health()["status"], "ONLINE"
        )

    def test_self_test(self):
        self.assertEqual(
            self.engine.self_test()["status"], "PASS"
        )

    def test_task_planning(self):
        task = self.engine.prepare_task("Create a test application")
        self.assertEqual(task["status"], "PLANNED")

    def test_draft_review(self):
        task = self.engine.prepare_task("Test task")
        draft = self.engine.prepare_code_draft(
            task["task_id"], "drafts/sample.py",
            "print('Hello NEXUS')\n"
        )
        result = self.engine.review_draft(draft["draft_id"])
        self.assertEqual(result["status"], "PASS")

    def test_approval_required(self):
        task = self.engine.prepare_task("Test task")
        draft = self.engine.prepare_code_draft(
            task["task_id"], "drafts/sample.py",
            "print('Hello')\n"
        )
        with self.assertRaises(PermissionError):
            self.engine.apply_approved_draft("invalid")

    def test_approved_creation(self):
        task = self.engine.prepare_task("Test task")
        draft = self.engine.prepare_code_draft(
            task["task_id"], "drafts/approved.py",
            "VALUE = 10\n"
        )
        approval = self.engine.request_approval(
            draft["draft_id"]
        )
        self.engine.approve(approval["approval_id"])
        result = self.engine.apply_approved_draft(
            approval["approval_id"]
        )
        self.assertEqual(result["status"], "CREATED")
        self.assertTrue(Path(result["path"]).exists())

    def test_no_overwrite(self):
        target = Path(self.temp.name) / "existing.py"
        target.write_text("ORIGINAL", encoding="utf-8")

        task = self.engine.prepare_task("Test task")
        draft = self.engine.prepare_code_draft(
            task["task_id"], "existing.py", "NEW = True\n"
        )
        approval = self.engine.request_approval(draft["draft_id"])
        self.engine.approve(approval["approval_id"])

        with self.assertRaises(FileExistsError):
            self.engine.apply_approved_draft(
                approval["approval_id"]
            )

        self.assertEqual(
            target.read_text(encoding="utf-8"), "ORIGINAL"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

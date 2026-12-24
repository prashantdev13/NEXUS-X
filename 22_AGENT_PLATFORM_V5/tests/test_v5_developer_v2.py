import unittest

from nexus_v5_developer_v2 import NexusV5DeveloperV2


class FakeConnector:

    def __init__(self, result):
        self.result = result

    def generate_code(self, model, task):
        return self.result


class FakeEngine:

    def __init__(self, review_status="PASS"):
        self.review_status = review_status
        self.approval_calls = 0

    def prepare_code_draft(self, task_id, relative_path, code):
        return {
            "status": "DRAFT_READY",
            "draft_id": "TEST-DRAFT-001"
        }

    def review_draft(self, draft_id):
        return {"status": self.review_status, "errors": []}

    def request_approval(self, draft_id):
        self.approval_calls += 1
        return {
            "status": "PENDING",
            "approval_id": "TEST-APPROVAL-001"
        }


class DeveloperV2Tests(unittest.TestCase):

    def test_success_requests_human_approval(self):
        engine = FakeEngine()
        connector = FakeConnector({
            "status": "DRAFT_GENERATED",
            "code": "print('Hello NEXUS')"
        })

        developer = NexusV5DeveloperV2(engine, connector)
        result = developer.develop(
            "TASK-1", "test-model",
            "Create hello program", "drafts/hello.py"
        )

        self.assertEqual(
            result["status"], "AWAITING_HUMAN_APPROVAL"
        )
        self.assertEqual(engine.approval_calls, 1)
        self.assertFalse(result["execution_allowed"])

    def test_offline_ai_handled(self):
        engine = FakeEngine()
        connector = FakeConnector({
            "status": "OFFLINE",
            "code": None
        })

        developer = NexusV5DeveloperV2(engine, connector)
        result = developer.develop(
            "TASK-2", "test-model",
            "Create program", "drafts/test.py"
        )

        self.assertEqual(result["status"], "AI_UNAVAILABLE")
        self.assertEqual(engine.approval_calls, 0)

    def test_failed_review_blocks_approval(self):
        engine = FakeEngine(review_status="FAIL")
        connector = FakeConnector({
            "status": "DRAFT_GENERATED",
            "code": "print('Hello')"
        })

        developer = NexusV5DeveloperV2(engine, connector)
        result = developer.develop(
            "TASK-3", "test-model",
            "Create program", "drafts/test.py"
        )

        self.assertEqual(result["status"], "REVIEW_FAILED")
        self.assertEqual(engine.approval_calls, 0)

    def test_empty_task_rejected(self):
        engine = FakeEngine()
        connector = FakeConnector({})

        developer = NexusV5DeveloperV2(engine, connector)
        result = developer.develop(
            "TASK-4", "test-model", "",
            "drafts/test.py"
        )

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(engine.approval_calls, 0)

    def test_execution_always_disabled(self):
        self.assertFalse(
            NexusV5DeveloperV2.EXECUTION_ALLOWED
        )


if __name__ == "__main__":
    unittest.main()

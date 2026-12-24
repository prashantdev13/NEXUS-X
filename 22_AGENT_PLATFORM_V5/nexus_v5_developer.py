from nexus_v5_engine import NexusV5Engine


class NexusV5Developer:

    VERSION = "5.0.0"
    EXECUTION_ALLOWED = False

    def __init__(self, engine, connector):
        self.engine = engine
        self.connector = connector

    def develop(self, task_id, model, task, relative_path):

        if not task.strip():
            return {"status": "ERROR", "message": "Empty task"}

        ai_result = self.connector.generate_code(model, task)

        if not isinstance(ai_result, dict):
            return {"status": "ERROR", "message": "Invalid AI response"}

        if ai_result.get("status") != "SUCCESS":
            return {
                "status": "AI_UNAVAILABLE",
                "ai_result": ai_result
            }

        code = ai_result.get("code")

        if not isinstance(code, str) or not code.strip():
            return {"status": "ERROR", "message": "Empty code draft"}

        draft = self.engine.prepare_code_draft(
            task_id=task_id,
            relative_path=relative_path,
            code=code
        )

        if not isinstance(draft, dict):
            return {"status": "ERROR", "message": "Draft registration failed"}

        draft_id = draft.get("draft_id")

        if not draft_id:
            return {
                "status": "DRAFT_REGISTERED",
                "draft": draft,
                "approval_requested": False
            }

        review = self.engine.review_draft(draft_id)

        if not isinstance(review, dict):
            return {
                "status": "REVIEW_ERROR",
                "draft_id": draft_id
            }

        review_passed = (
            review.get("status") == "PASS"
            or review.get("passed") is True
        )

        if not review_passed:
            return {
                "status": "REVIEW_FAILED",
                "draft_id": draft_id,
                "review": review,
                "approval_requested": False
            }

        approval = self.engine.request_approval(draft_id)

        return {
            "status": "AWAITING_HUMAN_APPROVAL",
            "draft_id": draft_id,
            "review": review,
            "approval": approval,
            "execution_allowed": False
        }

class NexusV5DeveloperV2:

    VERSION = "5.1.0"
    EXECUTION_ALLOWED = False

    def __init__(self, engine, connector):
        self.engine = engine
        self.connector = connector

    def develop(self, task_id, model, task, relative_path):

        if not isinstance(task, str) or not task.strip():
            return {"status": "ERROR", "message": "Empty task"}

        try:
            ai_result = self.connector.generate_code(model, task)

            if not isinstance(ai_result, dict):
                return {"status": "ERROR", "message": "Invalid AI response"}

            if ai_result.get("status") != "DRAFT_GENERATED":
                return {
                    "status": "AI_UNAVAILABLE",
                    "ai_result": ai_result,
                    "execution_allowed": False
                }

            code = ai_result.get("code")

            if not isinstance(code, str) or not code.strip():
                return {"status": "ERROR", "message": "Empty code draft"}

            draft = self.engine.prepare_code_draft(
                task_id=task_id,
                relative_path=relative_path,
                code=code
            )

            draft_id = draft.get("draft_id")

            if draft.get("status") != "DRAFT_READY" or not draft_id:
                return {
                    "status": "DRAFT_ERROR",
                    "draft": draft
                }

            review = self.engine.review_draft(draft_id)

            if review.get("status") != "PASS":
                return {
                    "status": "REVIEW_FAILED",
                    "draft_id": draft_id,
                    "review": review,
                    "approval_requested": False,
                    "execution_allowed": False
                }

            approval = self.engine.request_approval(draft_id)

            return {
                "status": "AWAITING_HUMAN_APPROVAL",
                "draft_id": draft_id,
                "review": review,
                "approval": approval,
                "execution_allowed": False
            }

        except (ValueError, TypeError, OSError) as exc:
            return {
                "status": "ERROR",
                "message": str(exc),
                "execution_allowed": False
            }

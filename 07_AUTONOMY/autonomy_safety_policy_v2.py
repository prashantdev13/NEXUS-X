class AutonomySafetyPolicy:

    ALLOWED_TASK_TYPES = {
        "PLAN",
        "RESEARCH",
        "CODE_DRAFT",
        "REVIEW"
    }

    ALLOWED_PRIORITIES = {
        "LOW",
        "NORMAL",
        "HIGH"
    }

    def check_task(self, task):

        if not isinstance(task, dict):
            return {"status": "INVALID_TASK", "allowed": False}

        title = task.get("title")
        description = task.get("description")
        task_type = task.get("task_type")
        priority = task.get("priority")
        scope = task.get("scope")

        if not isinstance(title, str) or not title.strip():
            return {"status": "INVALID_TITLE", "allowed": False}

        if not isinstance(description, str) or not description.strip():
            return {"status": "INVALID_DESCRIPTION", "allowed": False}

        if len(title) > 120 or len(description) > 2000:
            return {"status": "INPUT_TOO_LONG", "allowed": False}

        if task_type not in self.ALLOWED_TASK_TYPES:
            return {"status": "TASK_TYPE_NOT_ALLOWED", "allowed": False}

        if priority not in self.ALLOWED_PRIORITIES:
            return {"status": "INVALID_PRIORITY", "allowed": False}

        if scope != "PROJECT_ONLY":
            return {"status": "PROJECT_SCOPE_REQUIRED", "allowed": False}

        return {
            "status": "QUEUE_APPROVED",
            "allowed": True,
            "queue_only": True,
            "project_only": True,
            "approval_required": True,
            "execution_allowed": False
        }

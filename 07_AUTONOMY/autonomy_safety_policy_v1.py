class AutonomySafetyPolicy:

    POLICY = {
        "project_only": True,
        "automatic_deletion": False,
        "system_modification": False,
        "software_installation": False,
        "unrestricted_shell": False,
        "automatic_code_execution": False,
        "human_approval_required": True,
        "max_active_tasks": 1
    }

    def get_policy(self):

        return dict(self.POLICY)

    def check_task(self, task):

        if not isinstance(task, dict):
            return {"status": "INVALID_TASK", "allowed": False}

        title = task.get("title")
        description = task.get("description")

        if not isinstance(title, str) or not title.strip():
            return {"status": "INVALID_TITLE", "allowed": False}

        if not isinstance(description, str) or not description.strip():
            return {"status": "INVALID_DESCRIPTION", "allowed": False}

        return {
            "status": "POLICY_REVIEW_REQUIRED",
            "allowed": False,
            "project_only": True,
            "approval_required": True,
            "execution_allowed": False
        }

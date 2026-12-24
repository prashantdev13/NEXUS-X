class AgentCollaborationV4:
    VERSION = "4.0.0"
    EXECUTION_ALLOWED = False

    ROLES = [
        "PLANNER",
        "DEVELOPER",
        "REVIEWER",
        "TESTER",
        "HUMAN_APPROVAL"
    ]

    def create_workflow(self, title, description):
        if not isinstance(title, str) or not title.strip():
            return {"status": "INVALID_TITLE"}

        if not isinstance(description, str) or not description.strip():
            return {"status": "INVALID_DESCRIPTION"}

        if len(title) > 200 or len(description) > 5000:
            return {"status": "INPUT_TOO_LARGE"}

        stages = [
            {"agent": "PLANNER", "status": "READY"},
            {"agent": "DEVELOPER", "status": "SUGGESTION_ONLY"},
            {"agent": "REVIEWER", "status": "PENDING"},
            {"agent": "TESTER", "status": "PENDING"},
            {"agent": "HUMAN_APPROVAL", "status": "REQUIRED"}
        ]

        return {
            "status": "WORKFLOW_CREATED",
            "title": title.strip(),
            "description": description.strip(),
            "stages": stages,
            "execution_allowed": False
        }

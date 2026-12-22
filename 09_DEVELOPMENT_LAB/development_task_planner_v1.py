class DevelopmentTaskPlanner:

    def create_plan(self, title, description):

        if not isinstance(title, str) or not title.strip():
            return {"status": "INVALID_TITLE"}

        if not isinstance(description, str) or not description.strip():
            return {"status": "INVALID_DESCRIPTION"}

        if len(title) > 120 or len(description) > 2000:
            return {"status": "INPUT_TOO_LONG"}

        return {
            "status": "DRAFT",
            "title": title.strip(),
            "description": description.strip(),
            "steps": [
                "UNDERSTAND_TASK",
                "REVIEW_EXISTING_CODE",
                "PREPARE_CODE_DRAFT",
                "REVIEW_SECURITY",
                "REQUEST_HUMAN_APPROVAL"
            ],
            "execution_allowed": False,
            "approval_required": True
        }

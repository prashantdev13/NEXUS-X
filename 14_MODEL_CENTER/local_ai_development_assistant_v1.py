class LocalAIDevelopmentAssistant:

    def __init__(self, connector, planner, draft_generator):

        self.connector = connector
        self.planner = planner
        self.draft_generator = draft_generator

    def prepare_development_plan(self, title, description):

        return self.planner.create_plan(
            title,
            description
        )

    def request_code_suggestion(self, model, task):

        if not isinstance(task, str) or not task.strip():
            return {"status": "INVALID_TASK"}

        prompt = (
            "You are a safe coding assistant for NEXUS X. "
            "Suggest code only. Never execute commands, "
            "modify files, or request destructive operations. "
            "Task: " + task.strip()
        )

        return self.connector.generate(model, prompt)

    def prepare_code_draft(self, filename, code):

        return self.draft_generator.create_draft(
            filename,
            code
        )

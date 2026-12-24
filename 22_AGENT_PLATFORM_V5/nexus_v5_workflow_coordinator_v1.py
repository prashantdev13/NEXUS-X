class NexusV5WorkflowCoordinatorV1:

    VERSION = "5.2.0"
    EXECUTION_ALLOWED = False

    def __init__(self, engine, developer):
        self.engine = engine
        self.developer = developer

    def run(self, description, model, relative_path):

        try:
            plan = self.engine.prepare_task(description)

            if not isinstance(plan, dict) or not plan.get("task_id"):
                return {
                    "status": "PLANNING_FAILED",
                    "execution_allowed": False
                }

            development = self.developer.develop(
                task_id=plan["task_id"],
                model=model,
                task=description,
                relative_path=relative_path
            )

            if not isinstance(development, dict):
                return {
                    "status": "DEVELOPMENT_FAILED",
                    "plan": plan,
                    "execution_allowed": False
                }

            if development.get("status") == "AWAITING_HUMAN_APPROVAL":
                status = "AWAITING_HUMAN_APPROVAL"
            elif development.get("status") == "REVIEW_FAILED":
                status = "REVIEW_FAILED"
            elif development.get("status") == "AI_UNAVAILABLE":
                status = "AI_UNAVAILABLE"
            else:
                status = "DEVELOPMENT_FAILED"

            return {
                "status": status,
                "plan": plan,
                "development": development,
                "execution_allowed": False
            }

        except (ValueError, TypeError, OSError) as exc:
            return {
                "status": "ERROR",
                "message": str(exc),
                "execution_allowed": False
            }

    def health(self):
        return {
            "status": "ONLINE",
            "version": self.VERSION,
            "engine": self.engine.health(),
            "execution_allowed": False
        }

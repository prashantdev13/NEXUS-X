import json


class NexusV5WorkflowCoordinatorV2:

    VERSION = "5.4.0"
    EXECUTION_ALLOWED = False

    def __init__(self, coordinator, memory):
        self.coordinator = coordinator
        self.memory = memory

    def run(self, description, model, relative_path):

        result = self.coordinator.run(
            description=description,
            model=model,
            relative_path=relative_path
        )

        if not isinstance(result, dict):
            return {
                "status": "WORKFLOW_ERROR",
                "execution_allowed": False
            }

        plan = result.get("plan", {})
        development = result.get("development", {})

        summary = {
            "task_id": plan.get("task_id"),
            "description": description,
            "model": model,
            "relative_path": relative_path,
            "workflow_status": result.get("status"),
            "draft_id": development.get("draft_id"),
            "approval_status": (
                development.get("approval", {}).get("status")
            ),
            "execution_allowed": False
        }

        try:
            saved = self.memory.remember(
                category="workflow",
                content=json.dumps(
                    summary,
                    ensure_ascii=False
                )
            )

        except (ValueError, TypeError, OSError) as exc:
            return {
                "status": "MEMORY_SAVE_FAILED",
                "workflow": result,
                "message": str(exc),
                "execution_allowed": False
            }

        return {
            "status": result.get("status"),
            "workflow": result,
            "memory": saved,
            "execution_allowed": False
        }

    def history(self, limit=50):
        return self.memory.recall(
            category="workflow",
            limit=limit
        )

    def health(self):
        return {
            "status": "ONLINE",
            "version": self.VERSION,
            "workflow": self.coordinator.health(),
            "memory": self.memory.health(),
            "execution_allowed": False
        }

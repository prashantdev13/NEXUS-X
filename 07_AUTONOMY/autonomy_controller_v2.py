class AutonomyController:

    def __init__(self, scheduler, lifecycle, journal, safety_policy):
        self.scheduler = scheduler
        self.lifecycle = lifecycle
        self.journal = journal
        self.safety_policy = safety_policy

    def add_development_task(
        self, title, description, task_type, priority="NORMAL"
    ):

        policy_result = self.safety_policy.check_task({
            "title": title,
            "description": description,
            "task_type": task_type,
            "priority": priority,
            "scope": "PROJECT_ONLY"
        })

        if policy_result.get("status") != "QUEUE_APPROVED":
            return policy_result

        result = self.scheduler.add_task(
            title,
            description,
            priority
        )

        if result.get("status") != "TASK_ADDED":
            return result

        task_id = result["task"]["task_id"]

        journal_result = self.journal.record_event(
            task_id,
            "TASK_ADDED"
        )

        return {
            "status": "TASK_ADDED",
            "task": result["task"],
            "task_type": task_type,
            "policy_status": policy_result["status"],
            "journal_status": journal_result.get("status"),
            "execution_allowed": False,
            "approval_required": True
        }

    def start_development_task(self, task_id):

        result = self.lifecycle.start_task(task_id)

        if result.get("status") != "TASK_STARTED":
            return result

        journal_result = self.journal.record_event(
            task_id,
            "TASK_STARTED"
        )

        return {
            "status": "TASK_STARTED",
            "task_id": task_id,
            "journal_status": journal_result.get("status"),
            "execution_allowed": False
        }

    def finish_development_task(self, task_id, success):

        result = self.lifecycle.finish_task(task_id, success)

        if result.get("status") not in ("COMPLETED", "FAILED"):
            return result

        event = "TASK_COMPLETED" if success else "TASK_FAILED"

        journal_result = self.journal.record_event(
            task_id,
            event
        )

        return {
            "status": result["status"],
            "task_id": task_id,
            "journal_status": journal_result.get("status"),
            "execution_allowed": False
        }

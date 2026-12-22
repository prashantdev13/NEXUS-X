class AutonomousTaskLifecycle:

    def __init__(self, scheduler):
        self.scheduler = scheduler
        self.active_task_id = None
        self.approvals = {}

    def resolve_approval(self, task_id, approved):

        if type(task_id) is not int:
            return {"status": "INVALID_TASK_ID"}

        if type(approved) is not bool:
            return {"status": "INVALID_APPROVAL"}

        task = next(
            (item for item in self.scheduler.task_queue
             if item.get("task_id") == task_id),
            None
        )

        if task is None:
            return {"status": "TASK_NOT_FOUND"}

        if task.get("status") != "PENDING":
            return {"status": "TASK_NOT_PENDING"}

        self.approvals[task_id] = approved

        return {
            "status": "APPROVED" if approved else "REJECTED",
            "task_id": task_id,
            "execution_allowed": False
        }

    def start_task(self, task_id):

        if type(task_id) is not int:
            return {"status": "INVALID_TASK_ID"}

        if self.active_task_id is not None:
            return {"status": "ANOTHER_TASK_ACTIVE"}

        if self.approvals.get(task_id) is not True:
            return {"status": "HUMAN_APPROVAL_REQUIRED"}

        for task in self.scheduler.task_queue:

            if task.get("task_id") == task_id:

                if task.get("status") != "PENDING":
                    return {"status": "TASK_NOT_PENDING"}

                task["status"] = "IN_PROGRESS"
                self.active_task_id = task_id

                return {
                    "status": "TASK_STARTED",
                    "task_id": task_id,
                    "execution_allowed": False
                }

        return {"status": "TASK_NOT_FOUND"}

    def finish_task(self, task_id, success):

        if type(task_id) is not int:
            return {"status": "INVALID_TASK_ID"}

        if type(success) is not bool:
            return {"status": "INVALID_RESULT"}

        if self.active_task_id != task_id:
            return {"status": "NO_MATCHING_ACTIVE_TASK"}

        for task in self.scheduler.task_queue:

            if task.get("task_id") == task_id:

                task["status"] = (
                    "COMPLETED" if success else "FAILED"
                )

                self.active_task_id = None

                return {
                    "status": task["status"],
                    "task_id": task_id,
                    "execution_allowed": False
                }

        return {"status": "TASK_NOT_FOUND"}

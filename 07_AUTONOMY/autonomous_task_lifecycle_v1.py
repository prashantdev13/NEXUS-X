class AutonomousTaskLifecycle:

    VALID_STATUSES = (
        "PENDING",
        "IN_PROGRESS",
        "COMPLETED",
        "FAILED"
    )

    def __init__(self, scheduler):
        self.scheduler = scheduler
        self.active_task_id = None

    def start_task(self, task_id):

        if type(task_id) is not int:
            return {"status": "INVALID_TASK_ID"}

        if self.active_task_id is not None:
            return {"status": "ANOTHER_TASK_ACTIVE"}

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

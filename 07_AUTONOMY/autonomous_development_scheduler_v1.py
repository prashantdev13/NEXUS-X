class AutonomousDevelopmentScheduler:

    MAX_TASKS = 50

    def __init__(self):
        self.task_queue = []
        self.next_task_id = 1

    def add_task(self, title, description, priority="NORMAL"):

        if not isinstance(title, str) or not title.strip():
            return {"status": "INVALID_TITLE"}

        if not isinstance(description, str) or not description.strip():
            return {"status": "INVALID_DESCRIPTION"}

        if priority not in ("LOW", "NORMAL", "HIGH"):
            return {"status": "INVALID_PRIORITY"}

        if len(self.task_queue) >= self.MAX_TASKS:
            return {"status": "QUEUE_FULL"}

        task = {
            "task_id": self.next_task_id,
            "title": title.strip(),
            "description": description.strip(),
            "priority": priority,
            "status": "PENDING",
            "execution_allowed": False,
            "approval_required": True
        }

        self.task_queue.append(task)
        self.next_task_id += 1

        return {
            "status": "TASK_ADDED",
            "task": task
        }

    def get_next_task(self):

        pending = [
            task for task in self.task_queue
            if task["status"] == "PENDING"
        ]

        if not pending:
            return {"status": "NO_PENDING_TASKS"}

        priority_order = {
            "HIGH": 0,
            "NORMAL": 1,
            "LOW": 2
        }

        pending.sort(
            key=lambda task: priority_order[task["priority"]]
        )

        return {
            "status": "TASK_AVAILABLE",
            "task": pending[0]
        }

    def get_queue_status(self):

        return {
            "total_tasks": len(self.task_queue),
            "pending": sum(
                task["status"] == "PENDING"
                for task in self.task_queue
            ),
            "execution_allowed": False
        }

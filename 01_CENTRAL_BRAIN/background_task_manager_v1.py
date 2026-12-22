from collections import deque
from datetime import datetime, timezone
from threading import RLock
from uuid import uuid4
import copy
import json


class BackgroundTaskManager:

    VERSION = "1.0.0"
    MAX_PAYLOAD_SIZE = 100_000

    def __init__(self):
        self.tasks = {}
        self.pending_queue = deque()
        self.lock = RLock()

    def _timestamp(self):
        return datetime.now(timezone.utc).isoformat()

    def submit_task(self, task_name, payload=None):

        if not isinstance(task_name, str) or not task_name.strip():
            return {"status": "REJECTED", "reason": "INVALID_TASK_NAME"}

        if payload is None:
            payload = {}

        if not isinstance(payload, dict):
            return {"status": "REJECTED", "reason": "INVALID_PAYLOAD"}

        try:
            serialized = json.dumps(payload, allow_nan=False)
            if len(serialized.encode("utf-8")) > self.MAX_PAYLOAD_SIZE:
                return {"status": "REJECTED", "reason": "PAYLOAD_TOO_LARGE"}
            safe_payload = copy.deepcopy(payload)
        except (TypeError, ValueError):
            return {"status": "REJECTED", "reason": "INVALID_PAYLOAD"}

        with self.lock:
            task_id = str(uuid4())

            self.tasks[task_id] = {
                "task_id": task_id,
                "task_name": task_name.strip(),
                "payload": safe_payload,
                "status": "PENDING",
                "created_at": self._timestamp()
            }

            self.pending_queue.append(task_id)

            return {
                "status": "QUEUED",
                "task_id": task_id
            }

    def claim_next_task(self):

        with self.lock:
            while self.pending_queue:
                task_id = self.pending_queue.popleft()
                task = self.tasks.get(task_id)

                if task and task["status"] == "PENDING":
                    task["status"] = "RUNNING"
                    task["started_at"] = self._timestamp()
                    return copy.deepcopy(task)

            return {"status": "NO_PENDING_TASK"}

    def complete_task(self, task_id, result=None):

        with self.lock:
            task = self.tasks.get(task_id)

            if not task:
                return {"status": "REJECTED", "reason": "TASK_NOT_FOUND"}

            if task["status"] != "RUNNING":
                return {"status": "REJECTED", "reason": "TASK_NOT_RUNNING"}

            try:
                serialized = json.dumps(result, allow_nan=False)
                if len(serialized.encode("utf-8")) > self.MAX_PAYLOAD_SIZE:
                    return {"status": "REJECTED", "reason": "RESULT_TOO_LARGE"}
                safe_result = copy.deepcopy(result)
            except (TypeError, ValueError):
                return {"status": "REJECTED", "reason": "INVALID_RESULT"}

            task["status"] = "COMPLETED"
            task["result"] = safe_result
            task["completed_at"] = self._timestamp()

            return {"status": "COMPLETED", "task_id": task_id}

    def fail_task(self, task_id, reason):

        if not isinstance(reason, str) or not reason.strip():
            return {"status": "REJECTED", "reason": "INVALID_FAILURE_REASON"}

        with self.lock:
            task = self.tasks.get(task_id)

            if not task:
                return {"status": "REJECTED", "reason": "TASK_NOT_FOUND"}

            if task["status"] != "RUNNING":
                return {"status": "REJECTED", "reason": "TASK_NOT_RUNNING"}

            task["status"] = "FAILED"
            task["failure_reason"] = reason[:500]
            task["completed_at"] = self._timestamp()

            return {"status": "FAILED", "task_id": task_id}

    def cancel_task(self, task_id):

        with self.lock:
            task = self.tasks.get(task_id)

            if not task:
                return {"status": "REJECTED", "reason": "TASK_NOT_FOUND"}

            if task["status"] != "PENDING":
                return {"status": "REJECTED", "reason": "TASK_NOT_PENDING"}

            task["status"] = "CANCELLED"
            task["cancelled_at"] = self._timestamp()

            return {"status": "CANCELLED", "task_id": task_id}

    def get_task(self, task_id):

        with self.lock:
            task = self.tasks.get(task_id)

            if task is None:
                return {"status": "NOT_FOUND"}

            return copy.deepcopy(task)

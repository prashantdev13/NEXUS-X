from datetime import datetime, timezone
from threading import RLock
from uuid import uuid4


class NexusV69IntegrationController:
    def __init__(self, orchestrator):
        self.orchestrator = orchestrator
        self._adapters = {}
        self._approvals = {}
        self._lock = RLock()
        self.version = "6.9.0"

    def register_adapter(self, name, capabilities, component_path):
        if not isinstance(name, str) or not name.strip():
            return {"status": "REJECTED", "reason": "INVALID_NAME"}
        if not isinstance(capabilities, (list, tuple)) or not capabilities:
            return {"status": "REJECTED", "reason": "INVALID_CAPABILITIES"}
        if not isinstance(component_path, str) or not component_path.strip():
            return {"status": "REJECTED", "reason": "INVALID_COMPONENT_PATH"}

        clean = sorted(set(
            item.strip().lower()
            for item in capabilities
            if isinstance(item, str) and item.strip()
        ))
        if not clean:
            return {"status": "REJECTED", "reason": "INVALID_CAPABILITIES"}

        key = name.strip().lower()
        with self._lock:
            if key in self._adapters:
                return {"status": "REJECTED", "reason": "DUPLICATE_ADAPTER"}
            self._adapters[key] = {
                "name": name.strip(),
                "capabilities": clean,
                "component_path": component_path,
                "connected": False,
                "execution_enabled": False,
            }
        return {"status": "REGISTERED", "adapter": name.strip()}

    def list_adapters(self):
        with self._lock:
            return [dict(item) for item in self._adapters.values()]

    def plan_task(self, description, capability, priority=3):
        if not isinstance(description, str) or not description.strip():
            return {"status": "REJECTED", "reason": "EMPTY_TASK"}
        if not isinstance(capability, str) or not capability.strip():
            return {"status": "REJECTED", "reason": "INVALID_CAPABILITY"}

        matches = [
            item["name"] for item in self.list_adapters()
            if capability.strip().lower() in item["capabilities"]
        ]
        task = self.orchestrator.submit_task(
            description=description,
            capability=capability,
            priority=priority,
        )
        if task.get("status") == "REJECTED":
            return task

        task["adapter_candidates"] = matches
        task["integration_status"] = (
            "ADAPTER_CANDIDATES_FOUND" if matches else "NO_ADAPTER_AVAILABLE"
        )
        task["execution_performed"] = False
        task["file_application_performed"] = False
        return task

    def request_approval(self, task_id, purpose):
        task = self.orchestrator.get_task(task_id)
        if task is None:
            return {"status": "REJECTED", "reason": "TASK_NOT_FOUND"}
        if not isinstance(purpose, str) or not purpose.strip():
            return {"status": "REJECTED", "reason": "INVALID_PURPOSE"}

        approval_id = str(uuid4())
        record = {
            "approval_id": approval_id,
            "task_id": task_id,
            "purpose": purpose.strip(),
            "status": "PENDING",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        with self._lock:
            self._approvals[approval_id] = record
        return dict(record)

    def resolve_approval(self, approval_id, approved):
        if not isinstance(approved, bool):
            return {"status": "REJECTED", "reason": "INVALID_DECISION"}

        with self._lock:
            record = self._approvals.get(approval_id)
            if record is None:
                return {"status": "REJECTED", "reason": "APPROVAL_NOT_FOUND"}
            if record["status"] != "PENDING":
                return {"status": "REJECTED", "reason": "ALREADY_RESOLVED"}
            record["status"] = "APPROVED" if approved else "DENIED"
            return dict(record)

    def health(self):
        with self._lock:
            pending = sum(
                1 for item in self._approvals.values()
                if item["status"] == "PENDING"
            )
            return {
                "status": "ONLINE",
                "version": self.version,
                "adapter_count": len(self._adapters),
                "approval_count": len(self._approvals),
                "pending_approvals": pending,
                "live_adapter_execution": False,
                "code_execution_allowed": False,
                "file_application_allowed": False,
                "automatic_memory_write": False,
            }

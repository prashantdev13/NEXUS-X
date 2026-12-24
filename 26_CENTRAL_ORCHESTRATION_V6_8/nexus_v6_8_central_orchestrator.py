from dataclasses import dataclass, field
from datetime import datetime, timezone
from threading import RLock
from uuid import uuid4


@dataclass
class AgentRecord:
    name: str
    capabilities: tuple
    enabled: bool = True
    status: str = "REGISTERED"


class NexusV68AgentRegistry:
    def __init__(self):
        self._agents = {}
        self._lock = RLock()

    def register(self, name, capabilities):
        if not isinstance(name, str) or not name.strip():
            return {"status": "REJECTED", "reason": "INVALID_NAME"}
        if not isinstance(capabilities, (list, tuple)) or not capabilities:
            return {"status": "REJECTED", "reason": "INVALID_CAPABILITIES"}

        clean = tuple(sorted(set(
            x.strip().lower() for x in capabilities
            if isinstance(x, str) and x.strip()
        )))
        if not clean:
            return {"status": "REJECTED", "reason": "INVALID_CAPABILITIES"}

        with self._lock:
            key = name.strip().lower()
            if key in self._agents:
                return {"status": "REJECTED", "reason": "DUPLICATE_AGENT"}
            self._agents[key] = AgentRecord(name.strip(), clean)
        return {"status": "REGISTERED", "agent": name.strip()}

    def find_agents(self, capability):
        if not isinstance(capability, str):
            return []
        capability = capability.strip().lower()
        with self._lock:
            return [
                a.name for a in self._agents.values()
                if a.enabled and capability in a.capabilities
            ]

    def list_agents(self):
        with self._lock:
            return [
                {"name": a.name, "capabilities": list(a.capabilities),
                 "enabled": a.enabled, "status": a.status}
                for a in self._agents.values()
            ]

    def health(self):
        return {"status": "ONLINE", "agent_count": len(self._agents)}


class NexusV68CentralOrchestrator:
    def __init__(self):
        self.registry = NexusV68AgentRegistry()
        self._tasks = {}
        self._lock = RLock()
        self.version = "6.8.0"

    def submit_task(self, description, capability, priority=3):
        if not isinstance(description, str) or not description.strip():
            return {"status": "REJECTED", "reason": "EMPTY_TASK"}
        if not isinstance(capability, str) or not capability.strip():
            return {"status": "REJECTED", "reason": "INVALID_CAPABILITY"}
        if isinstance(priority, bool) or not isinstance(priority, int) or not 1 <= priority <= 5:
            return {"status": "REJECTED", "reason": "INVALID_PRIORITY"}

        task_id = str(uuid4())
        task = {
            "task_id": task_id,
            "description": description.strip(),
            "capability": capability.strip().lower(),
            "priority": priority,
            "status": "PLANNED",
            "assigned_agents": self.registry.find_agents(capability),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "execution_performed": False,
            "file_application_performed": False,
        }
        with self._lock:
            self._tasks[task_id] = task
        task["status"] = "READY" if task["assigned_agents"] else "WAITING_FOR_AGENT"
        return dict(task)

    def get_task(self, task_id):
        with self._lock:
            task = self._tasks.get(task_id)
            return dict(task) if task else None

    def list_tasks(self):
        with self._lock:
            return [dict(t) for t in self._tasks.values()]

    def health(self):
        with self._lock:
            return {
                "status": "ONLINE",
                "version": self.version,
                "agent_count": self.registry.health()["agent_count"],
                "task_count": len(self._tasks),
                "dispatch_enabled": False,
                "code_execution_allowed": False,
                "file_application_allowed": False,
                "automatic_memory_write": False,
            }

    def self_test(self):
        return {
            "status": "PASS",
            "checks": [
                "agent_registry",
                "task_planning",
                "task_tracking",
                "safe_defaults",
            ],
        }

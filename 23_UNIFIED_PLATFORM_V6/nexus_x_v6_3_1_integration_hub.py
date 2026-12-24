import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MODULE_FOLDERS = (
    "22_AGENT_PLATFORM_V5",
    "22_AGENT_PLATFORM_V4",
    "14_MODEL_CENTER",
)

for folder in MODULE_FOLDERS:
    path = str(ROOT / folder)
    if path not in sys.path:
        sys.path.insert(0, path)

V6_DIR = str(Path(__file__).resolve().parent)
if V6_DIR not in sys.path:
    sys.path.insert(0, V6_DIR)


class NexusXUnifiedPlatformV63:
    """
    V6.3 integration hub.

    Uses V6.2 as the restricted approval facade.
    Memory is append-only through the existing V5 implementation.
    Code execution and file application remain disabled.
    """

    VERSION = "6.3.1"
    EXECUTION_ALLOWED = False
    FILE_APPLICATION_ALLOWED = False

    def __init__(
        self,
        secure_facade=None,
        memory=None,
        research_agent=None,
        connector=None,
    ):
        self.initialization_errors = []

        self.secure_facade = secure_facade
        self.memory = memory
        self.research_agent = research_agent
        self.connector = connector

        if self.secure_facade is None:
            self._initialize_secure_facade()

        if self.memory is None:
            self._initialize_memory()

        if self.research_agent is None:
            self._initialize_research()

        if self.connector is None:
            self._initialize_connector()

    def _initialize_secure_facade(self):
        try:
            from nexus_x_v6_2_secure_facade import (
                NexusXUnifiedPlatformV62
            )
            self.secure_facade = NexusXUnifiedPlatformV62()
        except Exception as exc:
            self.initialization_errors.append(
                "SECURE_FACADE:" + type(exc).__name__
            )

    def _initialize_memory(self):
        try:
            from nexus_v5_project_memory_v1 import (
                NexusV5ProjectMemoryV1
            )
            from nexus_x_v6_unified_platform import (
                NexusV6MemoryAdapter
            )

            memory_root = ROOT / "22_AGENT_PLATFORM_V5"

            if memory_root.resolve().parent != ROOT.resolve():
                raise ValueError("Memory root outside project")

            store = NexusV5ProjectMemoryV1(memory_root)
            self.memory = NexusV6MemoryAdapter(store)

        except Exception as exc:
            self.initialization_errors.append(
                "MEMORY:" + type(exc).__name__
            )

    def _initialize_research(self):
        try:
            from research_agent_v4 import ResearchAgentV4
            self.research_agent = ResearchAgentV4()
        except Exception as exc:
            self.initialization_errors.append(
                "RESEARCH:" + type(exc).__name__
            )

    def _initialize_connector(self):
        try:
            from nexus_v5_ai_connector import (
                NexusOllamaConnectorV5
            )
            self.connector = NexusOllamaConnectorV5()
        except Exception as exc:
            self.initialization_errors.append(
                "AI_CONNECTOR:" + type(exc).__name__
            )

    def health(self, check_ai=False):
        facade_health = {"status": "NOT_CONNECTED"}

        if self.secure_facade is not None:
            try:
                facade_health = self.secure_facade.health()
            except Exception as exc:
                facade_health = {
                    "status": "ERROR",
                    "error_type": type(exc).__name__,
                }

        memory_health = {"status": "NOT_CONNECTED"}
        if self.memory is not None:
            try:
                memory_health = self.memory.health()
            except Exception as exc:
                memory_health = {
                    "status": "ERROR",
                    "error_type": type(exc).__name__,
                }

        research_health = {"status": "NOT_CONNECTED"}
        if self.research_agent is not None:
            try:
                research_health = self.research_agent.health()
            except Exception as exc:
                research_health = {
                    "status": "ERROR",
                    "error_type": type(exc).__name__,
                }

        ai_health = {"status": "NOT_CHECKED"}
        if check_ai:
            if self.connector is None:
                ai_health = {"status": "NOT_CONNECTED"}
            else:
                try:
                    ai_health = self.connector.check_status()
                except Exception as exc:
                    ai_health = {
                        "status": "ERROR",
                        "error_type": type(exc).__name__,
                    }

        connected = (
            facade_health.get("status") == "READY"
            and memory_health.get("status") == "ONLINE"
            and research_health.get("status") in (
                "ONLINE", "READY", "CONNECTED"
            )
            and not self.initialization_errors
        )

        return {
            "system": "NEXUS X",
            "version": self.VERSION,
            "status": "READY" if connected else "PARTIAL",
            "secure_facade": facade_health,
            "memory": memory_health,
            "research": research_health,
            "ai": ai_health,
            "initialization_errors": list(self.initialization_errors),
            "dual_approval_required": True,
            "file_application_allowed": False,
            "code_execution_allowed": False,
        }

    def create_code_draft(self, task, model, relative_path):
        if self.secure_facade is None:
            return {"status": "SECURE_FACADE_NOT_CONNECTED"}

        try:
            result = self.secure_facade.create_code_draft(
                task,
                model,
                relative_path,
            )
            if not isinstance(result, dict):
                return {"status": "INVALID_FACADE_RESPONSE"}
            return result
        except Exception as exc:
            return {
                "status": "ERROR",
                "error_type": type(exc).__name__,
            }

    def approve_draft(self, engine_approval_id, approved):
        if self.secure_facade is None:
            return {"status": "SECURE_FACADE_NOT_CONNECTED"}

        if not isinstance(approved, bool):
            return {"status": "REJECTED", "reason": "INVALID_DECISION"}

        try:
            result = self.secure_facade.approve_draft(
                engine_approval_id,
                approved,
            )
            if not isinstance(result, dict):
                return {"status": "INVALID_APPROVAL_RESPONSE"}
            return result
        except Exception as exc:
            return {
                "status": "ERROR",
                "error_type": type(exc).__name__,
            }

    def apply_approved_draft(self, engine_approval_id):
        return {
            "status": "BLOCKED",
            "reason": "FILE_APPLICATION_DISABLED_IN_V6_3",
            "file_modified": False,
            "execution_allowed": False,
        }

    def remember_context(
        self,
        content,
        category="development",
        tags=None,
        source="nexus_v6_3",
    ):
        if self.memory is None:
            return {"status": "MEMORY_NOT_CONNECTED"}

        try:
            return self.memory.remember(
                content,
                category=category,
                tags=tags,
                source=source,
            )
        except Exception as exc:
            return {
                "status": "ERROR",
                "error_type": type(exc).__name__,
            }

    def recall_context(
        self,
        query="",
        category=None,
        tags=None,
        limit=10,
    ):
        if self.memory is None:
            return {
                "status": "MEMORY_NOT_CONNECTED",
                "results": [],
            }

        try:
            return self.memory.recall(
                query=query,
                category=category,
                tags=tags,
                limit=limit,
            )
        except Exception as exc:
            return {
                "status": "ERROR",
                "error_type": type(exc).__name__,
                "results": [],
            }

    def prepare_research(self, query):
        if self.research_agent is None:
            return {"status": "RESEARCH_NOT_CONNECTED"}

        try:
            result = self.research_agent.prepare(query)
            if not isinstance(result, dict):
                return {"status": "INVALID_RESEARCH_RESPONSE"}
            return result
        except Exception as exc:
            return {
                "status": "ERROR",
                "error_type": type(exc).__name__,
                "research_performed": False,
            }

    def self_test(self):
        checks = {
            "execution_disabled": self.EXECUTION_ALLOWED is False,
            "file_application_disabled": (
                self.FILE_APPLICATION_ALLOWED is False
            ),
            "secure_facade_connected": (
                self.secure_facade is not None
            ),
            "memory_connected": self.memory is not None,
            "research_interface_connected": (
                self.research_agent is not None
            ),
            "ai_connector_initialized": self.connector is not None,
            "apply_operation_blocked": (
                self.apply_approved_draft("test").get("status")
                == "BLOCKED"
            ),
        }

        passed = sum(value is True for value in checks.values())

        return {
            "status": "PASS" if passed == len(checks) else "PARTIAL",
            "version": self.VERSION,
            "tests_passed": passed,
            "tests_total": len(checks),
            "checks": checks,
            "execution_allowed": False,
            "file_application_allowed": False,
        }


if __name__ == "__main__":
    import json

    platform = NexusXUnifiedPlatformV63()
    print(json.dumps(platform.health(), indent=2))
    print(json.dumps(platform.self_test(), indent=2))

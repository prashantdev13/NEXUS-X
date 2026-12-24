import sys
from pathlib import Path
from copy import deepcopy

ROOT = Path(__file__).resolve().parents[1]

MODULE_PATHS = [
    ROOT / "01_CENTRAL_BRAIN",
    ROOT / "07_AUTONOMY",
    ROOT / "09_DEVELOPMENT_LAB",
    ROOT / "10_SECURITY_CENTER",
    ROOT / "14_MODEL_CENTER"
]

for module_path in MODULE_PATHS:
    path_string = str(module_path)
    if path_string not in sys.path:
        sys.path.insert(0, path_string)

from agent_orchestrator_v1 import NexusAgentOrchestratorV1
from runtime_integration_v7 import NexusRuntimeIntegrationV7
from local_ai_development_assistant_v1 import LocalAIDevelopmentAssistant


class NexusAgentOrchestratorV2(NexusAgentOrchestratorV1):

    VERSION = "2.0.0"
    EXECUTION_ALLOWED = False

    def __init__(self):
        super().__init__()

        self.runtime = NexusRuntimeIntegrationV7()
        self.runtime_init = None
        self.memory_manager = None
        self.local_ai_assistant = None

        self._connect_runtime_memory()

        self.local_ai_assistant = LocalAIDevelopmentAssistant(
            self.ollama,
            self.planner,
            self.draft_generator
        )

    def _connect_runtime_memory(self):

        try:
            self.runtime_init = self.runtime.initialize()

            if self.runtime_init.get("status") not in (
                "INITIALIZED",
                "ALREADY_INITIALIZED"
            ):
                return {
                    "status": "RUNTIME_INITIALIZATION_FAILED",
                    "details": self.runtime_init,
                    "execution_allowed": False
                }

            self.memory_manager = self.runtime.components.get(
                "memory_manager"
            )

            if self.memory_manager is None:
                return {
                    "status": "MEMORY_NOT_AVAILABLE",
                    "execution_allowed": False
                }

            return {
                "status": "CONNECTED",
                "memory_version": getattr(
                    self.memory_manager,
                    "VERSION",
                    "UNKNOWN"
                ),
                "execution_allowed": False
            }

        except Exception as exc:
            self.memory_manager = None

            return {
                "status": "CONNECTION_ERROR",
                "reason": type(exc).__name__,
                "execution_allowed": False
            }

    def health(self):

        result = super().health()

        agents = result.get("agents", {})

        agents["DEVELOPER"] = (
            "LOCAL_AI_ASSISTANT_CONNECTED"
            if self.local_ai_assistant is not None
            else "NOT_CONNECTED"
        )

        agents["MEMORY"] = (
            "RUNTIME_V7_CONNECTED"
            if self.memory_manager is not None
            else "NOT_CONNECTED"
        )

        agents["RESEARCH"] = "NOT_CONNECTED"

        return {
            **result,
            "version": self.VERSION,
            "agents": agents,
            "runtime_memory_connected": (
                self.memory_manager is not None
            ),
            "local_ai_assistant_connected": (
                self.local_ai_assistant is not None
            ),
            "execution_allowed": False
        }

    def remember_context(
        self,
        content,
        category="development",
        tags=None,
        source="nexus_agent"
    ):

        if self.memory_manager is None:
            return {
                "status": "MEMORY_NOT_CONNECTED",
                "execution_allowed": False
            }

        return self.memory_manager.remember(
            content,
            category=category,
            tags=tags,
            source=source
        )

    def recall_context(
        self,
        query="",
        category=None,
        tags=None,
        limit=10
    ):

        if self.memory_manager is None:
            return {
                "status": "MEMORY_NOT_CONNECTED",
                "results": [],
                "execution_allowed": False
            }

        return self.memory_manager.recall(
            query=query,
            category=category,
            tags=tags,
            limit=limit
        )

    def memory_status(self):

        if self.memory_manager is None:
            return {
                "status": "MEMORY_NOT_CONNECTED",
                "execution_allowed": False
            }

        return self.memory_manager.get_stats()

    def request_code_suggestion(self, model, task):

        if self.local_ai_assistant is None:
            return {
                "status": "LOCAL_AI_ASSISTANT_NOT_CONNECTED",
                "execution_allowed": False
            }

        availability = self.check_local_ai()

        if availability.get("status") != "ONLINE":
            return {
                "status": "AI_ENGINE_OFFLINE",
                "execution_allowed": False
            }

        if not self.model_manager.is_model_available(model):
            return {
                "status": "MODEL_NOT_AVAILABLE",
                "execution_allowed": False
            }

        result = self.local_ai_assistant.request_code_suggestion(
            model,
            task
        )

        if isinstance(result, dict):
            return {
                **result,
                "execution_allowed": False
            }

        return {
            "status": "INVALID_AI_RESPONSE",
            "execution_allowed": False
        }

    def run_self_test(self):

        base_report = super().run_self_test()

        tests = []

        def check(name, condition):
            tests.append({
                "test": name,
                "status": "PASS" if condition else "FAIL"
            })

        check(
            "runtime_v7_initialized",
            isinstance(self.runtime_init, dict)
            and self.runtime_init.get("status") in (
                "INITIALIZED",
                "ALREADY_INITIALIZED"
            )
        )

        check(
            "runtime_memory_connected",
            self.memory_manager is not None
        )

        check(
            "local_ai_assistant_connected",
            self.local_ai_assistant is not None
        )

        check(
            "research_agent_truthfully_unconnected",
            self.health()["agents"]["RESEARCH"] == "NOT_CONNECTED"
        )

        check(
            "execution_disabled",
            self.EXECUTION_ALLOWED is False
        )

        base_ok = base_report.get("status") == "PASS"
        passed = sum(
            item["status"] == "PASS"
            for item in tests
        )
        failed = len(tests) - passed

        return {
            "status": (
                "PASS"
                if base_ok and failed == 0
                else "FAIL"
            ),
            "version": self.VERSION,
            "base_report": base_report,
            "total": len(tests),
            "passed": passed,
            "failed": failed,
            "tests": tests,
            "execution_allowed": False
        }

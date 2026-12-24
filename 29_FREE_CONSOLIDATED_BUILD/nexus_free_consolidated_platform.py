from pathlib import Path
import sys


class NexusFreeConsolidatedPlatform:
    VERSION = "1.0.0"
    EXECUTION_ALLOWED = False
    FILE_APPLICATION_ALLOWED = False
    AUTOMATIC_MEMORY_WRITE = False

    def __init__(self, project_root, connector=None, developer=None,
                 index_builder=None, index_searcher=None,
                 agent_registry=None, orchestrator=None):
        self.root = Path(project_root).resolve()
        if not self.root.is_dir():
            raise ValueError("Invalid project root")

        self.connector = connector
        self.developer = developer
        self.index_builder = index_builder
        self.index_searcher = index_searcher
        self.agent_registry = agent_registry
        self.orchestrator = orchestrator
        self.knowledge_index = None

    @classmethod
    def build_local(cls, project_root, timeout=60):
        root = Path(project_root).resolve()
        folders = [
            root / "22_AGENT_PLATFORM_V5",
            root / "23_UNIFIED_PLATFORM_V6",
            root / "25_SELF_DEVELOPMENT_V6_7",
            root / "08_KNOWLEDGE_LAB",
            root / "26_CENTRAL_ORCHESTRATION_V6_8",
        ]

        for folder in folders:
            if not folder.is_dir():
                raise ImportError("Missing component folder: " + folder.name)
            if str(folder) not in sys.path:
                sys.path.insert(0, str(folder))

        from nexus_v6_ollama_connector import NexusOllamaConnectorV6
        from nexus_v6_7_1_code_draft_guard import (
            NexusV671SelfDevelopmentEngine
        )
        from knowledge_indexer_v1 import build_index
        from knowledge_search_v1 import search_index
        from nexus_v6_8_central_orchestrator import (
            NexusV68AgentRegistry,
            NexusV68CentralOrchestrator,
        )

        connector = NexusOllamaConnectorV6(
            request_timeout=timeout,
            health_timeout=5
        )

        developer = NexusV671SelfDevelopmentEngine.from_local_ollama(
            project_root=root,
            model_timeout=timeout
        )

        orchestrator = NexusV68CentralOrchestrator()
        registry = orchestrator.registry

        return cls(
            project_root=root,
            connector=connector,
            developer=developer,
            index_builder=build_index,
            index_searcher=search_index,
            agent_registry=registry,
            orchestrator=orchestrator
        )

    def health(self, check_ai=False):
        ai = {"status": "NOT_CHECKED"}
        if check_ai and self.connector:
            try:
                ai = self.connector.check_status()
            except Exception as exc:
                ai = {"status": "ERROR", "reason": type(exc).__name__}

        return {
            "version": self.VERSION,
            "status": "ONLINE",
            "ai": ai,
            "self_development": (
                "CONNECTED" if self.developer else "NOT_CONNECTED"
            ),
            "knowledge": (
                "CONNECTED"
                if self.index_builder and self.index_searcher
                else "NOT_CONNECTED"
            ),
            "agent_registry": (
                "CONNECTED" if self.agent_registry else "NOT_CONNECTED"
            ),
            "orchestrator": (
                "CONNECTED" if self.orchestrator else "NOT_CONNECTED"
            ),
            "research": "NOT_CONNECTED",
            "automatic_memory_write": False,
            "file_application_allowed": False,
            "execution_allowed": False
        }

    def ask_ai(self, model, prompt, allow_live=False):
        if allow_live is not True:
            return {"status": "LIVE_AI_OPT_IN_REQUIRED"}

        if not self.connector:
            return {"status": "AI_NOT_CONNECTED"}

        try:
            result = self.connector.generate_text(model=model, prompt=prompt)
            if not isinstance(result, dict):
                return {"status": "INVALID_RESPONSE"}
            result["execution_allowed"] = False
            return result
        except Exception as exc:
            return {"status": "AI_REQUEST_FAILED",
                    "reason": type(exc).__name__,
                    "execution_allowed": False}

    def develop_task(self, description, model, relative_path,
                     allow_live=False):
        if allow_live is not True:
            return {"status": "LIVE_AI_OPT_IN_REQUIRED",
                    "execution_allowed": False,
                    "file_application_allowed": False}

        if not self.developer:
            return {"status": "SELF_DEVELOPMENT_NOT_CONNECTED"}

        try:
            result = self.developer.submit_task(
                description=description,
                model=model,
                relative_path=relative_path,
                allow_live=True
            )
            if isinstance(result, dict):
                result["execution_allowed"] = False
                result["file_application_allowed"] = False
                result["automatic_memory_write"] = False
            return result
        except Exception as exc:
            return {"status": "DEVELOPMENT_FAILED",
                    "reason": type(exc).__name__,
                    "execution_allowed": False,
                    "file_application_allowed": False}

    def search_knowledge(self, query, limit=10):
        if not isinstance(query, str) or not query.strip():
            return {"status": "INVALID_QUERY", "results": []}

        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
            return {"status": "INVALID_LIMIT", "results": []}

        if not self.index_builder or not self.index_searcher:
            return {"status": "KNOWLEDGE_NOT_CONNECTED", "results": []}

        try:
            if self.knowledge_index is None:
                self.knowledge_index = self.index_builder(self.root)

            result = self.index_searcher(
                self.knowledge_index, query, limit=limit
            )
            return result if isinstance(result, dict) else {
                "status": "INVALID_SEARCH_RESPONSE", "results": []
            }
        except Exception as exc:
            return {"status": "KNOWLEDGE_SEARCH_FAILED",
                    "reason": type(exc).__name__, "results": []}

    def plan_agent_task(self, description, capability, priority=3):
        if not self.orchestrator:
            return {"status": "ORCHESTRATOR_NOT_CONNECTED"}

        try:
            return self.orchestrator.submit_task(
                description=description,
                capability=capability,
                priority=priority
            )
        except Exception as exc:
            return {"status": "TASK_PLANNING_FAILED",
                    "reason": type(exc).__name__}

    def safety_status(self):
        return {
            "code_execution": False,
            "file_application": False,
            "automatic_memory_write": False,
            "external_api_default": False,
            "project_root": str(self.root)
        }



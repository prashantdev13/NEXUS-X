from pathlib import Path


class NexusV70UnifiedCore:
    VERSION = "7.0.0"
    EXECUTION_ALLOWED = False
    FILE_APPLICATION_ALLOWED = False
    AUTOMATIC_MEMORY_WRITE = False

    def __init__(
        self,
        project_root,
        ai_connector,
        self_development=None,
        index_builder=None,
        index_searcher=None,
    ):
        self.project_root = Path(project_root).resolve()

        if not self.project_root.is_dir():
            raise ValueError("Project root must be an existing directory")

        self.ai_connector = ai_connector
        self.self_development = self_development
        self.index_builder = index_builder
        self.index_searcher = index_searcher
        self._knowledge_index = None

        if ai_connector is None:
            raise ValueError("AI connector is required")

        self.research_status = "NOT_CONNECTED_PROVIDER_CHALLENGE"

    @classmethod
    def from_local_ollama(cls, project_root, model_timeout=60):
        root = Path(project_root).resolve()

        if not root.is_dir():
            raise ValueError("Project root does not exist")

        import sys

        v5_folder = root / "22_AGENT_PLATFORM_V5"
        v6_folder = root / "23_UNIFIED_PLATFORM_V6"
        dev_folder = root / "25_SELF_DEVELOPMENT_V6_7"
        knowledge_folder = root / "08_KNOWLEDGE_LAB"

        for folder in (
            v5_folder,
            v6_folder,
            dev_folder,
            knowledge_folder,
        ):
            if not folder.is_dir():
                raise ImportError("Required component folder missing")

            folder_text = str(folder)
            if folder_text not in sys.path:
                sys.path.insert(0, folder_text)

        from nexus_v6_ollama_connector import NexusOllamaConnectorV6
        from nexus_v6_7_1_code_draft_guard import (
            NexusV671SelfDevelopmentEngine,
        )
        from knowledge_indexer_v1 import build_index
        from knowledge_search_v1 import search_index

        connector = NexusOllamaConnectorV6(
            request_timeout=model_timeout,
            health_timeout=5,
        )

        developer = NexusV671SelfDevelopmentEngine.from_local_ollama(
            project_root=root,
            model_timeout=model_timeout,
        )

        return cls(
            project_root=root,
            ai_connector=connector,
            self_development=developer,
            index_builder=build_index,
            index_searcher=search_index,
        )

    def health(self, check_ai=False):
        ai_status = {"status": "NOT_CHECKED"}

        if check_ai:
            try:
                ai_status = self.ai_connector.check_status()
            except Exception as exc:
                ai_status = {
                    "status": "ERROR",
                    "reason": type(exc).__name__,
                }

        dev_status = (
            self.self_development.health()
            if self.self_development is not None
            else {"status": "NOT_CONNECTED"}
        )

        return {
            "version": self.VERSION,
            "status": "ONLINE",
            "ai": ai_status,
            "self_development": dev_status,
            "knowledge": (
                "CONNECTED"
                if self.index_builder and self.index_searcher
                else "NOT_CONNECTED"
            ),
            "research": self.research_status,
            "automatic_memory_write": False,
            "file_application_allowed": False,
            "execution_allowed": False,
        }

    def ask_ai(self, model, prompt, allow_live=False):
        if allow_live is not True:
            return {
                "status": "LIVE_AI_OPT_IN_REQUIRED",
                "execution_allowed": False,
            }

        try:
            result = self.ai_connector.generate_text(
                model=model,
                prompt=prompt,
            )
            if not isinstance(result, dict):
                return {
                    "status": "INVALID_AI_RESPONSE",
                    "execution_allowed": False,
                }

            result["execution_allowed"] = False
            return result
        except Exception as exc:
            return {
                "status": "AI_REQUEST_FAILED",
                "reason": type(exc).__name__,
                "execution_allowed": False,
            }

    def develop_task(
        self,
        description,
        model,
        relative_path,
        allow_live=False,
    ):
        if allow_live is not True:
            return {
                "status": "LIVE_AI_OPT_IN_REQUIRED",
                "execution_allowed": False,
                "file_application_allowed": False,
            }

        if self.self_development is None:
            return {
                "status": "SELF_DEVELOPMENT_NOT_CONNECTED",
                "execution_allowed": False,
                "file_application_allowed": False,
            }

        try:
            result = self.self_development.submit_task(
                description=description,
                model=model,
                relative_path=relative_path,
                allow_live=True,
            )

            if not isinstance(result, dict):
                return {
                    "status": "INVALID_DEVELOPMENT_RESPONSE",
                    "execution_allowed": False,
                    "file_application_allowed": False,
                }

            result["execution_allowed"] = False
            result["file_application_allowed"] = False
            result["automatic_memory_write"] = False
            return result

        except Exception as exc:
            return {
                "status": "DEVELOPMENT_REQUEST_FAILED",
                "reason": type(exc).__name__,
                "execution_allowed": False,
                "file_application_allowed": False,
            }

    def search_knowledge(self, query, limit=10):
        if not isinstance(query, str) or not query.strip():
            return {"status": "INVALID_QUERY", "results": []}

        if isinstance(limit, bool) or not isinstance(limit, int):
            return {"status": "INVALID_LIMIT", "results": []}

        if not 1 <= limit <= 100:
            return {"status": "INVALID_LIMIT", "results": []}

        if not callable(self.index_builder) or not callable(self.index_searcher):
            return {"status": "KNOWLEDGE_NOT_CONNECTED", "results": []}

        try:
            if self._knowledge_index is None:
                self._knowledge_index = self.index_builder(
                    self.project_root,
                )

            result = self.index_searcher(
                self._knowledge_index,
                query,
                limit=limit,
            )

            if not isinstance(result, dict):
                return {"status": "INVALID_SEARCH_RESPONSE", "results": []}

            return result

        except Exception as exc:
            return {
                "status": "KNOWLEDGE_SEARCH_FAILED",
                "reason": type(exc).__name__,
                "results": [],
            }

    def research_search(self, query, allow_live=False):
        return {
            "status": "PROVIDER_NOT_CONNECTED",
            "reason": self.research_status,
            "research_performed": False,
            "execution_allowed": False,
        }

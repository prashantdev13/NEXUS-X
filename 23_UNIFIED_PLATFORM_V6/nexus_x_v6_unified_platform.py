import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MODULE_FOLDERS = [
    "01_CENTRAL_BRAIN",
    "07_AUTONOMY",
    "09_DEVELOPMENT_LAB",
    "10_SECURITY_CENTER",
    "14_MODEL_CENTER",
    "22_AGENT_PLATFORM_V4",
    "22_AGENT_PLATFORM_V5",
]

for folder in MODULE_FOLDERS:
    module_path = str(ROOT / folder)
    if module_path not in sys.path:
        sys.path.insert(0, module_path)


class NexusV6MemoryAdapter:
    """
    Compatibility adapter:
    V2-style remember/recall/get_stats interface
    backed by V5 append-only JSONL memory.
    """

    VERSION = "6.0.0"
    execution_allowed = False

    def __init__(self, memory):
        self.memory = memory

    def remember(
        self,
        content,
        category="general",
        tags=None,
        source="nexus_v6"
    ):
        if not isinstance(content, str) or not content.strip():
            return {"status": "REJECTED", "reason": "INVALID_CONTENT"}

        if not isinstance(category, str) or not category.strip():
            return {"status": "REJECTED", "reason": "INVALID_CATEGORY"}

        if tags is None:
            tags = []

        if not isinstance(tags, (list, tuple)):
            return {"status": "REJECTED", "reason": "INVALID_TAGS"}

        if any(not isinstance(tag, str) or not tag.strip() for tag in tags):
            return {"status": "REJECTED", "reason": "INVALID_TAG"}

        envelope = {
            "content": content.strip(),
            "tags": [tag.strip().lower() for tag in tags],
            "source": str(source),
        }

        try:
            result = self.memory.remember(
                category.strip().lower(),
                json.dumps(envelope, ensure_ascii=False)
            )
            return {
                **result,
                "execution_allowed": False
            }
        except (ValueError, TypeError, OSError) as exc:
            return {
                "status": "ERROR",
                "reason": type(exc).__name__,
                "execution_allowed": False
            }

    def recall(
        self,
        query="",
        category=None,
        tags=None,
        limit=10
    ):
        if not isinstance(query, str):
            return {"status": "REJECTED", "results": []}

        if isinstance(limit, bool) or not isinstance(limit, int):
            return {"status": "REJECTED", "results": []}

        if not 1 <= limit <= 100:
            return {"status": "REJECTED", "results": []}

        if tags is None:
            tags = []

        if not isinstance(tags, (list, tuple)):
            return {"status": "REJECTED", "results": []}

        if any(not isinstance(tag, str) for tag in tags):
            return {"status": "REJECTED", "results": []}

        try:
            records = self.memory.recall(
                category=category,
                limit=1000
            )
        except (ValueError, TypeError, OSError):
            return {"status": "ERROR", "results": []}

        matches = []
        query_text = query.strip().lower()
        required_tags = {tag.strip().lower() for tag in tags}

        for record in records:
            raw = record.get("content", "")

            try:
                envelope = json.loads(raw)
                if not isinstance(envelope, dict):
                    raise ValueError("Invalid memory envelope")
            except (ValueError, TypeError):
                envelope = {
                    "content": raw,
                    "tags": [],
                    "source": "legacy"
                }

            content = str(envelope.get("content", ""))
            record_tags = set(envelope.get("tags", []))

            searchable = (
                content + " " +
                str(record.get("category", "")) + " " +
                " ".join(record_tags)
            ).lower()

            if query_text and query_text not in searchable:
                continue

            if not required_tags.issubset(record_tags):
                continue

            matches.append({
                "id": record.get("id"),
                "content": content,
                "category": record.get("category"),
                "tags": sorted(record_tags),
                "source": envelope.get("source", "legacy"),
                "timestamp": record.get("timestamp"),
            })

        matches = matches[-limit:]

        return {
            "status": "OK",
            "count": len(matches),
            "results": matches,
            "execution_allowed": False
        }

    def get_stats(self):
        try:
            records = self.memory.recall(limit=1000)
        except (ValueError, TypeError, OSError):
            return {"status": "ERROR", "total_memories": 0}

        categories = {}
        for record in records:
            category = record.get("category", "unknown")
            categories[category] = categories.get(category, 0) + 1

        return {
            "status": "OK",
            "total_memories": len(records),
            "categories": categories,
            "execution_allowed": False
        }

    def health(self):
        return self.memory.health()


class NexusXUnifiedPlatformV6:

    VERSION = "6.0.0"
    EXECUTION_ALLOWED = False

    def __init__(self, project_root=None, connector=None):
        self.project_root = (
            Path(project_root).resolve()
            if project_root is not None
            else ROOT.resolve()
        )

        self.initialization_errors = []
        self.legacy_runtime = None
        self.legacy_runtime_result = None
        self.integration_controller = None
        self.research_agent = None

        self.engine = None
        self.connector = None
        self.developer = None
        self.memory = None

        self._initialize_components(connector)

    def _initialize_components(self, connector):
        try:
            from master_integration_controller_v2 import (
                MasterIntegrationControllerV2
            )
            self.integration_controller = MasterIntegrationControllerV2()
        except Exception as exc:
            self.initialization_errors.append(
                "integration_controller:" + type(exc).__name__
            )

        try:
            from runtime_integration_v7 import NexusRuntimeIntegrationV7

            self.legacy_runtime = NexusRuntimeIntegrationV7()
            self.legacy_runtime_result = self.legacy_runtime.initialize()
        except Exception as exc:
            self.initialization_errors.append(
                "legacy_runtime:" + type(exc).__name__
            )

        try:
            from research_agent_v4 import ResearchAgentV4
            self.research_agent = ResearchAgentV4()
        except Exception as exc:
            self.initialization_errors.append(
                "research_interface:" + type(exc).__name__
            )

        try:
            from nexus_v5_engine import NexusV5Engine
            from nexus_v5_ai_connector import NexusOllamaConnectorV5
            from nexus_v5_developer_v2 import NexusV5DeveloperV2
            from nexus_v5_project_memory_v1 import (
                NexusV5ProjectMemoryV1
            )

            self.engine = NexusV5Engine(
                project_root=self.project_root
            )

            self.connector = (
                connector
                if connector is not None
                else NexusOllamaConnectorV5()
            )

            self.developer = NexusV5DeveloperV2(
                self.engine,
                self.connector
            )

            # Keep persistent memory data inside the V5 folder,
            # not in the project root.
            memory_root = ROOT / "22_AGENT_PLATFORM_V5"
            persistent_memory = NexusV5ProjectMemoryV1(memory_root)
            self.memory = NexusV6MemoryAdapter(persistent_memory)

        except Exception as exc:
            self.initialization_errors.append(
                "v5_development:" + type(exc).__name__
            )

    def inspect_modules(self):
        if self.integration_controller is None:
            return {
                "status": "NOT_AVAILABLE",
                "modules": {}
            }

        return self.integration_controller.get_system_status()

    def health(self, check_ai=False):
        ai = {"status": "NOT_CHECKED"}

        if check_ai and self.connector is not None:
            ai = self.connector.check_status()

        runtime_status = "NOT_CONNECTED"
        if isinstance(self.legacy_runtime_result, dict):
            runtime_status = self.legacy_runtime_result.get(
                "status", "UNKNOWN"
            )

        return {
            "system": "NEXUS X",
            "version": self.VERSION,
            "status": "ONLINE",
            "legacy_runtime": runtime_status,
            "development_engine": (
                "CONNECTED" if self.engine is not None else "NOT_CONNECTED"
            ),
            "developer": (
                "CONNECTED" if self.developer is not None else "NOT_CONNECTED"
            ),
            "memory": (
                "CONNECTED" if self.memory is not None else "NOT_CONNECTED"
            ),
            "research": (
                self.research_agent.health()
                if self.research_agent is not None
                else {"status": "NOT_CONNECTED"}
            ),
            "ai": ai,
            "initialization_errors": list(self.initialization_errors),
            "execution_allowed": False
        }

    def create_code_draft(self, task, model, relative_path):
        if self.engine is None or self.developer is None:
            return {
                "status": "DEVELOPMENT_ENGINE_NOT_CONNECTED",
                "execution_allowed": False
            }

        try:
            plan = self.engine.prepare_task(task)

            development = self.developer.develop(
                task_id=plan["task_id"],
                model=model,
                task=task,
                relative_path=relative_path
            )

            return {
                "status": development.get("status", "UNKNOWN"),
                "plan": plan,
                "development": development,
                "execution_allowed": False
            }

        except (ValueError, TypeError, OSError, KeyError) as exc:
            return {
                "status": "ERROR",
                "reason": type(exc).__name__,
                "execution_allowed": False
            }

    def approve_draft(self, approval_id):
        if self.engine is None:
            return {"status": "ENGINE_NOT_CONNECTED"}

        try:
            return {
                **self.engine.approve(approval_id),
                "execution_allowed": False
            }
        except (ValueError, TypeError) as exc:
            return {
                "status": "REJECTED",
                "reason": str(exc),
                "execution_allowed": False
            }

    def apply_approved_draft(self, approval_id):
        if self.engine is None:
            return {"status": "ENGINE_NOT_CONNECTED"}

        try:
            result = self.engine.apply_approved_draft(approval_id)
            return {
                **result,
                "execution_allowed": False
            }
        except (ValueError, TypeError, OSError, PermissionError) as exc:
            return {
                "status": "REJECTED",
                "reason": str(exc),
                "execution_allowed": False
            }

    def remember_context(
        self,
        content,
        category="development",
        tags=None,
        source="nexus_v6"
    ):
        if self.memory is None:
            return {"status": "MEMORY_NOT_CONNECTED"}

        return self.memory.remember(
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
        if self.memory is None:
            return {
                "status": "MEMORY_NOT_CONNECTED",
                "results": []
            }

        return self.memory.recall(
            query=query,
            category=category,
            tags=tags,
            limit=limit
        )

    def memory_status(self):
        if self.memory is None:
            return {"status": "MEMORY_NOT_CONNECTED"}

        return self.memory.get_stats()

    def prepare_research(self, query):
        if self.research_agent is None:
            return {"status": "RESEARCH_NOT_CONNECTED"}

        return self.research_agent.prepare(query)

    def self_test(self):
        checks = {}

        checks["execution_disabled"] = (
            self.EXECUTION_ALLOWED is False
        )

        checks["project_root_inside_expected_folder"] = (
            self.project_root == ROOT.resolve()
        )

        checks["engine_connected"] = self.engine is not None
        checks["developer_connected"] = self.developer is not None
        checks["memory_adapter_connected"] = self.memory is not None
        checks["research_interface_connected"] = (
            self.research_agent is not None
        )

        if self.engine is not None:
            try:
                checks["engine_self_test"] = (
                    self.engine.self_test().get("status") == "PASS"
                )
            except Exception:
                checks["engine_self_test"] = False

        if self.memory is not None:
            checks["memory_interface_compatible"] = all(
                callable(getattr(self.memory, method, None))
                for method in ("remember", "recall", "get_stats")
            )

        passed = sum(1 for value in checks.values() if value)
        total = len(checks)

        return {
            "status": "PASS" if passed == total else "PARTIAL",
            "version": self.VERSION,
            "passed": passed,
            "total": total,
            "failed": total - passed,
            "checks": checks,
            "execution_allowed": False
        }


if __name__ == "__main__":
    platform = NexusXUnifiedPlatformV6()
    print(json.dumps(platform.health(), indent=2))
    print(json.dumps(platform.self_test(), indent=2))

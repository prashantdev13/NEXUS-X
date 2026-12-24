import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V5_DIR = ROOT / "22_AGENT_PLATFORM_V5"
V6_DIR = ROOT / "23_UNIFIED_PLATFORM_V6"

for folder in (V5_DIR, V6_DIR):
    path = str(folder)
    if path not in sys.path:
        sys.path.insert(0, path)


class NexusV65RequestValidator:
    VERSION = "6.5.0"

    @staticmethod
    def validate_ai_request(request):
        if not isinstance(request, dict):
            return False, "REQUEST_MUST_BE_OBJECT"

        model = request.get("model")
        prompt = request.get("prompt")

        if not isinstance(model, str) or not model.strip():
            return False, "INVALID_MODEL"

        if len(model.strip()) > 120:
            return False, "MODEL_NAME_TOO_LONG"

        if not re.fullmatch(r"[A-Za-z0-9._:/-]+", model.strip()):
            return False, "INVALID_MODEL_CHARACTERS"

        if not isinstance(prompt, str) or not prompt.strip():
            return False, "INVALID_PROMPT"

        if len(prompt) > 15000:
            return False, "PROMPT_TOO_LARGE"

        return True, "VALID"

    @staticmethod
    def validate_ai_response(response):
        if not isinstance(response, dict):
            return False, "RESPONSE_MUST_BE_OBJECT"

        text = response.get("response")

        if not isinstance(text, str):
            return False, "MISSING_RESPONSE_TEXT"

        if len(text) > 50000:
            return False, "RESPONSE_TOO_LARGE"

        return True, "VALID"


class NexusV65AIConnector:
    VERSION = "6.5.0"

    def __init__(self, connector):
        if connector is None:
            raise ValueError("AI connector is required")
        self.connector = connector

    def health(self):
        return {
            "status": "NOT_CHECKED",
            "live_calls_enabled": False,
            "execution_allowed": False,
        }

    def generate_text(self, model, prompt, allow_live=False):
        valid, reason = NexusV65RequestValidator.validate_ai_request({
            "model": model,
            "prompt": prompt,
        })

        if not valid:
            return {
                "status": "REJECTED",
                "reason": reason,
                "execution_allowed": False,
            }

        if allow_live is not True:
            return {
                "status": "LIVE_CALL_DISABLED",
                "execution_allowed": False,
            }

        status_method = getattr(self.connector, "check_status", None)
        request_method = getattr(self.connector, "_request", None)

        if not callable(status_method) or not callable(request_method):
            return {
                "status": "CONNECTOR_INTERFACE_UNAVAILABLE",
                "execution_allowed": False,
            }

        try:
            runtime = status_method()

            if not isinstance(runtime, dict) or runtime.get("status") != "ONLINE":
                return {
                    "status": "AI_RUNTIME_NOT_ONLINE",
                    "runtime": runtime if isinstance(runtime, dict) else {},
                    "execution_allowed": False,
                }

            models = runtime.get("models", [])
            available = []

            if isinstance(models, list):
                for item in models:
                    if isinstance(item, dict):
                        name = item.get("name")
                        if isinstance(name, str):
                            available.append(name)

            if available and model not in available:
                return {
                    "status": "MODEL_NOT_AVAILABLE",
                    "execution_allowed": False,
                }

            result = request_method(
                "/api/generate",
                method="POST",
                payload={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                },
            )

            valid_response, response_reason = (
                NexusV65RequestValidator.validate_ai_response(result)
            )

            if not valid_response:
                return {
                    "status": "INVALID_AI_RESPONSE",
                    "reason": response_reason,
                    "execution_allowed": False,
                }

            return {
                "status": "RESPONSE_RECEIVED",
                "model": model,
                "response": result["response"],
                "execution_allowed": False,
            }

        except Exception as exc:
            return {
                "status": "AI_REQUEST_FAILED",
                "reason": type(exc).__name__,
                "execution_allowed": False,
            }


class NexusV65MemoryBridge:
    VERSION = "6.5.0"
    MAX_CONTEXT_RECORDS = 10
    MAX_CONTEXT_ITEM_LENGTH = 4000

    def __init__(self, memory_adapter):
        if memory_adapter is None:
            raise ValueError("Memory adapter is required")
        self.memory = memory_adapter

    def health(self):
        try:
            result = self.memory.health()
            return {
                "status": result.get("status", "UNKNOWN"),
                "bridge": "CONNECTED",
                "automatic_storage": False,
                "execution_allowed": False,
            }
        except Exception as exc:
            return {
                "status": "ERROR",
                "reason": type(exc).__name__,
                "execution_allowed": False,
            }

    def build_context(self, query="", category=None, tags=None, limit=5):
        if not isinstance(query, str):
            return {"status": "REJECTED", "reason": "INVALID_QUERY"}

        if isinstance(limit, bool) or not isinstance(limit, int):
            return {"status": "REJECTED", "reason": "INVALID_LIMIT"}

        if not 1 <= limit <= self.MAX_CONTEXT_RECORDS:
            return {"status": "REJECTED", "reason": "INVALID_LIMIT"}

        try:
            result = self.memory.recall(
                query=query,
                category=category,
                tags=tags,
                limit=limit,
            )

            if not isinstance(result, dict) or result.get("status") != "OK":
                return {
                    "status": "MEMORY_RECALL_FAILED",
                    "context": [],
                    "execution_allowed": False,
                }

            context = []

            for item in result.get("results", []):
                if not isinstance(item, dict):
                    continue

                content = item.get("content", "")
                if not isinstance(content, str):
                    continue

                context.append({
                    "id": item.get("id"),
                    "category": item.get("category"),
                    "content": content[:self.MAX_CONTEXT_ITEM_LENGTH],
                    "tags": item.get("tags", []),
                })

            return {
                "status": "OK",
                "count": len(context),
                "context": context,
                "execution_allowed": False,
            }

        except Exception as exc:
            return {
                "status": "ERROR",
                "reason": type(exc).__name__,
                "context": [],
                "execution_allowed": False,
            }

    def remember_exchange(self, prompt, response, approved=False):
        if approved is not True:
            return {
                "status": "APPROVAL_REQUIRED",
                "saved": False,
                "execution_allowed": False,
            }

        if not isinstance(prompt, str) or not prompt.strip():
            return {"status": "REJECTED", "reason": "INVALID_PROMPT"}

        if not isinstance(response, str) or not response.strip():
            return {"status": "REJECTED", "reason": "INVALID_RESPONSE"}

        if len(prompt) > 15000 or len(response) > 50000:
            return {"status": "REJECTED", "reason": "CONTENT_TOO_LARGE"}

        content = (
            "AI PROMPT:\n" + prompt.strip() +
            "\n\nAI RESPONSE:\n" + response.strip()
        )

        try:
            result = self.memory.remember(
                content,
                category="ai_exchange",
                tags=["ai_exchange", "user_approved"],
                source="nexus_v6_5",
            )

            return {
                **result,
                "saved": result.get("status") == "SAVED",
                "execution_allowed": False,
            }

        except Exception as exc:
            return {
                "status": "ERROR",
                "reason": type(exc).__name__,
                "saved": False,
                "execution_allowed": False,
            }


class NexusV65ResearchRegistry:
    VERSION = "6.5.0"

    def __init__(self):
        self.providers = {}

    def register(self, name, provider):
        if not isinstance(name, str) or not name.strip():
            return {"status": "REJECTED", "reason": "INVALID_PROVIDER_NAME"}

        if not callable(getattr(provider, "search", None)):
            return {"status": "REJECTED", "reason": "SEARCH_METHOD_REQUIRED"}

        if not callable(getattr(provider, "health", None)):
            return {"status": "REJECTED", "reason": "HEALTH_METHOD_REQUIRED"}

        self.providers[name.strip()] = provider
        return {"status": "REGISTERED", "provider": name.strip()}

    def health(self):
        return {
            "status": "CONNECTED" if self.providers else "NOT_CONNECTED",
            "provider_count": len(self.providers),
            "provider_names": sorted(self.providers.keys()),
            "live_research": False,
            "execution_allowed": False,
        }

    def prepare(self, query):
        if not isinstance(query, str) or not query.strip():
            return {"status": "INVALID_QUERY"}

        if len(query) > 2000:
            return {"status": "QUERY_TOO_LARGE"}

        return {
            "status": "REQUEST_PREPARED",
            "query": query.strip(),
            "research_performed": False,
            "provider_connected": bool(self.providers),
            "execution_allowed": False,
        }

    def search(self, provider_name, query, allow_live=False):
        prepared = self.prepare(query)

        if prepared.get("status") != "REQUEST_PREPARED":
            return prepared

        if allow_live is not True:
            return {
                "status": "LIVE_RESEARCH_DISABLED",
                "research_performed": False,
                "execution_allowed": False,
            }

        provider = self.providers.get(provider_name)

        if provider is None:
            return {
                "status": "PROVIDER_NOT_REGISTERED",
                "research_performed": False,
                "execution_allowed": False,
            }

        try:
            result = provider.search(query.strip())

            if not isinstance(result, dict):
                return {"status": "INVALID_PROVIDER_RESPONSE"}

            items = result.get("results")

            if not isinstance(items, list):
                return {"status": "INVALID_PROVIDER_RESULTS"}

            if len(items) > 20:
                return {"status": "TOO_MANY_RESULTS"}

            safe_items = []

            for item in items:
                if not isinstance(item, dict):
                    continue

                title = item.get("title", "")
                url = item.get("url", "")
                snippet = item.get("snippet", "")

                if not all(isinstance(v, str) for v in (title, url, snippet)):
                    continue

                safe_items.append({
                    "title": title[:300],
                    "url": url[:2000],
                    "snippet": snippet[:2000],
                })

            return {
                "status": "RESULTS_RECEIVED",
                "provider": provider_name,
                "results": safe_items,
                "research_performed": True,
                "execution_allowed": False,
            }

        except Exception as exc:
            return {
                "status": "PROVIDER_ERROR",
                "reason": type(exc).__name__,
                "research_performed": False,
                "execution_allowed": False,
            }


class NexusXUnifiedPlatformV65:
    VERSION = "6.5.0"
    EXECUTION_ALLOWED = False
    FILE_APPLICATION_ALLOWED = False

    def __init__(
        self,
        project_root=None,
        connector=None,
        memory_adapter=None,
        research_registry=None,
    ):
        self.project_root = (
            Path(project_root).resolve()
            if project_root is not None else ROOT.resolve()
        )

        try:
            self.project_root.relative_to(ROOT.resolve())
        except ValueError:
            raise ValueError("Project root must remain inside NEXUS project")

        self.initialization_errors = []

        if memory_adapter is None:
            try:
                from nexus_v5_project_memory_v1 import NexusV5ProjectMemoryV1
                from nexus_x_v6_unified_platform import NexusV6MemoryAdapter

                memory_root = self.project_root / "22_AGENT_PLATFORM_V5"
                memory_store = NexusV5ProjectMemoryV1(memory_root)
                memory_adapter = NexusV6MemoryAdapter(memory_store)
            except Exception as exc:
                self.initialization_errors.append(
                    "memory:" + type(exc).__name__
                )

        self.memory = memory_adapter
        self.memory_bridge = (
            NexusV65MemoryBridge(memory_adapter)
            if memory_adapter is not None else None
        )

        if connector is None:
            try:
                from nexus_v5_ai_connector import NexusOllamaConnectorV5
                connector = NexusOllamaConnectorV5()
            except Exception as exc:
                self.initialization_errors.append(
                    "ai_connector:" + type(exc).__name__
                )

        self.ai = (
            NexusV65AIConnector(connector)
            if connector is not None else None
        )

        self.research = (
            research_registry
            if research_registry is not None
            else NexusV65ResearchRegistry()
        )

    def health(self):
        memory_status = (
            self.memory_bridge.health()
            if self.memory_bridge is not None
            else {"status": "NOT_CONNECTED"}
        )

        return {
            "system": "NEXUS X",
            "version": self.VERSION,
            "status": "INITIALIZED",
            "memory": memory_status,
            "ai": (
                self.ai.health()
                if self.ai is not None
                else {"status": "NOT_CONNECTED"}
            ),
            "research": self.research.health(),
            "execution_allowed": self.EXECUTION_ALLOWED,
            "file_application_allowed": self.FILE_APPLICATION_ALLOWED,
            "initialization_errors": list(self.initialization_errors),
        }

    def self_test(self):
        checks = {
            "execution_disabled": self.EXECUTION_ALLOWED is False,
            "file_application_disabled": self.FILE_APPLICATION_ALLOWED is False,
            "request_validator_available": callable(
                NexusV65RequestValidator.validate_ai_request
            ),
            "response_validator_available": callable(
                NexusV65RequestValidator.validate_ai_response
            ),
            "memory_bridge_available": self.memory_bridge is not None,
            "research_registry_available": self.research is not None,
            "ai_connector_interface_available": self.ai is not None,
        }

        passed = sum(value is True for value in checks.values())
        total = len(checks)

        return {
            "status": "PASS" if passed == total else "PARTIAL",
            "version": self.VERSION,
            "passed": passed,
            "total": total,
            "failed": total - passed,
            "checks": checks,
            "execution_allowed": False,
        }

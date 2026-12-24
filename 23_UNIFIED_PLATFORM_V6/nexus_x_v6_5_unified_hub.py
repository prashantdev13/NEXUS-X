from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
V6_DIR = Path(__file__).resolve().parent

for item in (ROOT / "22_AGENT_PLATFORM_V5", ROOT / "22_AGENT_PLATFORM_V4", ROOT / "14_MODEL_CENTER", V6_DIR):
    value = str(item)
    if value not in sys.path:
        sys.path.insert(0, value)

from nexus_x_v6_4_integration_hub import NexusXUnifiedPlatformV64
from nexus_x_v6_5_advanced_integration import (
    NexusXUnifiedPlatformV65,
    NexusV65ResearchRegistry,
)


class NexusXUnifiedPlatformV65Hub:
    """
    Composition layer joining V6.4 runtime/security and V6.5
    AI, memory and research interfaces.

    Live AI and research remain opt-in.
    File application and code execution remain disabled.
    """

    VERSION = "6.5.1"
    EXECUTION_ALLOWED = False
    FILE_APPLICATION_ALLOWED = False

    def __init__(
        self,
        project_root=None,
        secure_facade=None,
        memory_adapter=None,
        research_agent=None,
        connector=None,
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

        self.runtime = NexusXUnifiedPlatformV64(
            secure_facade=secure_facade,
            memory=memory_adapter,
            research_agent=research_agent,
            connector=connector,
        )

        self.advanced = NexusXUnifiedPlatformV65(
            project_root=self.project_root,
            connector=self.runtime.connector,
            memory_adapter=self.runtime.memory,
            research_registry=(
                research_registry
                if research_registry is not None
                else NexusV65ResearchRegistry()
            ),
        )

        self.initialization_errors.extend(
            getattr(self.runtime, "initialization_errors", [])
        )
        self.initialization_errors.extend(
            getattr(self.advanced, "initialization_errors", [])
        )

    def health(self, check_ai=False):
        runtime_health = self.runtime.health(check_ai=check_ai)
        advanced_health = self.advanced.health()

        return {
            "system": "NEXUS X",
            "version": self.VERSION,
            "status": "READY"
            if (
                runtime_health.get("status") == "READY"
                and not self.initialization_errors
            )
            else "PARTIAL",
            "runtime_v64": runtime_health,
            "advanced_v65": advanced_health,
            "memory": advanced_health.get("memory", {}),
            "ai": advanced_health.get("ai", {}),
            "research": {
                "runtime": runtime_health.get("research", {}),
                "registry": advanced_health.get("research", {}),
            },
            "initialization_errors": list(self.initialization_errors),
            "runtime_policy": {
                "ai_check_requested": bool(check_ai),
                "live_ai_calls_default": False,
                "live_research_default": False,
                "automatic_memory_storage": False,
                "dual_approval_required": True,
                "file_application_allowed": False,
                "code_execution_allowed": False,
            },
        }

    def self_test(self):
        runtime_test = self.runtime.self_test()
        advanced_test = self.advanced.self_test()

        checks = {
            "runtime_v64_pass": runtime_test.get("status") == "PASS",
            "advanced_v65_pass": advanced_test.get("status") == "PASS",
            "execution_disabled": self.EXECUTION_ALLOWED is False,
            "file_application_disabled": self.FILE_APPLICATION_ALLOWED is False,
            "project_root_inside_nexus": (
                self.project_root == ROOT.resolve()
                or ROOT.resolve() in self.project_root.parents
            ),
            "live_ai_not_checked_by_default": (
                self.advanced.ai.health().get("status") == "NOT_CHECKED"
            ),
            "research_registry_present": self.advanced.research is not None,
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

    def prepare_research(self, query):
        return self.runtime.prepare_research(query)

    def build_context(self, query="", category=None, tags=None, limit=5):
        if self.advanced.memory_bridge is None:
            return {"status": "MEMORY_NOT_CONNECTED", "context": []}

        return self.advanced.memory_bridge.build_context(
            query=query,
            category=category,
            tags=tags,
            limit=limit,
        )

    def remember_exchange(self, prompt, response, approved=False):
        if self.advanced.memory_bridge is None:
            return {"status": "MEMORY_NOT_CONNECTED"}

        return self.advanced.memory_bridge.remember_exchange(
            prompt=prompt,
            response=response,
            approved=approved,
        )

    def generate_text(self, model, prompt, allow_live=False):
        if self.advanced.ai is None:
            return {"status": "AI_NOT_CONNECTED"}

        return self.advanced.ai.generate_text(
            model=model,
            prompt=prompt,
            allow_live=allow_live,
        )

    def research_search(self, provider_name, query, allow_live=False):
        return self.advanced.research.search(
            provider_name=provider_name,
            query=query,
            allow_live=allow_live,
        )

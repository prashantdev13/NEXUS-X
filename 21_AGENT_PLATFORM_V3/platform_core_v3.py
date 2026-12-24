import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

for folder in [
    "01_CENTRAL_BRAIN",
    "07_AUTONOMY",
    "09_DEVELOPMENT_LAB",
    "10_SECURITY_CENTER",
    "14_MODEL_CENTER"
]:
    path = str(ROOT / folder)
    if path not in sys.path:
        sys.path.insert(0, path)

from agent_orchestrator_v2 import NexusAgentOrchestratorV2
from agent_registry_v3 import AgentRegistryV3
from security_gate_v3 import SecurityGateV3
from research_agent_v3 import ResearchAgentV3
from testing_engine_v3 import TestingEngineV3


class NexusPlatformV3:
    VERSION = "3.0.0"
    EXECUTION_ALLOWED = False

    def __init__(self):
        self.agent = NexusAgentOrchestratorV2()
        self.registry = AgentRegistryV3()
        self.security = SecurityGateV3()
        self.research = ResearchAgentV3()
        self.testing = TestingEngineV3()

    def health(self):
        return {
            "status": "ONLINE",
            "version": self.VERSION,
            "orchestrator": self.agent.health(),
            "registry": self.registry.health(),
            "research": self.research.health(),
            "memory": self.agent.memory_status(),
            "execution_allowed": False
        }

    def submit_task(self, title, description, task_type="PLAN", priority="NORMAL"):
        if not isinstance(title, str) or not isinstance(description, str):
            return {"status": "INVALID_INPUT", "execution_allowed": False}

        if len(title) > 200 or len(description) > 5000:
            return {"status": "INPUT_TOO_LARGE", "execution_allowed": False}

        result = self.agent.submit_task(
            title, description, task_type, priority
        )

        return {**result, "execution_allowed": False}

    def list_tasks(self):
        return self.agent.list_tasks()

    def remember(self, content, category="development", tags=None):
        return self.agent.remember_context(
            content, category=category, tags=tags, source="platform_v3"
        )

    def recall(self, query="", category=None, limit=10):
        return self.agent.recall_context(
            query=query, category=category, limit=limit
        )

    def prepare_research(self, query):
        return self.research.prepare_research_request(query)

    def review_code(self, filename, code):
        if not isinstance(filename, str) or not isinstance(code, str):
            return {"status": "INVALID_INPUT", "execution_allowed": False}

        result = self.agent.prepare_code_review(filename, code)

        if result.get("status") != "REVIEW_COMPLETE":
            return {**result, "execution_allowed": False}

        security = self.security.inspect(code)

        return {
            **result,
            "security": security,
            "execution_allowed": False
        }

    def request_approval(self, draft):
        result = self.agent.request_human_approval(draft)
        return {**result, "execution_allowed": False}

    def resolve_approval(self, filename, code, approved):
        if not isinstance(approved, bool):
            return {"status": "INVALID_DECISION", "execution_allowed": False}

        result = self.agent.resolve_human_approval(
            filename, code, approved
        )

        return {
            **result,
            "message": "Approval recorded. No code was applied or executed.",
            "execution_allowed": False
        }

    def run_self_test(self):
        report = self.agent.run_self_test()
        registry = self.registry.health()
        security = self.security.inspect("print('safe')")

        checks = {
            "orchestrator": report.get("status") == "PASS",
            "registry": registry.get("status") == "ONLINE",
            "security_gate": security.get("status") == "REVIEW_CLEAR",
            "execution_disabled": self.EXECUTION_ALLOWED is False
        }

        passed = sum(1 for value in checks.values() if value)

        return {
            "status": "PASS" if passed == len(checks) else "FAIL",
            "checks": checks,
            "passed": passed,
            "failed": len(checks) - passed,
            "orchestrator_report": report,
            "execution_allowed": False
        }

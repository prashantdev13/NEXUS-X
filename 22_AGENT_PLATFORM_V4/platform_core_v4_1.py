from persistent_memory_v4_1 import PersistentMemoryV41
from ollama_connector_v4 import OllamaConnectorV4
from research_agent_v4 import ResearchAgentV4
from security_gate_v4 import SecurityGateV4
from collaboration_engine_v4 import AgentCollaborationV4


class NexusPlatformV41:
    VERSION = "4.1.0"
    EXECUTION_ALLOWED = False

    def __init__(self):
        self.memory = PersistentMemoryV41()
        self.ai = OllamaConnectorV4()
        self.research = ResearchAgentV4()
        self.security = SecurityGateV4()
        self.collaboration = AgentCollaborationV4()

    def health(self):
        memory_health = self.memory.health()

        return {
            "status": "ONLINE",
            "version": self.VERSION,
            "memory": memory_health,
            "ai": {
                "connector": "AVAILABLE",
                "service": "CHECK_REQUIRED"
            },
            "research": self.research.health(),
            "security": {
                "status": "AVAILABLE",
                "execution_allowed": False
            },
            "collaboration": {
                "status": "AVAILABLE",
                "execution_allowed": False
            },
            "execution_allowed": False
        }

    def self_test(self):
        checks = {
            "memory_initialized": self.memory.health()["status"] == "ONLINE",
            "memory_version_4_1": self.memory.VERSION == "4.1.0",
            "ai_connector_initialized": self.ai.VERSION == "4.0.0",
            "research_interface_initialized": (
                self.research.health()["status"] == "NOT_CONNECTED"
            ),
            "security_gate_initialized": self.security.VERSION == "4.0.0",
            "collaboration_initialized": (
                self.collaboration.VERSION == "4.0.0"
            ),
            "execution_disabled": self.EXECUTION_ALLOWED is False
        }

        passed = sum(checks.values())

        return {
            "status": "PASS" if passed == len(checks) else "FAIL",
            "passed": passed,
            "failed": len(checks) - passed,
            "checks": checks,
            "execution_allowed": False
        }

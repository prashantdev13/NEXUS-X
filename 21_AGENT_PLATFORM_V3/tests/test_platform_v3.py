import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from agent_registry_v3 import AgentRegistryV3
from security_gate_v3 import SecurityGateV3
from research_agent_v3 import ResearchAgentV3
from testing_engine_v3 import TestingEngineV3
from platform_core_v3 import NexusPlatformV3


class TestNexusPlatformV3(unittest.TestCase):

    def test_registry(self):
        self.assertEqual(AgentRegistryV3().health()["status"], "ONLINE")

    def test_security(self):
        gate = SecurityGateV3()
        self.assertEqual(gate.inspect("print('safe')")["status"], "REVIEW_CLEAR")
        self.assertEqual(gate.inspect("os.system('x')")["status"], "REVIEW_REQUIRED")

    def test_project_boundary(self):
        gate = SecurityGateV3()
        inside = gate.check_project_path(BASE, "dashboard/index.html")
        outside = gate.check_project_path(BASE, "../outside.txt")
        self.assertEqual(inside["status"], "PROJECT_PATH_ALLOWED")
        self.assertEqual(outside["status"], "BLOCKED")

    def test_research_is_honest(self):
        result = ResearchAgentV3().prepare_research_request("NEXUS")
        self.assertFalse(result["research_performed"])

    def test_testing_engine(self):
        result = TestingEngineV3().validate_result({
            "status": "OK",
            "execution_allowed": False
        })
        self.assertEqual(result["status"], "PASS")

    def test_platform_self_test(self):
        result = NexusPlatformV3().run_self_test()
        self.assertEqual(result["status"], "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)

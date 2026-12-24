import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from persistent_memory_v4 import PersistentMemoryV4
from research_agent_v4 import ResearchAgentV4
from security_gate_v4 import SecurityGateV4
from collaboration_engine_v4 import AgentCollaborationV4
from platform_core_v4 import NexusPlatformV4


class TestNexusPlatformV4(unittest.TestCase):

    def test_persistent_memory(self):
        with tempfile.TemporaryDirectory(dir=BASE) as folder:
            memory = PersistentMemoryV4.__new__(PersistentMemoryV4)
            memory.root = Path(folder)
            memory.data_dir = memory.root
            memory.store = memory.root / "test_memory.json"
            import threading
            memory.lock = threading.RLock()
            memory.items = []

            result = memory.remember("V4 memory test")
            self.assertEqual(result["status"], "STORED")

            reloaded = PersistentMemoryV4.__new__(PersistentMemoryV4)
            reloaded.root = Path(folder)
            reloaded.data_dir = reloaded.root
            reloaded.store = reloaded.root / "test_memory.json"
            reloaded.lock = threading.RLock()
            reloaded._load()

            self.assertEqual(len(reloaded.items), 1)

    def test_research_truthfulness(self):
        result = ResearchAgentV4().prepare("NEXUS")
        self.assertEqual(result["status"], "REQUEST_PREPARED")
        self.assertFalse(result["research_performed"])

    def test_security_scan(self):
        gate = SecurityGateV4()
        self.assertEqual(gate.inspect("print('safe')")["status"], "REVIEW_CLEAR")
        self.assertEqual(
            gate.inspect("os.system('danger')")["status"],
            "REVIEW_REQUIRED"
        )

    def test_path_boundary(self):
        gate = SecurityGateV4()
        inside = gate.check_path(BASE, "dashboard/index.html")
        outside = gate.check_path(BASE, "../outside.txt")
        self.assertEqual(inside["status"], "PROJECT_PATH_ALLOWED")
        self.assertEqual(outside["status"], "BLOCKED")

    def test_collaboration(self):
        result = AgentCollaborationV4().create_workflow(
            "Test", "Test workflow"
        )
        self.assertEqual(result["status"], "WORKFLOW_CREATED")
        self.assertFalse(result["execution_allowed"])

    def test_platform_self_test(self):
        result = NexusPlatformV4().self_test()
        self.assertEqual(result["status"], "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)

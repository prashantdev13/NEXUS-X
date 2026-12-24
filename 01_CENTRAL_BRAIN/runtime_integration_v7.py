from runtime_integration_v6 import NexusRuntimeIntegrationV6
from intelligent_memory_integration_v1 import IntelligentMemoryIntegrationV1


class NexusRuntimeIntegrationV7(NexusRuntimeIntegrationV6):

    VERSION = "7.0.0"

    def initialize(self):

        result = super().initialize()

        if result.get("status") not in ("INITIALIZED", "ALREADY_INITIALIZED"):
            return result

        if "memory_manager" not in self.components:
            self.components["memory_manager"] = IntelligentMemoryIntegrationV1()

        return {
            **result,
            "version": self.VERSION,
            "components": list(self.components.keys()),
            "memory_manager_version": IntelligentMemoryIntegrationV1.VERSION,
            "execution_allowed": False
        }

    def run_self_test(self):

        base_report = super().run_self_test()

        memory_manager = self.components.get("memory_manager")

        if memory_manager is None:
            memory_report = {
                "status": "FAIL",
                "reason": "MEMORY_MANAGER_NOT_CONNECTED"
            }
        else:
            memory_report = memory_manager.run_self_test()

        base_ok = base_report.get("status") == "PASS"
        memory_ok = memory_report.get("status") == "PASS"

        return {
            "status": "PASS" if base_ok and memory_ok else "FAIL",
            "version": self.VERSION,
            "base_runtime": base_report,
            "memory_integration": memory_report,
            "execution_allowed": False
        }

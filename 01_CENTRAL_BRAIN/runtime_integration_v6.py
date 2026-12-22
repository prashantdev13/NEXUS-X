import sys

from runtime_integration_v5 import NexusRuntimeIntegrationV5


class NexusRuntimeIntegrationV6(NexusRuntimeIntegrationV5):

    VERSION = "6.0.0"

    def initialize(self):

        if self.initialized:
            return {
                "status": "ALREADY_INITIALIZED",
                "components": list(self.components.keys()),
                "execution_allowed": False
            }

        central = str(self.project_root / "01_CENTRAL_BRAIN")
        security = str(self.project_root / "10_SECURITY_CENTER")

        for folder in (central, security):
            if folder not in sys.path:
                sys.path.insert(0, folder)

        from background_task_manager_v1 import BackgroundTaskManager
        from ai_response_validator_v1 import AIResponseValidator
        from safe_project_writer_v1 import SafeProjectWriter
        from security_runtime_adapter_v5 import SecurityRuntimeAdapterV5

        security_adapter = SecurityRuntimeAdapterV5()

        self.components = {
            "task_manager": BackgroundTaskManager(),
            "response_validator": AIResponseValidator(),
            "security_adapter": security_adapter,
            "approval_bridge": security_adapter.approval_bridge,
            "project_writer": SafeProjectWriter()
        }

        self.initialized = True

        return {
            "status": "INITIALIZED",
            "version": self.VERSION,
            "components": list(self.components.keys()),
            "security_adapter_version": security_adapter.VERSION,
            "shared_approval_bridge": True,
            "execution_allowed": False
        }

from datetime import datetime, timezone


class MasterIntegrationController:

    VERSION = "1.0.0"

    MODULES = {
        "central_brain": {
            "folder": "01_CENTRAL_BRAIN",
            "module": "brain_controller_v2",
            "class": "NexusBrain"
        },
        "unified_intelligence": {
            "folder": "01_CENTRAL_BRAIN",
            "module": "unified_intelligence_v2",
            "class": None
        },
        "autonomy_controller": {
            "folder": "07_AUTONOMY",
            "module": "autonomy_controller_v2",
            "class": "AutonomyController"
        },
        "development_workflow": {
            "folder": "09_DEVELOPMENT_LAB",
            "module": "development_workflow_coordinator_v1",
            "class": "DevelopmentWorkflowCoordinator"
        }
    }

    def __init__(self):
        self.system_name = "NEXUS X"
        self.execution_allowed = False
        self.approval_required = True
        self.project_only = True

    def get_module_registry(self):
        registry = {}

        for module_name, details in self.MODULES.items():
            registry[module_name] = {
                "folder": details["folder"],
                "module": details["module"],
                "class": details["class"],
                "integration_status": "REGISTERED",
                "execution_allowed": False
            }

        return registry

    def get_system_status(self):
        return {
            "system": self.system_name,
            "version": self.VERSION,
            "status": "INITIALIZED",
            "modules": self.get_module_registry(),
            "approval_required": self.approval_required,
            "execution_allowed": self.execution_allowed,
            "project_only": self.project_only,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    def request_integration(self, module_name):
        if module_name not in self.MODULES:
            return {
                "status": "REJECTED",
                "reason": "UNKNOWN_MODULE",
                "execution_allowed": False
            }

        return {
            "status": "INTEGRATION_REQUESTED",
            "module": module_name,
            "approval_required": True,
            "execution_allowed": False,
            "message": "Human approval required before integration."
        }

import ast
import hashlib
from pathlib import Path
from datetime import datetime, timezone


class MasterIntegrationControllerV2:

    VERSION = "2.0.0"

    MODULES = {
        "background_task_manager": {
            "folder": "01_CENTRAL_BRAIN",
            "file": "background_task_manager_v1.py",
            "class": "BackgroundTaskManager"
        },
        "ai_response_validator": {
            "folder": "01_CENTRAL_BRAIN",
            "file": "ai_response_validator_v1.py",
            "class": "AIResponseValidator"
        },
        "approval_execution_bridge": {
            "folder": "10_SECURITY_CENTER",
            "file": "approval_execution_bridge_v1.py",
            "class": "ApprovalExecutionBridge"
        },
        "safe_project_writer": {
            "folder": "10_SECURITY_CENTER",
            "file": "safe_project_writer_v1.py",
            "class": "SafeProjectWriter"
        }
    }

    def __init__(self):
        self.project_root = Path(__file__).resolve().parents[1]
        self.execution_allowed = False
        self.approval_required = True

    def inspect_module(self, name, details):

        target = (
            self.project_root
            / details["folder"]
            / details["file"]
        )

        try:
            if not target.is_file():
                return {
                    "status": "MISSING",
                    "execution_allowed": False
                }

            resolved = target.resolve(strict=True)

            if not resolved.is_relative_to(self.project_root):
                return {
                    "status": "BLOCKED",
                    "reason": "OUTSIDE_PROJECT_SCOPE"
                }

            source = resolved.read_text(encoding="utf-8-sig")
            tree = ast.parse(source, filename=str(resolved))

            class_names = {
                node.name
                for node in ast.walk(tree)
                if isinstance(node, ast.ClassDef)
            }

            if details["class"] not in class_names:
                return {
                    "status": "INVALID_INTERFACE",
                    "execution_allowed": False
                }

            return {
                "status": "READY_FOR_REVIEW",
                "class": details["class"],
                "file_size": resolved.stat().st_size,
                "sha256": hashlib.sha256(
                    source.encode("utf-8")
                ).hexdigest(),
                "syntax_valid": True,
                "execution_allowed": False
            }

        except (OSError, SyntaxError, ValueError, RuntimeError):
            return {
                "status": "INSPECTION_FAILED",
                "execution_allowed": False
            }

    def get_module_registry(self):

        registry = {}

        for name, details in self.MODULES.items():
            registry[name] = self.inspect_module(name, details)

        return registry

    def get_system_status(self):

        registry = self.get_module_registry()

        ready = sum(
            1 for item in registry.values()
            if item["status"] == "READY_FOR_REVIEW"
        )

        return {
            "system": "NEXUS X",
            "version": self.VERSION,
            "status": "AUDIT_COMPLETED",
            "modules_total": len(registry),
            "modules_ready_for_review": ready,
            "modules": registry,
            "approval_required": self.approval_required,
            "execution_allowed": False,
            "modules_imported": False,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

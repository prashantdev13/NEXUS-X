from pathlib import Path
from typing import Any
import sys


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class NexusV6SecurityCoordinator:
    """Connects V6 file-change approval requests to Security Center V5.

    This coordinator records security approvals only.
    It never writes files or executes code.
    """

    EXECUTION_ALLOWED = False

    def __init__(self, project_root=None, security_adapter=None):
        self.project_root = Path(
            project_root or PROJECT_ROOT
        ).resolve()

        self.security_adapter = security_adapter

        if self.security_adapter is None:
            security_folder = self.project_root / "10_SECURITY_CENTER"
            if not security_folder.is_dir():
                raise RuntimeError("Security Center folder not found")

            security_path = str(security_folder)
            if security_path not in sys.path:
                sys.path.insert(0, security_path)

            from security_runtime_adapter_v5 import SecurityRuntimeAdapterV5
            self.security_adapter = SecurityRuntimeAdapterV5()

    def _validate_target(self, target_path):
        if not isinstance(target_path, str) or not target_path.strip():
            raise ValueError("Target path must be a non-empty string")

        candidate = Path(target_path)

        if candidate.is_absolute():
            raise ValueError("Absolute paths are not accepted")

        if ".." in candidate.parts:
            raise ValueError("Parent-directory traversal is not accepted")

        resolved = (self.project_root / candidate).resolve()

        try:
            resolved.relative_to(self.project_root)
        except ValueError:
            raise ValueError("Target path is outside the NEXUS project")

        return resolved

    def request_file_change(self, task_id, target_path):
        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("A valid task ID is required")

        resolved_target = self._validate_target(target_path)

        result = self.security_adapter.request_sensitive_action(
            task_id=task_id,
            action="modify_project_file",
            resource=str(resolved_target),
        )

        return {
            "status": "SECURITY_REQUEST_SUBMITTED",
            "task_id": task_id,
            "target": str(resolved_target),
            "security_result": result,
            "execution_allowed": False,
            "file_modified": False,
        }

    def resolve_file_change(self, approval_id, approved):
        if not isinstance(approval_id, str) or not approval_id.strip():
            raise ValueError("A valid approval ID is required")

        if not isinstance(approved, bool):
            raise ValueError("Approval decision must be True or False")

        result = self.security_adapter.resolve_approval(
            approval_id=approval_id,
            approved=approved,
        )

        return {
            "status": "SECURITY_DECISION_SUBMITTED",
            "approval_id": approval_id,
            "approved": approved,
            "security_result": result,
            "execution_allowed": False,
            "file_modified": False,
        }

    def health(self):
        return {
            "component": "NexusV6SecurityCoordinator",
            "status": "READY",
            "execution_allowed": False,
            "file_writes_enabled": False,
        }

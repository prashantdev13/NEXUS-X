import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V6_DIR = Path(__file__).resolve().parent

for folder in (ROOT, V6_DIR):
    folder_text = str(folder)
    if folder_text not in sys.path:
        sys.path.insert(0, folder_text)


class NexusXUnifiedPlatformV61:

    VERSION = "6.1.0"
    EXECUTION_ALLOWED = False

    def __init__(
        self,
        platform=None,
        security_coordinator=None,
        allow_file_creation=False,
    ):
        if not isinstance(allow_file_creation, bool):
            raise ValueError("allow_file_creation must be boolean")

        self.allow_file_creation = allow_file_creation
        self.initialization_errors = []

        if platform is None:
            from nexus_x_v6_unified_platform import (
                NexusXUnifiedPlatformV6
            )
            platform = NexusXUnifiedPlatformV6()

        self.platform = platform
        self.engine = getattr(platform, "engine", None)
        self.security_coordinator = security_coordinator
        self.bridge = None

        if self.engine is None:
            self.initialization_errors.append("ENGINE_NOT_CONNECTED")
            return

        try:
            if self.security_coordinator is None:
                from nexus_v6_security_coordinator import (
                    NexusV6SecurityCoordinator
                )
                self.security_coordinator = NexusV6SecurityCoordinator(
                    project_root=platform.project_root
                )

            from nexus_v6_dual_approval_bridge_v2 import (
                NexusV6DualApprovalBridgeV2
            )

            self.bridge = NexusV6DualApprovalBridgeV2(
                self.engine,
                self.security_coordinator,
            )

        except Exception as exc:
            self.initialization_errors.append(
                "SECURITY_BRIDGE:" + type(exc).__name__
            )

    def health(self):
        return {
            "system": "NEXUS X",
            "version": self.VERSION,
            "status": (
                "READY"
                if self.engine is not None and self.bridge is not None
                else "PARTIAL"
            ),
            "engine_connected": self.engine is not None,
            "security_bridge_connected": self.bridge is not None,
            "security_coordinator_connected": (
                self.security_coordinator is not None
            ),
            "dual_approval_required": True,
            "file_creation_enabled": self.allow_file_creation,
            "execution_allowed": False,
            "initialization_errors": list(self.initialization_errors),
        }

    def create_code_draft(self, task, model, relative_path):
        if self.bridge is None:
            return {
                "status": "SECURITY_GATE_NOT_CONNECTED",
                "execution_allowed": False,
            }

        result = self.platform.create_code_draft(
            task=task,
            model=model,
            relative_path=relative_path,
        )

        development = result.get("development", {})
        approval = development.get("approval", {})
        engine_approval_id = approval.get("approval_id")

        if (
            result.get("status") != "AWAITING_HUMAN_APPROVAL"
            or not isinstance(engine_approval_id, str)
        ):
            return {
                "status": result.get("status", "DRAFT_FAILED"),
                "platform_result": result,
                "execution_allowed": False,
            }

        dual_request = self.bridge.request_dual_approval(
            engine_approval_id
        )

        if dual_request.get("status") != "DUAL_APPROVAL_PENDING":
            return {
                "status": "SECURITY_GATE_REJECTED",
                "platform_result": result,
                "dual_approval": dual_request,
                "execution_allowed": False,
                "file_modified": False,
            }

        return {
            "status": "AWAITING_DUAL_HUMAN_APPROVAL",
            "engine_approval_id": engine_approval_id,
            "dual_approval": dual_request,
            "execution_allowed": False,
            "file_modified": False,
        }

    def approve_draft(self, engine_approval_id, approved):
        if self.bridge is None:
            return {
                "status": "SECURITY_GATE_NOT_CONNECTED",
                "execution_allowed": False,
            }

        return self.bridge.approve_dual(
            engine_approval_id,
            approved,
        )

    def apply_approved_draft(self, engine_approval_id):
        if self.bridge is None:
            return {
                "status": "SECURITY_GATE_NOT_CONNECTED",
                "file_modified": False,
                "execution_allowed": False,
            }

        if not self.allow_file_creation:
            return {
                "status": "FILE_CREATION_DISABLED",
                "reason": "Explicit file-creation configuration is required.",
                "file_modified": False,
                "execution_allowed": False,
            }

        mapping = self.bridge.approval_map.get(engine_approval_id)

        if not mapping or mapping.get("status") != "APPROVED":
            return {
                "status": "DUAL_APPROVAL_REQUIRED",
                "file_modified": False,
                "execution_allowed": False,
            }

        try:
            result = self.engine.apply_approved_draft(
                engine_approval_id
            )

            return {
                **result,
                "execution_allowed": False,
            }

        except (ValueError, TypeError, OSError, PermissionError) as exc:
            return {
                "status": "REJECTED",
                "reason": str(exc),
                "file_modified": False,
                "execution_allowed": False,
            }

    def self_test(self):
        checks = {
            "execution_disabled": self.EXECUTION_ALLOWED is False,
            "engine_connected": self.engine is not None,
            "security_bridge_connected": self.bridge is not None,
            "dual_approval_required": True,
            "file_creation_disabled_by_default": (
                self.allow_file_creation is False
            ),
        }

        return {
            "status": "PASS" if all(checks.values()) else "PARTIAL",
            "version": self.VERSION,
            "passed": sum(checks.values()),
            "total": len(checks),
            "checks": checks,
            "execution_allowed": False,
        }


if __name__ == "__main__":
    import json

    platform = NexusXUnifiedPlatformV61()
    print(json.dumps(platform.health(), indent=2))
    print(json.dumps(platform.self_test(), indent=2))

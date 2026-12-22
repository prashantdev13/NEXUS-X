import sys
from pathlib import Path

from runtime_integration_v4 import NexusRuntimeIntegrationV4


class NexusRuntimeIntegrationV5(NexusRuntimeIntegrationV4):

    VERSION = "5.0.0"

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
        from security_runtime_adapter_v3 import SecurityRuntimeAdapterV3

        security_adapter = SecurityRuntimeAdapterV3()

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

    def run_self_test(self):

        report = super().run_self_test()

        if report.get("status") not in ("PASS", "PARTIAL"):
            return report

        results = report["results"]
        security = self.components["security_adapter"]

        first = security.request_sensitive_action(
            "RUNTIME-V5-DUPLICATE-001",
            "save_memory",
            "01_CENTRAL_BRAIN"
        )

        results["duplicate_test_first_request"] = (
            first.get("status") == "APPROVAL_PENDING"
        )

        approval_id = first.get("approval_id")

        if approval_id:
            rejected = security.resolve_approval(
                approval_id,
                False
            )
        else:
            rejected = {}

        results["duplicate_test_first_rejected"] = (
            rejected.get("status") == "REJECTED"
        )

        duplicate = security.request_sensitive_action(
            "RUNTIME-V5-DUPLICATE-001",
            "save_memory",
            "01_CENTRAL_BRAIN"
        )

        results["duplicate_request_blocked"] = (
            duplicate.get("reason") == "DUPLICATE_APPROVAL_REQUEST"
        )

        original = security.approval_bridge.pending_approvals.get(
            approval_id
        ) if approval_id else None

        results["original_approval_not_reopened"] = (
            original is not None
            and original.get("status") == "REJECTED"
        )

        unique = security.request_sensitive_action(
            "RUNTIME-V5-UNIQUE-001",
            "save_memory",
            "01_CENTRAL_BRAIN"
        )

        results["unique_request_allowed"] = (
            unique.get("status") == "APPROVAL_PENDING"
        )

        if unique.get("approval_id"):
            security.resolve_approval(
                unique["approval_id"],
                False
            )

        results["execution_still_disabled"] = (
            self.execution_allowed is False
            and security.execution_allowed is False
        )

        passed = sum(results.values())
        total = len(results)

        report.update({
            "status": "PASS" if passed == total else "PARTIAL",
            "version": self.VERSION,
            "tests_passed": passed,
            "tests_total": total,
            "execution_allowed": False
        })

        return report

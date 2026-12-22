import sys
from pathlib import Path
from datetime import datetime, timezone


class NexusRuntimeIntegrationV4:

    VERSION = "4.0.0"

    def __init__(self):
        self.project_root = Path(__file__).resolve().parents[1]
        self.components = {}
        self.initialized = False
        self.execution_allowed = False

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
        from security_runtime_adapter_v2 import SecurityRuntimeAdapterV2

        security_adapter = SecurityRuntimeAdapterV2()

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
            "shared_approval_bridge": True,
            "execution_allowed": False
        }

    def run_self_test(self):

        if not self.initialized:
            return {
                "status": "REJECTED",
                "reason": "RUNTIME_NOT_INITIALIZED",
                "execution_allowed": False
            }

        results = {}

        try:
            manager = self.components["task_manager"]

            submitted = manager.submit_task(
                "runtime_v4_self_test",
                {"mode": "safe_test"}
            )

            results["task_submit"] = (
                submitted.get("status") == "QUEUED"
            )

            task_id = submitted.get("task_id")
            claimed = manager.claim_next_task()

            results["task_claim"] = (
                claimed.get("task_id") == task_id
                and claimed.get("status") == "RUNNING"
            )

            completed = manager.complete_task(
                task_id,
                {"test": "passed"}
            )

            results["task_complete"] = (
                completed.get("status") == "COMPLETED"
            )

            validator = self.components["response_validator"]

            results["response_valid"] = (
                validator.validate_response(
                    "NEXUS V4 runtime test"
                ).get("valid") is True
            )

            results["empty_response_rejected"] = (
                validator.validate_response(
                    ""
                ).get("valid") is False
            )

            security = self.components["security_adapter"]

            results["safe_action_policy"] = (
                security.inspect_action(
                    "show_status"
                ).get("status") == "POLICY_ALLOWED"
            )

            results["unknown_action_blocked"] = (
                security.inspect_action(
                    "unknown_action"
                ).get("status") == "BLOCKED"
            )

            results["outside_path_blocked"] = (
                security.inspect_action(
                    "modify_project_file",
                    "../outside.txt"
                ).get("status") == "BLOCKED"
            )

            results["command_execution_disabled"] = (
                security.check_command(
                    "python test.py"
                ).get("allowed") is False
            )

            approval = security.request_sensitive_action(
                "RUNTIME-V4-SELFTEST-001",
                "save_memory",
                "01_CENTRAL_BRAIN"
            )

            results["security_approval_created"] = (
                approval.get("status") == "APPROVAL_PENDING"
            )

            approval_id = approval.get("approval_id")

            results["resource_context_preserved"] = (
                bool(approval_id)
                and security._approval_resources.get(
                    approval_id
                ) == "01_CENTRAL_BRAIN"
            )

            if approval_id:
                rejected = security.resolve_approval(
                    approval_id,
                    False
                )
            else:
                rejected = {}

            results["security_approval_rejected"] = (
                rejected.get("status") == "REJECTED"
            )

            results["resource_context_cleared"] = (
                not approval_id
                or approval_id not in security._approval_resources
            )

            results["shared_approval_bridge"] = (
                self.components["approval_bridge"]
                is security.approval_bridge
            )

            results["execution_remains_disabled"] = (
                security.execution_allowed is False
                and self.execution_allowed is False
            )

            writer = self.components["project_writer"]

            results["project_scope"] = (
                writer.project_root.resolve()
                == self.project_root.resolve()
            )

        except Exception as error:
            return {
                "status": "TEST_ERROR",
                "error": type(error).__name__,
                "tests": results,
                "execution_allowed": False
            }

        passed = sum(results.values())
        total = len(results)

        return {
            "status": "PASS" if passed == total else "PARTIAL",
            "version": self.VERSION,
            "tests_passed": passed,
            "tests_total": total,
            "results": results,
            "execution_allowed": False,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

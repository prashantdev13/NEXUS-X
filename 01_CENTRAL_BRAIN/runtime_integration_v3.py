import sys
from pathlib import Path
from datetime import datetime, timezone


class NexusRuntimeIntegrationV3:

    VERSION = "3.0.0"

    def __init__(self):
        self.project_root = Path(__file__).resolve().parents[1]
        self.components = {}
        self.initialized = False
        self.execution_allowed = False

    def initialize(self):

        central = str(self.project_root / "01_CENTRAL_BRAIN")
        security = str(self.project_root / "10_SECURITY_CENTER")

        for folder in (central, security):
            if folder not in sys.path:
                sys.path.insert(0, folder)

        from background_task_manager_v1 import BackgroundTaskManager
        from ai_response_validator_v1 import AIResponseValidator
        from approval_execution_bridge_v1 import ApprovalExecutionBridge
        from safe_project_writer_v1 import SafeProjectWriter

        self.components = {
            "task_manager": BackgroundTaskManager(),
            "response_validator": AIResponseValidator(),
            "approval_bridge": ApprovalExecutionBridge(),
            "project_writer": SafeProjectWriter()
        }

        self.initialized = True

        return {
            "status": "INITIALIZED",
            "components": list(self.components.keys()),
            "execution_allowed": False
        }

    def run_self_test(self):

        if not self.initialized:
            return {
                "status": "REJECTED",
                "reason": "RUNTIME_NOT_INITIALIZED"
            }

        results = {}

        try:
            manager = self.components["task_manager"]

            submitted = manager.submit_task(
                "runtime_self_test",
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
                    "NEXUS runtime test"
                ).get("valid") is True
            )

            results["empty_response_rejected"] = (
                validator.validate_response(
                    ""
                ).get("valid") is False
            )

            bridge = self.components["approval_bridge"]

            approval = bridge.request_approval(
                "RUNTIME-AUDIT",
                "runtime_check"
            )

            results["approval_request"] = (
                approval.get("status") == "APPROVAL_PENDING"
            )

            if approval.get("approval_id"):
                rejected = bridge.resolve_approval(
                    approval["approval_id"],
                    False
                )
                results["approval_rejection"] = (
                    rejected.get("status") == "REJECTED"
                )
            else:
                results["approval_rejection"] = False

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

        return {
            "status": "PASS" if passed == len(results) else "PARTIAL",
            "tests_passed": passed,
            "tests_total": len(results),
            "results": results,
            "execution_allowed": False,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

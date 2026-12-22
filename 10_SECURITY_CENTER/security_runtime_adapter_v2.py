from pathlib import Path


class SecurityRuntimeAdapterV2:

    VERSION = "2.0.0"

    def __init__(self):
        self.project_root = Path(__file__).resolve().parents[1]
        self._approval_resources = {}

        from action_risk_classifier_v1 import ActionRiskClassifier
        from security_access_controller_v1 import SecurityAccessController
        from permission_manager_v1 import PermissionManager
        from safe_command_policy_v1 import SafeCommandPolicy
        from safe_path_guard_v1 import SafePathGuard
        from approval_execution_bridge_v1 import ApprovalExecutionBridge

        self.risk_classifier = ActionRiskClassifier()
        self.access_controller = SecurityAccessController()
        self.permission_manager = PermissionManager()
        self.command_policy = SafeCommandPolicy()
        self.path_guard = SafePathGuard()
        self.approval_bridge = ApprovalExecutionBridge()

        self.execution_allowed = False

    def inspect_action(self, action, resource=None):

        risk = self.risk_classifier.classify(action)

        if risk.get("risk") in ("BLOCKED", "UNKNOWN"):
            return {
                "status": "BLOCKED",
                "risk": risk.get("risk"),
                "execution_allowed": False
            }

        if resource is not None:
            path_result = self.path_guard.check_path(resource)

            if path_result.get("allowed") is not True:
                return {
                    "status": "BLOCKED",
                    "reason": "PROJECT_PATH_REJECTED",
                    "execution_allowed": False
                }

        if risk.get("risk") == "SENSITIVE":
            return {
                "status": "APPROVAL_REQUIRED",
                "risk": "SENSITIVE",
                "execution_allowed": False
            }

        return {
            "status": "POLICY_ALLOWED",
            "risk": "LOW",
            "execution_allowed": False
        }

    def request_sensitive_action(self, task_id, action, resource=None):

        if not isinstance(action, str) or not action.strip():
            return {
                "status": "REJECTED",
                "reason": "INVALID_ACTION",
                "execution_allowed": False
            }

        if action.strip().casefold() == "run_command":
            return {
                "status": "BLOCKED",
                "reason": "COMMAND_EXECUTION_DISABLED",
                "execution_allowed": False
            }

        inspection = self.inspect_action(action, resource)

        if inspection.get("status") != "APPROVAL_REQUIRED":
            return {
                "status": inspection.get("status", "BLOCKED"),
                "reason": "ACTION_NOT_ELIGIBLE_FOR_APPROVAL",
                "execution_allowed": False
            }

        approval = self.approval_bridge.request_approval(
            task_id,
            action,
            project_only=True
        )

        if approval.get("status") == "APPROVAL_PENDING":
            approval_id = approval.get("approval_id")

            if approval_id:
                self._approval_resources[approval_id] = (
                    str(resource) if resource is not None else action
                )

        return approval

    def resolve_approval(self, approval_id, approved):

        if not isinstance(approval_id, str) or not approval_id:
            return {
                "status": "REJECTED",
                "reason": "INVALID_APPROVAL_ID",
                "execution_allowed": False
            }

        if not isinstance(approved, bool):
            return {
                "status": "REJECTED",
                "reason": "INVALID_DECISION",
                "execution_allowed": False
            }

        record = self.approval_bridge.pending_approvals.get(
            approval_id
        )

        if record is None:
            return {
                "status": "REJECTED",
                "reason": "APPROVAL_NOT_FOUND",
                "execution_allowed": False
            }

        if record.get("status") != "PENDING":
            return {
                "status": "REJECTED",
                "reason": "ALREADY_RESOLVED",
                "execution_allowed": False
            }

        if approved is False:
            self._approval_resources.pop(approval_id, None)
            return self.approval_bridge.resolve_approval(
                approval_id,
                False
            )

        resource = self._approval_resources.get(approval_id)

        if not isinstance(resource, str) or not resource.strip():
            return {
                "status": "REJECTED",
                "reason": "RESOURCE_RECORD_MISSING",
                "execution_allowed": False
            }

        if resource != record.get("action"):
            path_result = self.path_guard.check_path(resource)

            if path_result.get("allowed") is not True:
                self.approval_bridge.resolve_approval(
                    approval_id,
                    False
                )
                self._approval_resources.pop(approval_id, None)

                return {
                    "status": "REJECTED",
                    "reason": "PROJECT_PATH_REJECTED",
                    "execution_allowed": False
                }

        permission = self.permission_manager.check_permission(
            record["action"],
            approved=True
        )

        access = self.access_controller.check_access(
            resource,
            approved=True
        )

        if not permission.get("allowed") or not access.get("granted"):
            self.approval_bridge.resolve_approval(
                approval_id,
                False
            )
            self._approval_resources.pop(approval_id, None)

            return {
                "status": "REJECTED",
                "reason": "SECURITY_CHECK_FAILED",
                "execution_allowed": False
            }

        result = self.approval_bridge.resolve_approval(
            approval_id,
            True
        )

        self._approval_resources.pop(approval_id, None)

        if result.get("status") != "APPROVED":
            return result

        return {
            "status": "APPROVED_RECORDED",
            "approval_id": approval_id,
            "permission_check": True,
            "access_check": True,
            "execution_allowed": False,
            "message": "Approval recorded. No action was executed."
        }

    def check_command(self, command):

        result = self.command_policy.check(command)

        return {
            "allowed": False,
            "policy_result": result,
            "execution_allowed": False
        }

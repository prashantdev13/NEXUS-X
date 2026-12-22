from pathlib import Path


class SecurityRuntimeAdapterV1:

    VERSION = "1.0.0"

    def __init__(self):
        self.project_root = Path(__file__).resolve().parents[1]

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

    def request_sensitive_action(
        self,
        task_id,
        action,
        resource=None
    ):

        inspection = self.inspect_action(action, resource)

        if inspection.get("status") != "APPROVAL_REQUIRED":
            return {
                "status": inspection.get("status", "BLOCKED"),
                "reason": "ACTION_NOT_ELIGIBLE_FOR_APPROVAL",
                "execution_allowed": False
            }

        if action.strip().casefold() == "run_command":
            return {
                "status": "BLOCKED",
                "reason": "COMMAND_EXECUTION_DISABLED",
                "execution_allowed": False
            }

        return self.approval_bridge.request_approval(
            task_id,
            action,
            project_only=True
        )

    def resolve_approval(self, approval_id, approved):

        record = self.approval_bridge.pending_approvals.get(
            approval_id
        )

        if record is None:
            return {
                "status": "REJECTED",
                "reason": "APPROVAL_NOT_FOUND",
                "execution_allowed": False
            }

        action = record["action"]
        resource = action

        permission = self.permission_manager.check_permission(
            action,
            approved=approved
        )

        access = self.access_controller.check_access(
            resource,
            approved=approved
        )

        result = self.approval_bridge.resolve_approval(
            approval_id,
            approved
        )

        if result.get("status") != "APPROVED":
            return result

        if not permission.get("allowed") or not access.get("granted"):
            return {
                "status": "REJECTED",
                "reason": "SECURITY_CHECK_FAILED",
                "execution_allowed": False
            }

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


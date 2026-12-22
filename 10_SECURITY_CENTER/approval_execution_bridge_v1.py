from datetime import datetime, timezone
import hashlib


class ApprovalExecutionBridge:

    VERSION = "1.0.0"

    def __init__(self):
        self.pending_approvals = {}
        self.execution_allowed = False

    def request_approval(self, task_id, action, project_only=True):
        if not isinstance(task_id, str) or not task_id.strip():
            return {"status": "REJECTED", "reason": "INVALID_TASK_ID"}

        if not isinstance(action, str) or not action.strip():
            return {"status": "REJECTED", "reason": "INVALID_ACTION"}

        if project_only is not True:
            return {
                "status": "BLOCKED",
                "reason": "OUTSIDE_PROJECT_SCOPE",
                "execution_allowed": False
            }

        approval_id = hashlib.sha256(
            f"{task_id}:{action}".encode("utf-8")
        ).hexdigest()

        self.pending_approvals[approval_id] = {
            "task_id": task_id,
            "action": action,
            "status": "PENDING",
            "project_only": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        return {
            "status": "APPROVAL_PENDING",
            "approval_id": approval_id,
            "approval_required": True,
            "execution_allowed": False
        }

    def resolve_approval(self, approval_id, approved):
        if not isinstance(approval_id, str):
            return {"status": "REJECTED", "reason": "INVALID_APPROVAL_ID"}

        if not isinstance(approved, bool):
            return {"status": "REJECTED", "reason": "INVALID_DECISION"}

        record = self.pending_approvals.get(approval_id)

        if record is None:
            return {"status": "REJECTED", "reason": "APPROVAL_NOT_FOUND"}

        if record["status"] != "PENDING":
            return {"status": "REJECTED", "reason": "ALREADY_RESOLVED"}

        record["status"] = "APPROVED" if approved else "REJECTED"
        record["resolved_at"] = datetime.now(timezone.utc).isoformat()

        return {
            "status": record["status"],
            "approval_id": approval_id,
            "execution_allowed": False,
            "message": "Approval recorded. Execution is not performed by this bridge."
        }

    def check_execution_permission(self, approval_id):
        record = self.pending_approvals.get(approval_id)

        if record is None:
            return {
                "allowed": False,
                "reason": "APPROVAL_NOT_FOUND"
            }

        return {
            "allowed": False,
            "reason": "EXECUTION_BRIDGE_ONLY_RECORDS_APPROVAL",
            "approval_status": record["status"]
        }

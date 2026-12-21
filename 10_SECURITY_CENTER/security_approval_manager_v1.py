class SecurityApprovalManager:

    def request_approval(self, action):
        if not isinstance(action, str) or not action.strip():
            return {
                "status": "REJECTED",
                "reason": "Invalid action"
            }

        return {
            "status": "PENDING",
            "action": action.strip(),
            "message": "Explicit user approval required"
        }

    def resolve_approval(self, approved=False):
        if approved is True:
            return {
                "status": "APPROVED",
                "message": "Approval recorded"
            }

        return {
            "status": "REJECTED",
            "message": "Action not approved"
        }

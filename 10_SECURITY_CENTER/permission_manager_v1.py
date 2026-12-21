class PermissionManager:

    def __init__(self):
        self.approval_required = True

    def check_permission(self, action, approved=False):
        if not action or not isinstance(action, str):
            return {
                "allowed": False,
                "reason": "Invalid action"
            }

        if self.approval_required and not approved:
            return {
                "allowed": False,
                "reason": "User approval required"
            }

        return {
            "allowed": True,
            "reason": "Approval check passed"
        }

from datetime import datetime, timezone

class SecurityPermissionLogger:

    def create_record(self, action, approved):
        if not isinstance(action, str) or not action.strip():
            return {
                "status": "INVALID_ACTION"
            }

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": action.strip(),
            "approved": approved is True,
            "status": "APPROVED" if approved is True else "REJECTED"
        }

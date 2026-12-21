from datetime import datetime, timezone

class SecurityFileAccessMonitor:

    def create_access_record(self, file_path, operation):
        if not isinstance(file_path, str) or not file_path.strip():
            return {
                "status": "INVALID_PATH"
            }

        if operation not in ("READ", "WRITE", "CHECK"):
            return {
                "status": "INVALID_OPERATION"
            }

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "file_path": file_path.strip(),
            "operation": operation,
            "status": "ACCESS_ATTEMPT_RECORDED"
        }

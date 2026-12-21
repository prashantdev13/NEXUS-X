from datetime import datetime, timezone
from pathlib import Path
import json

class SecurityAuditLogger:
    def __init__(self):
        self.log_file = (
            Path(__file__).resolve().parent.parent
            / "16_LOGS"
            / "security_audit_v1.jsonl"
        )

    def record(self, event, status):
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": str(event),
            "status": str(status)
        }

        self.log_file.parent.mkdir(parents=True, exist_ok=True)

        with self.log_file.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry) + "\n")

        return entry

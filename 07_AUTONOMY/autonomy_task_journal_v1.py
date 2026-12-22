import json
from datetime import datetime, timezone
from pathlib import Path


class AutonomyTaskJournal:

    ALLOWED_EVENTS = {
        "TASK_ADDED",
        "TASK_STARTED",
        "TASK_COMPLETED",
        "TASK_FAILED"
    }

    def __init__(self):
        self.journal_path = (
            Path(__file__).resolve().parent
            / "task_journal_v1.jsonl"
        )

    def record_event(self, task_id, event):

        if type(task_id) is not int or task_id <= 0:
            return {"status": "INVALID_TASK_ID"}

        if event not in self.ALLOWED_EVENTS:
            return {"status": "INVALID_EVENT"}

        record = {
            "task_id": task_id,
            "event": event,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

        try:
            with self.journal_path.open(
                "a",
                encoding="utf-8"
            ) as journal:
                journal.write(
                    json.dumps(record) + "\n"
                )

            return {"status": "RECORDED"}

        except OSError:
            return {"status": "JOURNAL_WRITE_FAILED"}

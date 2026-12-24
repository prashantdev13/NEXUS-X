from pathlib import Path
from threading import RLock
from datetime import datetime, timezone
import json
import uuid


class NexusV5ProjectMemoryV1:

    VERSION = "5.3.0"
    MAX_RECORD_SIZE = 20000

    def __init__(self, project_root):
        self.root = Path(project_root).resolve()
        self.memory_dir = self._safe_path("data")
        self.memory_file = self._safe_path(
            "data/project_memory.jsonl"
        )
        self.lock = RLock()

    def _safe_path(self, relative_path):
        requested = Path(relative_path)

        if requested.is_absolute() or ".." in requested.parts:
            raise ValueError("Unsafe memory path")

        target = (self.root / requested).resolve()

        try:
            target.relative_to(self.root)
        except ValueError:
            raise ValueError("Memory path outside project blocked")

        return target

    def remember(self, category, content):
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Invalid memory category")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Invalid memory content")

        category = category.strip()
        content = content.strip()

        record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "category": category,
            "content": content,
        }

        encoded = json.dumps(
            record, ensure_ascii=False
        ) + "\n"

        if len(encoded.encode("utf-8")) > self.MAX_RECORD_SIZE:
            raise ValueError("Memory record too large")

        with self.lock:
            self.memory_dir.mkdir(parents=True, exist_ok=True)

            # Append only: existing records are never replaced.
            with self.memory_file.open(
                "a", encoding="utf-8"
            ) as handle:
                handle.write(encoded)
                handle.flush()

        return {
            "status": "SAVED",
            "memory_id": record["id"],
            "timestamp": record["timestamp"],
        }

    def recall(self, category=None, limit=50):
        if not isinstance(limit, int) or limit < 1 or limit > 1000:
            raise ValueError("Invalid recall limit")

        if category is not None and not isinstance(category, str):
            raise ValueError("Invalid category")

        if not self.memory_file.exists():
            return []

        results = []

        with self.lock:
            with self.memory_file.open(
                "r", encoding="utf-8"
            ) as handle:
                for line_number, line in enumerate(handle, 1):
                    if not line.strip():
                        continue

                    try:
                        item = json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise ValueError(
                            f"Memory file corrupted at line {line_number}"
                        ) from exc

                    if category is None or item.get("category") == category:
                        results.append(item)

        return results[-limit:]

    def history(self, limit=50):
        return self.recall(limit=limit)

    def health(self):
        records = self.recall(limit=1000)

        return {
            "status": "ONLINE",
            "version": self.VERSION,
            "records": len(records),
            "storage": str(self.memory_file),
            "append_only": True,
        }

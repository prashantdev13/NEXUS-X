import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path


class MemoryIntegrityError(Exception):
    pass


class PersistentMemoryV41:
    VERSION = "4.1.0"
    MAX_ITEMS = 10000

    def __init__(self):
        self.root = Path(__file__).resolve().parent
        self.data_dir = self.root / "data"
        self.store = self.data_dir / "memory_v4_1.json"
        self.lock = threading.RLock()

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.items = []
        self.load_warning = None
        self._load()

    def _load(self):
        if not self.store.exists():
            self.items = []
            return

        try:
            loaded = json.loads(
                self.store.read_text(encoding="utf-8")
            )

            if not isinstance(loaded, list):
                raise MemoryIntegrityError("INVALID_MEMORY_FORMAT")

            if len(loaded) > self.MAX_ITEMS:
                raise MemoryIntegrityError("MEMORY_LIMIT_EXCEEDED")

            for item in loaded:
                if not isinstance(item, dict):
                    raise MemoryIntegrityError("INVALID_MEMORY_ITEM")

                if not isinstance(item.get("content"), str):
                    raise MemoryIntegrityError("INVALID_MEMORY_CONTENT")

                if not isinstance(item.get("category"), str):
                    raise MemoryIntegrityError("INVALID_MEMORY_CATEGORY")

            self.items = loaded

        except MemoryIntegrityError:
            raise
        except (OSError, ValueError, UnicodeError) as exc:
            raise MemoryIntegrityError(
                "MEMORY_UNREADABLE; WRITES_BLOCKED"
            ) from exc

    def _save(self):
        payload = json.dumps(
            self.items,
            ensure_ascii=False,
            indent=2
        )

        temp = self.store.with_name(
            self.store.name + "." + uuid.uuid4().hex + ".tmp"
        )

        try:
            with open(temp, "x", encoding="utf-8") as file:
                file.write(payload)
                file.flush()
                os.fsync(file.fileno())

            os.replace(temp, self.store)

        finally:
            if temp.exists():
                temp.unlink()

    def remember(self, content, category="development", tags=None):
        if not isinstance(content, str) or not content.strip():
            return {"status": "INVALID_CONTENT"}

        if len(content) > 10000:
            return {"status": "CONTENT_TOO_LARGE"}

        if not isinstance(category, str) or len(category) > 80:
            return {"status": "INVALID_CATEGORY"}

        if tags is None:
            tags = []

        if not isinstance(tags, list) or not all(
            isinstance(tag, str) and len(tag) <= 50
            for tag in tags
        ):
            return {"status": "INVALID_TAGS"}

        item = {
            "id": str(uuid.uuid4()),
            "content": content.strip(),
            "category": category.strip(),
            "tags": tags[:20],
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        with self.lock:
            if len(self.items) >= self.MAX_ITEMS:
                return {"status": "MEMORY_LIMIT_REACHED"}

            self.items.append(item)

            try:
                self._save()
            except OSError:
                self.items.pop()
                return {"status": "SAVE_FAILED"}

        return {"status": "STORED", "id": item["id"]}

    def recall(self, query="", category=None, limit=10):
        if not isinstance(query, str):
            return {"status": "INVALID_QUERY", "items": []}

        if not isinstance(limit, int) or isinstance(limit, bool):
            return {"status": "INVALID_LIMIT", "items": []}

        limit = max(1, min(limit, 100))
        query = query.strip().lower()

        with self.lock:
            results = [
                item for item in self.items
                if query in item["content"].lower()
                and (
                    category is None
                    or item["category"] == category
                )
            ]

        return {
            "status": "OK",
            "total": len(results),
            "items": results[-limit:]
        }

    def health(self):
        with self.lock:
            return {
                "status": "ONLINE",
                "version": self.VERSION,
                "storage": "PROJECT_LOCAL_JSON",
                "total_memories": len(self.items),
                "persistent": True,
                "warning": self.load_warning
            }

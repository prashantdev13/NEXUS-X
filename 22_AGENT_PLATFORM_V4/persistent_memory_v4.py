import json
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path


class PersistentMemoryV4:
    VERSION = "4.0.0"
    MAX_ITEMS = 10000

    def __init__(self):
        self.root = Path(__file__).resolve().parent
        self.data_dir = self.root / "data"
        self.store = self.data_dir / "memory_v4.json"
        self.lock = threading.RLock()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self):
        if not self.store.exists():
            self.items = []
            return

        try:
            loaded = json.loads(self.store.read_text(encoding="utf-8"))
            if not isinstance(loaded, list):
                raise ValueError("INVALID_MEMORY_FORMAT")
            self.items = loaded[-self.MAX_ITEMS:]
        except (OSError, ValueError, json.JSONDecodeError):
            self.items = []
            self.load_warning = "MEMORY_FILE_UNREADABLE"
        else:
            self.load_warning = None

    def _save(self):
        temp = self.store.with_suffix(".tmp")
        payload = json.dumps(self.items, ensure_ascii=False, indent=2)
        temp.write_text(payload, encoding="utf-8")
        temp.replace(self.store)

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
            isinstance(tag, str) and len(tag) <= 50 for tag in tags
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
            self._save()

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
                if query in item.get("content", "").lower()
                and (category is None or item.get("category") == category)
            ]

        return {
            "status": "OK",
            "total": len(results),
            "items": results[-limit:]
        }

    def health(self):
        with self.lock:
            count = len(self.items)

        return {
            "status": "ONLINE",
            "storage": "PROJECT_LOCAL_JSON",
            "total_memories": count,
            "persistent": True,
            "warning": getattr(self, "load_warning", None)
        }

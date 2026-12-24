from datetime import datetime, timezone
from threading import RLock
from uuid import uuid4
from copy import deepcopy


class IntelligentMemoryIntegrationV1:

    VERSION = "1.0.0"
    MAX_CONTENT_LENGTH = 5000
    MAX_TAGS = 20
    execution_allowed = False

    def __init__(self):
        self._records = {}
        self._lock = RLock()

    def remember(self, content, category="general",
                 tags=None, source="project"):

        if not isinstance(content, str) or not content.strip():
            return {"status": "REJECTED", "reason": "INVALID_CONTENT"}

        if len(content) > self.MAX_CONTENT_LENGTH:
            return {"status": "REJECTED", "reason": "CONTENT_TOO_LARGE"}

        if not isinstance(category, str) or not category.strip():
            return {"status": "REJECTED", "reason": "INVALID_CATEGORY"}

        if not isinstance(source, str) or not source.strip():
            return {"status": "REJECTED", "reason": "INVALID_SOURCE"}

        if len(category) > 80 or len(source) > 40:
            return {"status": "REJECTED", "reason": "METADATA_TOO_LARGE"}

        if tags is None:
            tags = []

        if not isinstance(tags, (list, tuple)):
            return {"status": "REJECTED", "reason": "INVALID_TAGS"}

        if len(tags) > self.MAX_TAGS:
            return {"status": "REJECTED", "reason": "TOO_MANY_TAGS"}

        normalized_tags = []

        for tag in tags:
            if not isinstance(tag, str) or not tag.strip():
                return {"status": "REJECTED", "reason": "INVALID_TAG"}

            normalized_tags.append(tag.strip().lower())

        record_id = str(uuid4())

        record = {
            "id": record_id,
            "content": content.strip(),
            "category": category.strip().lower(),
            "tags": sorted(set(normalized_tags)),
            "source": source.strip(),
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        with self._lock:
            self._records[record_id] = record

        return {
            "status": "STORED",
            "memory_id": record_id,
            "execution_allowed": False
        }

    def recall(self, query="", category=None, tags=None, limit=10):

        if not isinstance(query, str):
            return {"status": "REJECTED", "reason": "INVALID_QUERY"}

        if category is not None and not isinstance(category, str):
            return {"status": "REJECTED", "reason": "INVALID_CATEGORY"}

        if tags is None:
            tags = []

        if not isinstance(tags, (list, tuple)):
            return {"status": "REJECTED", "reason": "INVALID_TAGS"}

        if any(not isinstance(tag, str) or not tag.strip() for tag in tags):
            return {"status": "REJECTED", "reason": "INVALID_TAG"}

        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
            return {"status": "REJECTED", "reason": "INVALID_LIMIT"}

        query = query.strip().lower()
        category = category.strip().lower() if category else None
        required_tags = {tag.strip().lower() for tag in tags}

        with self._lock:
            records = list(self._records.values())

        matches = []

        for record in records:

            searchable = " ".join([
                record["content"],
                record["category"],
                " ".join(record["tags"])
            ]).lower()

            if query and query not in searchable:
                continue

            if category and record["category"] != category:
                continue

            if not required_tags.issubset(set(record["tags"])):
                continue

            matches.append(record)

        matches.sort(key=lambda item: item["created_at"], reverse=True)

        return {
            "status": "OK",
            "count": len(matches[:limit]),
            "results": deepcopy(matches[:limit]),
            "execution_allowed": False
        }

    def get_memory(self, memory_id):

        if not isinstance(memory_id, str):
            return {"status": "REJECTED", "reason": "INVALID_ID"}

        with self._lock:
            record = self._records.get(memory_id)

            if record is None:
                return {"status": "NOT_FOUND"}

            return {
                "status": "OK",
                "memory": deepcopy(record)
            }

    def get_stats(self):

        with self._lock:
            total = len(self._records)

            categories = {}

            for record in self._records.values():
                category = record["category"]
                categories[category] = categories.get(category, 0) + 1

        return {
            "status": "OK",
            "total_memories": total,
            "categories": categories,
            "execution_allowed": False
        }

    def run_self_test(self):

        tests = []

        def check(name, condition):
            tests.append({
                "test": name,
                "status": "PASS" if condition else "FAIL"
            })

        test_memory = IntelligentMemoryIntegrationV1()

        stored = test_memory.remember(
            "NEXUS runtime memory test",
            category="development",
            tags=["NEXUS", "runtime"]
        )

        check("memory_storage", stored.get("status") == "STORED")

        check(
            "empty_memory_rejected",
            test_memory.remember("").get("status") == "REJECTED"
        )

        check(
            "keyword_recall",
            test_memory.recall("runtime").get("count") == 1
        )

        check(
            "category_filter",
            test_memory.recall(category="development").get("count") == 1
        )

        check(
            "tag_filter",
            test_memory.recall(tags=["nexus"]).get("count") == 1
        )

        check(
            "memory_retrieval",
            test_memory.get_memory(stored.get("memory_id")).get("status") == "OK"
        )

        check(
            "invalid_limit_rejected",
            test_memory.recall(limit=0).get("status") == "REJECTED"
        )

        check(
            "execution_disabled",
            test_memory.execution_allowed is False
        )

        passed = sum(item["status"] == "PASS" for item in tests)
        failed = len(tests) - passed

        return {
            "status": "PASS" if failed == 0 else "FAIL",
            "total": len(tests),
            "passed": passed,
            "failed": failed,
            "tests": tests,
            "execution_allowed": False
        }

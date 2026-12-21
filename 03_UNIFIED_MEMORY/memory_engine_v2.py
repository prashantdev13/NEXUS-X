import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parent.parent
MEMORY_FILE = ROOT / "03_UNIFIED_MEMORY" / "memory_store.json"
TEMP_FILE = ROOT / "03_UNIFIED_MEMORY" / "memory_store_v2.tmp"


def load_memories():
    if not MEMORY_FILE.exists():
        return []

    with MEMORY_FILE.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Invalid memory database format.")

    return data


def save_database(memories):
    with TEMP_FILE.open("w", encoding="utf-8") as file:
        json.dump(memories, file, indent=4, ensure_ascii=False)
        file.flush()

    TEMP_FILE.replace(MEMORY_FILE)


def save_memory(category, content, approved=False):
    if not approved:
        return {"status": "approval_required"}

    category = category.strip()
    content = content.strip()

    if not category or not content:
        raise ValueError("Category and content cannot be empty.")

    memories = load_memories()

    for memory in memories:
        if (
            memory["category"].casefold() == category.casefold()
            and memory["content"].casefold() == content.casefold()
        ):
            return {
                "status": "duplicate",
                "id": memory["id"]
            }

    memory = {
        "id": str(uuid4()),
        "category": category,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    memories.append(memory)
    save_database(memories)

    return {
        "status": "saved",
        "id": memory["id"]
    }


def search_memories(query, category=None):
    query = query.strip().casefold()

    if not query:
        return []

    memories = load_memories()

    return [
        memory for memory in memories
        if query in memory["content"].casefold()
        and (
            category is None
            or memory["category"].casefold() == category.casefold()
        )
    ]


def main():
    print("========== NEXUS MEMORY ENGINE V2 ==========")
    print("Existing memories:", len(load_memories()))
    print("Approval protection: ENABLED")
    print("Duplicate protection: ENABLED")
    print("Safe database writing: ENABLED")
    print("Memory Engine V2: READY")


if __name__ == "__main__":
    main()
